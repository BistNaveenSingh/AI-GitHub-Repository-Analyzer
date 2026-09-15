"""
Code metrics calculations — LOC, complexity, maintainability scoring.
"""
from dataclasses import dataclass
from typing import Optional

try:
    from radon.complexity import cc_visit
    from radon.metrics import mi_visit
    RADON_AVAILABLE = True
except ImportError:
    RADON_AVAILABLE = False


@dataclass
class FileMetrics:
    """Metrics for a single file."""
    file_path: str
    total_lines: int
    code_lines: int
    avg_complexity: float
    max_complexity: int
    maintainability_index: Optional[float]
    num_functions: int
    num_classes: int
    is_large_file: bool  # > 500 lines
    has_long_functions: bool  # functions > 50 lines


@dataclass
class QualityIssue:
    """A detected code quality issue."""
    severity: str  # LOW, MEDIUM, HIGH
    category: str
    message: str
    file_path: str
    line: Optional[int] = None


def calculate_complexity_radon(source: str) -> list[dict]:
    """Calculate cyclomatic complexity using radon if available."""
    if not RADON_AVAILABLE:
        return []

    try:
        results = cc_visit(source)
        return [
            {
                "name": block.name,
                "type": block.letter,
                "complexity": block.complexity,
                "lineno": block.lineno,
                "rank": block.fullname if hasattr(block, "fullname") else "",
            }
            for block in results
        ]
    except Exception:
        return []


def calculate_maintainability(source: str) -> Optional[float]:
    """Calculate maintainability index using radon."""
    if not RADON_AVAILABLE:
        return None
    try:
        return mi_visit(source, multi=False)
    except Exception:
        return None


def calculate_quality_score(
    total_files: int,
    issues: list[QualityIssue],
    avg_complexity: float,
    maintainability: Optional[float],
    missing_docstring_ratio: float,
) -> int:
    """
    Calculate an overall code quality score from 0-100.

    Scoring:
    - Start at 100
    - Deduct for HIGH issues (-5 each, max -25)
    - Deduct for MEDIUM issues (-3 each, max -20)
    - Deduct for LOW issues (-1 each, max -10)
    - Deduct for high complexity (-1 per point above 5, max -15)
    - Deduct for low maintainability (-1 per point below 50, max -15)
    - Deduct for missing docstrings (-15 * ratio)
    """
    score = 100

    high_count = sum(1 for i in issues if i.severity == "HIGH")
    med_count = sum(1 for i in issues if i.severity == "MEDIUM")
    low_count = sum(1 for i in issues if i.severity == "LOW")

    score -= min(high_count * 5, 25)
    score -= min(med_count * 3, 20)
    score -= min(low_count * 1, 10)

    if avg_complexity > 5:
        score -= min(int(avg_complexity - 5), 15)

    if maintainability is not None and maintainability < 50:
        score -= min(int(50 - maintainability), 15)

    score -= int(missing_docstring_ratio * 15)

    return max(0, min(100, score))


def detect_quality_issues(
    file_path: str,
    source: str,
    total_lines: int,
    functions: list,
    classes: list,
    broad_exceptions: int,
    todo_comments: list,
) -> list[QualityIssue]:
    """Detect code quality issues in a file."""
    issues: list[QualityIssue] = []

    # Large file
    if total_lines > 500:
        issues.append(QualityIssue(
            severity="MEDIUM",
            category="file_size",
            message=f"Large file with {total_lines} lines",
            file_path=file_path,
        ))

    # Long functions
    for func in functions:
        if func.num_lines > 50:
            issues.append(QualityIssue(
                severity="MEDIUM",
                category="function_length",
                message=f"Function '{func.name}' is {func.num_lines} lines long",
                file_path=file_path,
                line=func.lineno,
            ))

        # High complexity
        if func.complexity > 10:
            issues.append(QualityIssue(
                severity="MEDIUM" if func.complexity <= 20 else "HIGH",
                category="complexity",
                message=f"Function '{func.name}' has complexity {func.complexity}",
                file_path=file_path,
                line=func.lineno,
            ))

        # Missing docstring on public functions
        if not func.has_docstring and not func.name.startswith("_"):
            issues.append(QualityIssue(
                severity="LOW",
                category="documentation",
                message=f"Function '{func.name}' is missing a docstring",
                file_path=file_path,
                line=func.lineno,
            ))

    # Classes missing docstrings
    for cls in classes:
        if not cls.has_docstring:
            issues.append(QualityIssue(
                severity="LOW",
                category="documentation",
                message=f"Class '{cls.name}' is missing a docstring",
                file_path=file_path,
                line=cls.lineno,
            ))

    # Broad exception handling
    if broad_exceptions > 0:
        issues.append(QualityIssue(
            severity="LOW",
            category="exception_handling",
            message=f"{broad_exceptions} broad exception handler(s) (bare except or except Exception)",
            file_path=file_path,
        ))

    # TODO/FIXME
    for todo in todo_comments:
        issues.append(QualityIssue(
            severity="LOW",
            category="todo",
            message=f"{todo['type']}: {todo['message']}",
            file_path=file_path,
            line=todo["line"],
        ))

    return issues
