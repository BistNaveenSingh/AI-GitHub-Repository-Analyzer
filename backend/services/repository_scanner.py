"""
Repository scanner — walks directory tree, detects files, builds structure.
"""
import logging
from pathlib import Path
from typing import Optional

from analyzer.file_detector import (
    detect_language,
    is_binary_file,
    is_source_file,
    should_ignore_dir,
    is_important_file,
    get_file_importance,
    is_dependency_file,
    calculate_language_distribution,
)
from backend.config import settings

logger = logging.getLogger(__name__)


def scan_repository(repo_path: str) -> dict:
    """
    Scan a repository directory and return structured file information.

    Returns:
        dict with keys: files, file_tree, languages, important_files,
                        dependency_files, statistics
    """
    root = Path(repo_path)
    all_files: list[dict] = []
    important_files: list[dict] = []
    dependency_files: list[str] = []
    file_languages: dict[str, str] = {}
    total_lines = 0
    file_count = 0

    for item in _walk_directory(root):
        if file_count >= settings.max_files_to_analyze:
            logger.warning(f"File limit reached ({settings.max_files_to_analyze}), stopping scan.")
            break

        rel_path = str(item.relative_to(root)).replace("\\", "/")
        file_name = item.name

        # Skip binary files
        if is_binary_file(file_name):
            continue

        # Skip files that are too large
        try:
            file_size_kb = item.stat().st_size / 1024
            if file_size_kb > settings.max_file_size_kb:
                continue
        except OSError:
            continue

        # Detect language
        language = detect_language(rel_path)
        if language:
            file_languages[rel_path] = language

        # Count lines
        lines = _count_file_lines(item)
        total_lines += lines

        file_info = {
            "path": rel_path,
            "name": file_name,
            "language": language,
            "lines": lines,
            "size_kb": round(file_size_kb, 1),
            "is_source": is_source_file(file_name),
        }
        all_files.append(file_info)
        file_count += 1

        # Check if important
        if is_important_file(file_name):
            importance = get_file_importance(file_name)
            important_files.append({
                "name": file_name,
                "path": rel_path,
                "description": importance or "Project file",
                "lines": lines,
            })

        # Check if dependency file
        if is_dependency_file(file_name):
            dependency_files.append(rel_path)

    # Build file tree
    file_tree = _build_file_tree(root, max_depth=4)

    # Calculate language distribution
    languages = calculate_language_distribution(file_languages)

    # Count source files
    source_files = [f for f in all_files if f["is_source"]]
    python_files = [f for f in all_files if f["language"] == "Python"]

    statistics = {
        "total_files": len(all_files),
        "source_files": len(source_files),
        "python_files": len(python_files),
        "total_lines": total_lines,
    }

    return {
        "files": all_files,
        "file_tree": file_tree,
        "languages": languages,
        "important_files": important_files,
        "dependency_files": dependency_files,
        "statistics": statistics,
    }


def read_file_content(file_path: Path) -> Optional[str]:
    """Safely read file content as text."""
    try:
        return file_path.read_text(encoding="utf-8", errors="replace")
    except (OSError, UnicodeDecodeError):
        return None


def _walk_directory(root: Path):
    """Walk directory yielding files, respecting ignore patterns."""
    try:
        for item in sorted(root.iterdir()):
            if item.is_dir():
                if should_ignore_dir(item.name):
                    continue
                yield from _walk_directory(item)
            elif item.is_file():
                yield item
    except PermissionError:
        pass


def _count_file_lines(file_path: Path) -> int:
    """Count lines in a file."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            return sum(1 for _ in f)
    except (OSError, UnicodeDecodeError):
        return 0


def _build_file_tree(root: Path, max_depth: int = 4, current_depth: int = 0) -> list[dict]:
    """Build a hierarchical file tree structure."""
    if current_depth >= max_depth:
        return []

    tree: list[dict] = []
    try:
        items = sorted(root.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
    except PermissionError:
        return tree

    for item in items:
        if item.is_dir():
            if should_ignore_dir(item.name):
                continue
            children = _build_file_tree(item, max_depth, current_depth + 1)
            tree.append({
                "name": item.name,
                "path": str(item.relative_to(root.parent)).replace("\\", "/") if current_depth == 0 else item.name,
                "is_dir": True,
                "children": children,
            })
        elif item.is_file():
            if is_binary_file(item.name):
                continue
            tree.append({
                "name": item.name,
                "path": str(item.relative_to(root.parent)).replace("\\", "/") if current_depth == 0 else item.name,
                "is_dir": False,
                "children": [],
                "language": detect_language(item.name),
                "lines": _count_file_lines(item),
            })

    return tree
