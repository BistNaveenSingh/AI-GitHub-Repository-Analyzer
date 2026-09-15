"""
Chat API routes — RAG-powered repository chat.
"""
import logging

from fastapi import APIRouter, HTTPException

from backend.config import settings
from backend.schemas.repository import ChatRequest, ChatResponse
from backend.services.rag_service import chat_with_repo, _indexes
from backend.services.ai_service import explain_file
from backend.services.repository_scanner import read_file_content

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat with an analyzed repository using RAG."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    # Get metadata from the analysis cache
    from backend.routes.repository import _analysis_cache
    cached = _analysis_cache.get(request.repo_id)
    metadata = cached.metadata.model_dump() if cached else {"full_name": request.repo_id}

    try:
        result = await chat_with_repo(
            repo_id=request.repo_id,
            question=request.question,
            metadata=metadata,
        )

        return ChatResponse(
            answer=result["answer"],
            relevant_files=result["relevant_files"],
        )
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        return ChatResponse(
            answer=f"Sorry, I encountered an error: {str(e)}",
            relevant_files=[],
            error=str(e),
        )


class ExplainFileRequest(BaseModel):
    repo_id: str = Field(..., description="Repository identifier")
    file_path: str = Field(..., description="Path to the file to explain")
    file_content: str = Field(..., description="Content of the file")


class ExplainFileResponse(BaseModel):
    explanation: str
    error: str | None = None


@router.post("/explain-file", response_model=ExplainFileResponse)
async def explain_file_endpoint(request: ExplainFileRequest):
    """Get AI explanation for a specific file."""
    from backend.routes.repository import _analysis_cache
    cached = _analysis_cache.get(request.repo_id)
    metadata = cached.metadata.model_dump() if cached else {"full_name": request.repo_id}

    try:
        explanation = await explain_file(
            file_path=request.file_path,
            file_content=request.file_content,
            metadata=metadata,
        )
        return ExplainFileResponse(explanation=explanation)
    except Exception as e:
        logger.error(f"File explanation failed: {e}")
        return ExplainFileResponse(
            explanation=f"Failed to explain file: {str(e)}",
            error=str(e),
        )
