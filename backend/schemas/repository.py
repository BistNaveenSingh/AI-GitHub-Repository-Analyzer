"""
Pydantic schemas for API request/response models.
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import datetime


# ── Request Models ──────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Request to analyze a GitHub repository."""
    url: str = Field(..., description="GitHub repository URL")


class ChatRequest(BaseModel):
    """Request to chat with a repository."""
    repo_id: str = Field(..., description="Repository identifier (owner/name)")
    question: str = Field(..., description="User question about the repository")


# ── Response Models ─────────────────────────────────────────────────

class RepoMetadata(BaseModel):
    """GitHub repository metadata."""
    name: str
    owner: str
    full_name: str
    description: Optional[str] = None
    stars: int = 0
    forks: int = 0
    open_issues: int = 0
    default_branch: str = "main"
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    license: Optional[str] = None
    primary_language: Optional[str] = None
    url: str
    size_kb: int = 0


class RepoStatistics(BaseModel):
    """Aggregated repository statistics."""
    total_files: int = 0
    source_files: int = 0
    python_files: int = 0
    total_lines: int = 0
    code_lines: int = 0
    comment_lines: int = 0
    blank_lines: int = 0
    num_functions: int = 0
    num_classes: int = 0
    num_imports: int = 0
    num_dependencies: int = 0
    num_todo_comments: int = 0
    avg_complexity: float = 0.0
    max_complexity: int = 0


class LanguageInfo(BaseModel):
    """Language distribution entry."""
    language: str
    count: int
    percentage: float


class FileTreeNode(BaseModel):
    """A node in the project file tree."""
    name: str
    path: str
    is_dir: bool
    children: list["FileTreeNode"] = []
    language: Optional[str] = None
    lines: Optional[int] = None


class FunctionDetail(BaseModel):
    """Details about a detected function."""
    name: str
    file_path: str
    lineno: int
    args: list[str] = []
    is_async: bool = False
    is_method: bool = False
    has_docstring: bool = False
    complexity: int = 1
    num_lines: int = 0


class ClassDetail(BaseModel):
    """Details about a detected class."""
    name: str
    file_path: str
    lineno: int
    bases: list[str] = []
    num_methods: int = 0
    has_docstring: bool = False
    num_lines: int = 0


class QualityIssueResponse(BaseModel):
    """A code quality issue."""
    severity: str
    category: str
    message: str
    file_path: str
    line: Optional[int] = None


class CodeQuality(BaseModel):
    """Code quality analysis results."""
    overall_score: int = 0
    issues: list[QualityIssueResponse] = []
    total_issues: int = 0
    high_issues: int = 0
    medium_issues: int = 0
    low_issues: int = 0


class DependencyInfo(BaseModel):
    """A detected dependency."""
    name: str
    version: Optional[str] = None
    source_file: str


class ImportantFile(BaseModel):
    """An important file with its description."""
    name: str
    path: str
    description: str
    lines: Optional[int] = None


class AIInsights(BaseModel):
    """AI-generated insights about the repository."""
    project_overview: Optional[str] = None
    architecture: Optional[str] = None
    file_explanations: dict[str, str] = {}
    error: Optional[str] = None


class ChatResponse(BaseModel):
    """Response from the repository chat."""
    answer: str
    relevant_files: list[str] = []
    error: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Complete analysis response."""
    repo_id: str
    metadata: RepoMetadata
    statistics: RepoStatistics
    languages: list[LanguageInfo] = []
    file_tree: list[FileTreeNode] = []
    code_quality: CodeQuality = CodeQuality()
    dependencies: list[DependencyInfo] = []
    important_files: list[ImportantFile] = []
    ai_insights: AIInsights = AIInsights()
    functions: list[FunctionDetail] = []
    classes: list[ClassDetail] = []
    analyzed_at: str = ""


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    version: str = "1.0.0"
