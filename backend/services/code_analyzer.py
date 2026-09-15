"""
Code analyzer service — runs AST analysis across all Python files in a repository.
"""
import logging
from pathlib import Path
from typing import Optional

from analyzer.ast_analyzer import analyze_python_file, FileAnalysis
from analyzer.metrics import (
    detect_quality_issues,
    calculate_quality_score,
    calculate_complexity_radon,
    calculate_maintainability,
    QualityIssue,
)
from backend.config import settings

logger = logging.getLogger(__name__)


def analyze_repository_code(repo_path: str, python_files: list[dict]) -> dict:
    """
    Run Python AST analysis on all Python files in the repository.

    Args:
        repo_path: Path to the cloned repository.
        python_files: List of file info dicts with 'path' key.

    Returns:
        dict with aggregated analysis results.
    """
    root = Path(repo_path)
    file_analyses: list[FileAnalysis] = []
    all_functions: list[dict] = []
    all_classes: list[dict] = []
    all_imports: list[dict] = []
    all_issues: list[QualityIssue] = []
    all_todos: list[dict] = []

    total_code_lines = 0
    total_comment_lines = 0
    total_blank_lines = 0
    total_complexity = 0
    max_complexity = 0
    function_count = 0
    maintainability_scores: list[float] = []

    for file_info in python_files[:settings.max_files_to_analyze]:
        file_path = root / file_info["path"]
        if not file_path.exists():
            continue

        try:
            source = file_path.read_text(encoding="utf-8", errors="replace")
        except (OSError, UnicodeDecodeError):
            continue

        # Run AST analysis
        analysis = analyze_python_file(file_info["path"], source)
        file_analyses.append(analysis)

        if analysis.syntax_error:
            logger.warning(f"Syntax error in {file_info['path']}: {analysis.syntax_error}")
            continue

        total_code_lines += analysis.code_lines
        total_comment_lines += analysis.comment_lines
        total_blank_lines += analysis.blank_lines

        # Collect functions
        for func in analysis.functions:
            all_functions.append({
                "name": func.name,
                "file_path": file_info["path"],
                "lineno": func.lineno,
                "args": func.args,
                "is_async": func.is_async,
                "is_method": func.is_method,
                "has_docstring": func.has_docstring,
                "complexity": func.complexity,
                "num_lines": func.num_lines,
            })
            total_complexity += func.complexity
            max_complexity = max(max_complexity, func.complexity)
            function_count += 1

        # Collect class methods as functions too
        for cls in analysis.classes:
            for method in cls.methods:
                all_functions.append({
                    "name": f"{cls.name}.{method.name}",
                    "file_path": file_info["path"],
                    "lineno": method.lineno,
                    "args": method.args,
                    "is_async": method.is_async,
                    "is_method": True,
                    "has_docstring": method.has_docstring,
                    "complexity": method.complexity,
                    "num_lines": method.num_lines,
                })
                total_complexity += method.complexity
                max_complexity = max(max_complexity, method.complexity)
                function_count += 1

        # Collect classes
        for cls in analysis.classes:
            all_classes.append({
                "name": cls.name,
                "file_path": file_info["path"],
                "lineno": cls.lineno,
                "bases": cls.bases,
                "num_methods": len(cls.methods),
                "has_docstring": cls.has_docstring,
                "num_lines": cls.num_lines,
            })

        # Collect imports
        for imp in analysis.imports:
            all_imports.append({
                "module": imp.module,
                "names": imp.names,
                "file_path": file_info["path"],
            })

        # Collect TODOs
        for todo in analysis.todo_comments:
            todo["file_path"] = file_info["path"]
            all_todos.append(todo)

        # Detect quality issues
        issues = detect_quality_issues(
            file_path=file_info["path"],
            source=source,
            total_lines=analysis.total_lines,
            functions=analysis.functions,
            classes=analysis.classes,
            broad_exceptions=analysis.broad_exceptions,
            todo_comments=analysis.todo_comments,
        )
        all_issues.extend(issues)

        # Calculate maintainability
        mi = calculate_maintainability(source)
        if mi is not None:
            maintainability_scores.append(mi)

    # Aggregate metrics
    avg_complexity = (total_complexity / function_count) if function_count > 0 else 0
    avg_maintainability = (
        sum(maintainability_scores) / len(maintainability_scores)
        if maintainability_scores else None
    )

    # Missing docstring ratio
    public_functions = [f for f in all_functions if not f["name"].startswith("_")]
    missing_docstrings = sum(1 for f in public_functions if not f["has_docstring"])
    missing_docstring_ratio = (
        missing_docstrings / len(public_functions) if public_functions else 0
    )

    # Calculate quality score
    quality_score = calculate_quality_score(
        total_files=len(python_files),
        issues=all_issues,
        avg_complexity=avg_complexity,
        maintainability=avg_maintainability,
        missing_docstring_ratio=missing_docstring_ratio,
    )

    # Count issue severities
    high_count = sum(1 for i in all_issues if i.severity == "HIGH")
    medium_count = sum(1 for i in all_issues if i.severity == "MEDIUM")
    low_count = sum(1 for i in all_issues if i.severity == "LOW")

    return {
        "functions": all_functions,
        "classes": all_classes,
        "imports": all_imports,
        "todos": all_todos,
        "quality": {
            "overall_score": quality_score,
            "issues": [
                {
                    "severity": i.severity,
                    "category": i.category,
                    "message": i.message,
                    "file_path": i.file_path,
                    "line": i.line,
                }
                for i in all_issues
            ],
            "total_issues": len(all_issues),
            "high_issues": high_count,
            "medium_issues": medium_count,
            "low_issues": low_count,
        },
        "statistics": {
            "code_lines": total_code_lines,
            "comment_lines": total_comment_lines,
            "blank_lines": total_blank_lines,
            "num_functions": len(all_functions),
            "num_classes": len(all_classes),
            "num_imports": len(all_imports),
            "num_todo_comments": len(all_todos),
            "avg_complexity": round(avg_complexity, 2),
            "max_complexity": max_complexity,
        },
    }
