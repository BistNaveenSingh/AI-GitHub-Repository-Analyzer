"""
RAG service — chunks source files, builds FAISS vector index,
retrieves relevant context for AI-powered repository chat.
"""
import logging
import hashlib
from pathlib import Path
from typing import Optional

import numpy as np

from backend.config import settings

logger = logging.getLogger(__name__)

# Global stores for RAG indexes (keyed by repo_id)
_indexes: dict[str, "RAGIndex"] = {}


class RAGIndex:
    """Manages FAISS index and chunk metadata for a repository."""

    def __init__(self, repo_id: str):
        self.repo_id = repo_id
        self.chunks: list[dict] = []
        self.index = None
        self.model = None
        self._initialized = False

    def _get_model(self):
        """Lazy-load the sentence transformer model."""
        if self.model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(settings.embedding_model)
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                raise ValueError(
                    f"Failed to load embedding model '{settings.embedding_model}'. "
                    f"Make sure sentence-transformers is installed."
                )
        return self.model

    def build_index(self, repo_path: str, files: list[dict]) -> int:
        """
        Build FAISS index from repository files.

        Args:
            repo_path: Path to the cloned repository.
            files: List of file info dicts with 'path' key.

        Returns:
            Number of chunks indexed.
        """
        import faiss

        root = Path(repo_path)
        self.chunks = []

        # Chunk all source files
        for file_info in files:
            file_path = root / file_info["path"]
            if not file_path.exists():
                continue

            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
            except (OSError, UnicodeDecodeError):
                continue

            if len(content.strip()) < 10:
                continue

            # Create chunks for this file
            file_chunks = self._chunk_file(
                content=content,
                file_path=file_info["path"],
                language=file_info.get("language", "unknown"),
            )
            self.chunks.extend(file_chunks)

        if not self.chunks:
            logger.warning(f"No chunks created for {self.repo_id}")
            return 0

        # Generate embeddings
        model = self._get_model()
        texts = [chunk["text"] for chunk in self.chunks]

        logger.info(f"Generating embeddings for {len(texts)} chunks...")
        embeddings = model.encode(texts, show_progress_bar=False, batch_size=32)
        embeddings = np.array(embeddings, dtype="float32")

        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product similarity

        # Normalize for cosine similarity
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)

        self._initialized = True
        logger.info(f"Built index with {len(self.chunks)} chunks for {self.repo_id}")
        return len(self.chunks)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Search the index for chunks relevant to the query.

        Returns list of chunk dicts with added 'score' key.
        """
        if not self._initialized or self.index is None:
            return []

        import faiss

        model = self._get_model()
        query_embedding = model.encode([query], show_progress_bar=False)
        query_embedding = np.array(query_embedding, dtype="float32")
        faiss.normalize_L2(query_embedding)

        scores, indices = self.index.search(query_embedding, min(top_k, len(self.chunks)))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunks):
                continue
            chunk = self.chunks[idx].copy()
            chunk["score"] = float(score)
            results.append(chunk)

        return results

    def _chunk_file(
        self,
        content: str,
        file_path: str,
        language: str,
        chunk_size: int = 800,
        overlap: int = 100,
    ) -> list[dict]:
        """
        Split a file into overlapping chunks.

        Uses a simple line-based chunking strategy with overlap.
        """
        lines = content.splitlines()
        chunks = []
        current_chunk_lines: list[str] = []
        current_size = 0

        for i, line in enumerate(lines):
            current_chunk_lines.append(line)
            current_size += len(line) + 1

            if current_size >= chunk_size:
                chunk_text = "\n".join(current_chunk_lines)
                start_line = i - len(current_chunk_lines) + 2  # 1-indexed
                end_line = i + 1

                chunks.append({
                    "text": f"File: {file_path}\n\n{chunk_text}",
                    "file_path": file_path,
                    "language": language,
                    "start_line": start_line,
                    "end_line": end_line,
                })

                # Keep overlap
                overlap_lines = current_chunk_lines[-3:] if len(current_chunk_lines) > 3 else []
                current_chunk_lines = overlap_lines
                current_size = sum(len(l) + 1 for l in current_chunk_lines)

        # Don't forget the last chunk
        if current_chunk_lines:
            chunk_text = "\n".join(current_chunk_lines)
            start_line = len(lines) - len(current_chunk_lines) + 1
            chunks.append({
                "text": f"File: {file_path}\n\n{chunk_text}",
                "file_path": file_path,
                "language": language,
                "start_line": start_line,
                "end_line": len(lines),
            })

        return chunks


def get_or_create_index(repo_id: str) -> RAGIndex:
    """Get existing index or create a new one for a repository."""
    if repo_id not in _indexes:
        _indexes[repo_id] = RAGIndex(repo_id)
    return _indexes[repo_id]


async def chat_with_repo(
    repo_id: str,
    question: str,
    metadata: dict,
) -> dict:
    """
    Answer a question about a repository using RAG.

    Returns dict with 'answer' and 'relevant_files'.
    """
    from openai import AsyncOpenAI

    index = _indexes.get(repo_id)
    if not index or not index._initialized:
        return {
            "answer": "Repository index not found. Please analyze the repository first.",
            "relevant_files": [],
        }

    if not settings.openai_api_key:
        return {
            "answer": "⚠️ OpenAI API key not configured. Set OPENAI_API_KEY in .env to enable chat.",
            "relevant_files": [],
        }

    # Search for relevant chunks
    results = index.search(question, top_k=5)

    if not results:
        return {
            "answer": "I couldn't find relevant code sections to answer your question. "
                      "Try rephrasing or asking about specific files or features.",
            "relevant_files": [],
        }

    # Build context from retrieved chunks
    context_parts = []
    relevant_files = list(set(r["file_path"] for r in results))

    for result in results:
        context_parts.append(
            f"--- {result['file_path']} (lines {result['start_line']}-{result['end_line']}) ---\n"
            f"{result['text']}\n"
        )

    context = "\n".join(context_parts)

    prompt = f"""You are an expert software engineer helping a developer understand a GitHub repository.

Repository: {metadata.get('full_name', 'Unknown')}
Description: {metadata.get('description', 'No description')}

The following code sections are relevant to the user's question:

{context}

User's question: {question}

Instructions:
- Answer based ONLY on the provided code context
- Reference specific file names and line numbers when relevant
- If the answer cannot be determined from the provided context, say so
- Be concise but thorough
- Format code references with backtick notation like `filename.py`"""

    try:
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1500,
        )
        answer = response.choices[0].message.content or "Unable to generate answer."
    except Exception as e:
        logger.error(f"Chat generation failed: {e}")
        answer = f"⚠️ AI generation failed: {str(e)}"

    return {
        "answer": answer,
        "relevant_files": relevant_files,
    }
