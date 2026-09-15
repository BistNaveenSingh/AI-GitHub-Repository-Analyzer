"""
Repository analysis API routes.
"""
import logging
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.config import settings
from backend.schemas.repository import (
    AnalyzeRequest,
    AnalysisResponse,
    RepoMetadata,
    RepoStatistics,
    LanguageInfo,
    FileTreeNode,
    CodeQuality,
    QualityIssueResponse,
    DependencyInfo,
    ImportantFile,
    AIInsights,
    FunctionDetail,
    ClassDetail,
)
from backend.services.github_service import (
    validate_github_url,
    fetch_repo_metadata,
    fetch_repo_languages,
    clone_repository,
    cleanup_repo,
)
from backend.services.repository_scanner import scan_repository, read_file_content
from backend.services.code_analyzer import analyze_repository_code
from backend.services.dependency_analyzer import analyze_dependencies
from backend.services.ai_service import generate_project_overview, generate_architecture_explanation
from backend.services.rag_service import get_or_create_index

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/repository", tags=["repository"])

# In-memory analysis cache (repo_id → AnalysisResponse)
_analysis_cache: dict[str, dict] = {}


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_repository(request: AnalyzeRequest):
    """Analyze a GitHub repository."""
    # 1. Validate URL
    parsed = validate_github_url(request.url)
    if not parsed:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub URL. Please use format: https://github.com/owner/repo"
        )

    owner, repo_name = parsed["owner"], parsed["repo"]
    repo_id = f"{owner}/{repo_name}"

    # Check cache
    if repo_id in _analysis_cache:
        logger.info(f"Returning cached analysis for {repo_id}")
        return _analysis_cache[repo_id]

    repo_path = None
    try:
        # 2. Fetch metadata
        logger.info(f"Fetching metadata for {repo_id}")
        try:
            meta = await fetch_repo_metadata(owner, repo_name)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))

        metadata = RepoMetadata(**meta)

        # Check size limit
        if metadata.size_kb > settings.max_repo_size_mb * 1024:
            raise HTTPException(
                status_code=400,
                detail=f"Repository is too large ({metadata.size_kb // 1024}MB). "
                       f"Maximum allowed: {settings.max_repo_size_mb}MB."
            )

        # 3. Clone repository
        logger.info(f"Cloning {repo_id}...")
        try:
            repo_path = clone_repository(owner, repo_name)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        # 4. Scan repository
        logger.info(f"Scanning {repo_id}...")
        scan_result = scan_repository(repo_path)

        # 5. Fetch GitHub language stats
        github_languages = await fetch_repo_languages(owner, repo_name)

        # Build language info — prefer GitHub API, fallback to local detection
        if github_languages:
            total_bytes = sum(github_languages.values()) or 1
            languages = [
                LanguageInfo(
                    language=lang,
                    count=bytes_count,
                    percentage=round((bytes_count / total_bytes) * 100, 1),
                )
                for lang, bytes_count in sorted(
                    github_languages.items(), key=lambda x: -x[1]
                )
            ]
        else:
            languages = [
                LanguageInfo(
                    language=lang,
                    count=info["count"],
                    percentage=info["percentage"],
                )
                for lang, info in scan_result["languages"].items()
            ]

        # 6. Analyze Python code
        python_files = [f for f in scan_result["files"] if f.get("language") == "Python"]
        logger.info(f"Analyzing {len(python_files)} Python files...")
        code_analysis = analyze_repository_code(repo_path, python_files)

        # 7. Analyze dependencies
        logger.info("Analyzing dependencies...")
        deps = analyze_dependencies(repo_path, scan_result["dependency_files"])

        # 8. Build statistics
        stats = RepoStatistics(
            total_files=scan_result["statistics"]["total_files"],
            source_files=scan_result["statistics"]["source_files"],
            python_files=scan_result["statistics"]["python_files"],
            total_lines=scan_result["statistics"]["total_lines"],
            code_lines=code_analysis["statistics"]["code_lines"],
            comment_lines=code_analysis["statistics"]["comment_lines"],
            blank_lines=code_analysis["statistics"]["blank_lines"],
            num_functions=code_analysis["statistics"]["num_functions"],
            num_classes=code_analysis["statistics"]["num_classes"],
            num_imports=code_analysis["statistics"]["num_imports"],
            num_dependencies=len(deps),
            num_todo_comments=code_analysis["statistics"]["num_todo_comments"],
            avg_complexity=code_analysis["statistics"]["avg_complexity"],
            max_complexity=code_analysis["statistics"]["max_complexity"],
        )

        # 9. Build file tree
        file_tree = _convert_file_tree(scan_result["file_tree"])

        # 10. Code quality
        quality = CodeQuality(
            overall_score=code_analysis["quality"]["overall_score"],
            issues=[QualityIssueResponse(**i) for i in code_analysis["quality"]["issues"][:50]],
            total_issues=code_analysis["quality"]["total_issues"],
            high_issues=code_analysis["quality"]["high_issues"],
            medium_issues=code_analysis["quality"]["medium_issues"],
            low_issues=code_analysis["quality"]["low_issues"],
        )

        # 11. Important files
        important_files = [
            ImportantFile(**f) for f in scan_result["important_files"]
        ]

        # 12. Read key file contents for AI
        file_contents = _read_key_files(repo_path, scan_result["important_files"], python_files)

        # 13. Generate AI insights
        logger.info("Generating AI insights...")
        ai_insights = AIInsights()

        try:
            overview = await generate_project_overview(
                metadata=meta,
                statistics=stats.model_dump(),
                languages=scan_result["languages"],
                important_files=scan_result["important_files"],
                dependencies=deps,
                functions=code_analysis["functions"][:30],
                classes=code_analysis["classes"][:20],
                file_contents=file_contents,
            )
            ai_insights.project_overview = overview
        except Exception as e:
            logger.error(f"AI overview failed: {e}")
            ai_insights.error = str(e)

        try:
            architecture = await generate_architecture_explanation(
                metadata=meta,
                statistics=stats.model_dump(),
                important_files=scan_result["important_files"],
                functions=code_analysis["functions"][:30],
                classes=code_analysis["classes"][:20],
                file_contents=file_contents,
            )
            ai_insights.architecture = architecture
        except Exception as e:
            logger.error(f"AI architecture failed: {e}")

        # 14. Build RAG index
        logger.info("Building RAG index...")
        try:
            rag_index = get_or_create_index(repo_id)
            source_files = [f for f in scan_result["files"] if f.get("is_source")]
            num_chunks = rag_index.build_index(repo_path, source_files)
            logger.info(f"RAG index built with {num_chunks} chunks")
        except Exception as e:
            logger.error(f"RAG index build failed: {e}")

        # 15. Build function/class detail lists
        functions = [
            FunctionDetail(**{k: v for k, v in f.items() if k in FunctionDetail.model_fields})
            for f in code_analysis["functions"][:100]
        ]
        classes = [
            ClassDetail(**{k: v for k, v in c.items() if k in ClassDetail.model_fields})
            for c in code_analysis["classes"][:50]
        ]

        # Build response
        response = AnalysisResponse(
            repo_id=repo_id,
            metadata=metadata,
            statistics=stats,
            languages=languages,
            file_tree=file_tree,
            code_quality=quality,
            dependencies=[DependencyInfo(**d) for d in deps],
            important_files=important_files,
            ai_insights=ai_insights,
            functions=functions,
            classes=classes,
            analyzed_at=datetime.now(timezone.utc).isoformat(),
        )

        # Cache the result
        _analysis_cache[repo_id] = response

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Analysis failed for {request.url}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    finally:
        if repo_path:
            cleanup_repo(repo_path)


@router.get("/{owner}/{repo_name}")
async def get_analysis(owner: str, repo_name: str):
    """Retrieve cached analysis results."""
    repo_id = f"{owner}/{repo_name}"
    if repo_id not in _analysis_cache:
        raise HTTPException(status_code=404, detail="Repository not analyzed yet.")
    return _analysis_cache[repo_id]


@router.get("/{owner}/{repo_name}/statistics")
async def get_statistics(owner: str, repo_name: str):
    """Retrieve repository statistics."""
    repo_id = f"{owner}/{repo_name}"
    if repo_id not in _analysis_cache:
        raise HTTPException(status_code=404, detail="Repository not analyzed yet.")
    return _analysis_cache[repo_id].statistics


def _convert_file_tree(tree_data: list[dict]) -> list[FileTreeNode]:
    """Convert raw tree data to Pydantic models."""
    nodes = []
    for item in tree_data:
        node = FileTreeNode(
            name=item["name"],
            path=item.get("path", item["name"]),
            is_dir=item["is_dir"],
            children=_convert_file_tree(item.get("children", [])),
            language=item.get("language"),
            lines=item.get("lines"),
        )
        nodes.append(node)
    return nodes


def _read_key_files(
    repo_path: str,
    important_files: list[dict],
    python_files: list[dict],
) -> dict[str, str]:
    """Read contents of key files for AI context."""
    root = Path(repo_path)
    contents: dict[str, str] = {}
    total_chars = 0
    max_total = settings.max_tokens_for_ai * 3

    # Prioritize: README, main entry points, then other important files
    priority_names = {"README.md", "readme.md", "main.py", "app.py", "server.py"}

    # Sort files by priority
    sorted_files = sorted(
        important_files,
        key=lambda f: (0 if f["name"] in priority_names else 1, f["name"]),
    )

    for file_info in sorted_files[:settings.max_files_for_ai]:
        if total_chars >= max_total:
            break
        file_path = root / file_info["path"]
        content = read_file_content(file_path)
        if content:
            contents[file_info["path"]] = content
            total_chars += len(content)

    # Add some Python files if we have budget
    for file_info in python_files[:10]:
        if total_chars >= max_total:
            break
        if file_info["path"] not in contents:
            file_path = root / file_info["path"]
            content = read_file_content(file_path)
            if content:
                contents[file_info["path"]] = content
                total_chars += len(content)

    return contents
