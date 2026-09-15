"""
AI service — generates project overviews, architecture explanations,
and file explanations using OpenAI API.
"""
import logging
from typing import Optional

from openai import AsyncOpenAI

from backend.config import settings

logger = logging.getLogger(__name__)


def _get_client() -> Optional[AsyncOpenAI]:
    """Get OpenAI client if API key is configured."""
    if not settings.openai_api_key:
        return None
    return AsyncOpenAI(api_key=settings.openai_api_key)


def _build_repo_context(
    metadata: dict,
    statistics: dict,
    languages: dict,
    important_files: list[dict],
    dependencies: list[dict],
    functions: list[dict],
    classes: list[dict],
    file_contents: dict[str, str],
) -> str:
    """Build a structured context string for the AI from repository data."""
    parts = []

    # Metadata
    parts.append(f"## Repository: {metadata.get('full_name', 'Unknown')}")
    if metadata.get("description"):
        parts.append(f"Description: {metadata['description']}")
    parts.append(f"Primary Language: {metadata.get('primary_language', 'Unknown')}")
    parts.append(f"Stars: {metadata.get('stars', 0)} | Forks: {metadata.get('forks', 0)}")
    parts.append("")

    # Statistics
    parts.append("## Statistics")
    parts.append(f"- Total files: {statistics.get('total_files', 0)}")
    parts.append(f"- Python files: {statistics.get('python_files', 0)}")
    parts.append(f"- Total lines: {statistics.get('total_lines', 0)}")
    parts.append(f"- Functions: {statistics.get('num_functions', 0)}")
    parts.append(f"- Classes: {statistics.get('num_classes', 0)}")
    parts.append("")

    # Languages
    if languages:
        parts.append("## Languages")
        for lang, info in languages.items():
            parts.append(f"- {lang}: {info.get('percentage', 0)}%")
        parts.append("")

    # Dependencies
    if dependencies:
        parts.append("## Dependencies")
        dep_names = [d["name"] for d in dependencies[:30]]
        parts.append(", ".join(dep_names))
        parts.append("")

    # Important files
    if important_files:
        parts.append("## Important Files")
        for f in important_files:
            parts.append(f"- {f['name']}: {f['description']}")
        parts.append("")

    # Key functions
    if functions:
        parts.append("## Key Functions (sample)")
        for func in functions[:20]:
            parts.append(f"- {func['name']} ({func['file_path']}, line {func['lineno']})")
        parts.append("")

    # Key classes
    if classes:
        parts.append("## Key Classes")
        for cls in classes[:15]:
            parts.append(f"- {cls['name']} ({cls['file_path']}) - {cls.get('num_methods', 0)} methods")
        parts.append("")

    # File contents (selected important files)
    if file_contents:
        parts.append("## Source Code (selected files)")
        total_chars = 0
        max_chars = settings.max_tokens_for_ai * 3  # Rough char-to-token ratio
        for path, content in file_contents.items():
            if total_chars + len(content) > max_chars:
                break
            parts.append(f"\n### {path}")
            # Truncate individual files
            truncated = content[:3000]
            if len(content) > 3000:
                truncated += "\n... (truncated)"
            parts.append(f"```\n{truncated}\n```")
            total_chars += len(truncated)

    return "\n".join(parts)


async def generate_project_overview(
    metadata: dict,
    statistics: dict,
    languages: dict,
    important_files: list[dict],
    dependencies: list[dict],
    functions: list[dict],
    classes: list[dict],
    file_contents: dict[str, str],
) -> str:
    """Generate an AI-powered project overview."""
    client = _get_client()
    if not client:
        return "⚠️ OpenAI API key not configured. Set OPENAI_API_KEY in your .env file to enable AI insights."

    context = _build_repo_context(
        metadata, statistics, languages, important_files,
        dependencies, functions, classes, file_contents,
    )

    prompt = f"""You are a senior software engineer analyzing a GitHub repository.
Based on the following repository analysis data, provide a comprehensive project overview.

{context}

Please explain:
1. **What the project does** — its main purpose and functionality
2. **Main technologies** — frameworks, libraries, and tools used
3. **Main components** — key modules and their responsibilities
4. **Data flow** — how data moves through the system
5. **Entry points** — where the application starts
6. **Key dependencies** — important external libraries and why they're used
7. **Strengths** — well-designed aspects of the codebase
8. **Potential improvements** — areas that could be enhanced

Be specific and reference actual file names and components from the analysis.
If you cannot determine something confidently, say so rather than guessing."""

    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=2000,
        )
        return response.choices[0].message.content or "Unable to generate overview."
    except Exception as e:
        logger.error(f"AI overview generation failed: {e}")
        return f"⚠️ AI generation failed: {str(e)}"


async def generate_architecture_explanation(
    metadata: dict,
    statistics: dict,
    important_files: list[dict],
    functions: list[dict],
    classes: list[dict],
    file_contents: dict[str, str],
) -> str:
    """Generate an architecture explanation for the repository."""
    client = _get_client()
    if not client:
        return "⚠️ OpenAI API key not configured. Set OPENAI_API_KEY in your .env file to enable AI insights."

    context = _build_repo_context(
        metadata, statistics, {}, important_files, [],
        functions, classes, file_contents,
    )

    prompt = f"""You are a software architect analyzing a repository's architecture.
Based on the following analysis data, explain the repository's architecture.

{context}

Please provide:
1. **Architecture pattern** — identify the pattern used (MVC, microservices, monolith, etc.)
2. **Component diagram** — describe the main components and how they connect using ASCII art
3. **Layer structure** — identify the layers (presentation, business logic, data access, etc.)
4. **External integrations** — identify external services, APIs, or databases
5. **Data flow** — how requests/data flow through the system

Use a simple ASCII diagram to illustrate the architecture.
Only describe components that are supported by the actual code. If the architecture
cannot be confidently determined from the code, say so."""

    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1500,
        )
        return response.choices[0].message.content or "Unable to generate architecture explanation."
    except Exception as e:
        logger.error(f"AI architecture generation failed: {e}")
        return f"⚠️ AI generation failed: {str(e)}"


async def explain_file(
    file_path: str,
    file_content: str,
    metadata: dict,
) -> str:
    """Generate an AI explanation for a specific file."""
    client = _get_client()
    if not client:
        return "⚠️ OpenAI API key not configured."

    # Truncate content for token limits
    truncated_content = file_content[:8000]
    if len(file_content) > 8000:
        truncated_content += "\n... (file truncated for analysis)"

    prompt = f"""You are a senior software engineer explaining code to a developer.

Repository: {metadata.get('full_name', 'Unknown')}
File: {file_path}

```
{truncated_content}
```

Please explain:
1. **Purpose** — what this file does in the project
2. **Key functions/classes** — what each major function or class does
3. **Dependencies** — what this file imports and why
4. **Flow** — how the code executes
5. **Important logic** — any notable algorithms or patterns

Keep the explanation clear and understandable for students and developers."""

    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1500,
        )
        return response.choices[0].message.content or "Unable to explain file."
    except Exception as e:
        logger.error(f"AI file explanation failed: {e}")
        return f"⚠️ AI generation failed: {str(e)}"
