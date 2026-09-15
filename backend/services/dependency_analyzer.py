"""
Dependency analyzer — parses dependency files to extract project dependencies.
"""
import re
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def analyze_dependencies(repo_path: str, dependency_files: list[str]) -> list[dict]:
    """
    Parse dependency files and extract dependency information.

    Args:
        repo_path: Path to the cloned repository.
        dependency_files: List of relative paths to dependency files.

    Returns:
        List of dependency dicts with 'name', 'version', and 'source_file'.
    """
    root = Path(repo_path)
    all_deps: list[dict] = []
    seen: set[str] = set()

    for dep_file in dependency_files:
        file_path = root / dep_file
        if not file_path.exists():
            continue

        file_name = Path(dep_file).name

        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
        except (OSError, UnicodeDecodeError):
            continue

        deps: list[dict] = []

        if file_name in ("requirements.txt", "requirements-dev.txt", "requirements_dev.txt"):
            deps = _parse_requirements_txt(content, dep_file)
        elif file_name == "pyproject.toml":
            deps = _parse_pyproject_toml(content, dep_file)
        elif file_name == "Pipfile":
            deps = _parse_pipfile(content, dep_file)
        elif file_name == "package.json":
            deps = _parse_package_json(content, dep_file)
        elif file_name == "go.mod":
            deps = _parse_go_mod(content, dep_file)

        for dep in deps:
            key = dep["name"].lower()
            if key not in seen:
                seen.add(key)
                all_deps.append(dep)

    return all_deps


def _parse_requirements_txt(content: str, source_file: str) -> list[dict]:
    """Parse a requirements.txt file."""
    deps = []
    for line in content.splitlines():
        line = line.strip()
        # Skip comments, empty lines, and options
        if not line or line.startswith("#") or line.startswith("-"):
            continue

        # Handle -r / -c includes
        if line.startswith(("-r ", "-c ")):
            continue

        # Parse package==version, package>=version, package~=version, etc.
        match = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*([><=!~]+\s*[\d\.\*]+)?", line)
        if match:
            name = match.group(1)
            version = match.group(2).strip() if match.group(2) else None
            deps.append({
                "name": name,
                "version": version,
                "source_file": source_file,
            })

    return deps


def _parse_pyproject_toml(content: str, source_file: str) -> list[dict]:
    """Parse dependencies from pyproject.toml (basic regex approach)."""
    deps = []

    # Find the dependencies section
    in_deps = False
    for line in content.splitlines():
        stripped = line.strip()

        if stripped == "dependencies = [":
            in_deps = True
            continue
        elif stripped in ("dependencies = []",):
            continue
        elif in_deps and stripped == "]":
            in_deps = False
            continue

        if in_deps:
            # Match "package>=version" or "package" in quotes
            match = re.match(r'["\']([a-zA-Z0-9_\-\.]+)\s*([><=!~]+\s*[\d\.\*]+)?["\']', stripped)
            if match:
                deps.append({
                    "name": match.group(1),
                    "version": match.group(2).strip() if match.group(2) else None,
                    "source_file": source_file,
                })

    # Also try to find install_requires
    for match in re.finditer(r'"([a-zA-Z0-9_\-\.]+)\s*([><=!~]+\s*[\d\.\*]+)?"', content):
        name = match.group(1)
        # Filter out non-package strings
        if len(name) > 1 and not name.startswith((".", "/", "http")):
            # Simple heuristic: looks like a package name
            if re.match(r'^[a-zA-Z][a-zA-Z0-9_\-]*$', name):
                version = match.group(2).strip() if match.group(2) else None
                if not any(d["name"] == name for d in deps):
                    deps.append({
                        "name": name,
                        "version": version,
                        "source_file": source_file,
                    })

    return deps


def _parse_pipfile(content: str, source_file: str) -> list[dict]:
    """Parse a Pipfile."""
    deps = []
    in_packages = False

    for line in content.splitlines():
        stripped = line.strip()

        if stripped in ("[packages]", "[dev-packages]"):
            in_packages = True
            continue
        elif stripped.startswith("["):
            in_packages = False
            continue

        if in_packages and "=" in stripped:
            match = re.match(r'([a-zA-Z0-9_\-\.]+)\s*=\s*"?([^"]*)"?', stripped)
            if match:
                name = match.group(1)
                version = match.group(2) if match.group(2) != "*" else None
                deps.append({
                    "name": name,
                    "version": version,
                    "source_file": source_file,
                })

    return deps


def _parse_package_json(content: str, source_file: str) -> list[dict]:
    """Parse a package.json file."""
    import json
    deps = []

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return deps

    for section in ("dependencies", "devDependencies"):
        packages = data.get(section, {})
        if isinstance(packages, dict):
            for name, version in packages.items():
                deps.append({
                    "name": name,
                    "version": version,
                    "source_file": source_file,
                })

    return deps


def _parse_go_mod(content: str, source_file: str) -> list[dict]:
    """Parse a go.mod file."""
    deps = []
    in_require = False

    for line in content.splitlines():
        stripped = line.strip()

        if stripped.startswith("require ("):
            in_require = True
            continue
        elif stripped == ")" and in_require:
            in_require = False
            continue

        if in_require or stripped.startswith("require "):
            match = re.match(r"(?:require\s+)?([^\s]+)\s+([^\s]+)", stripped)
            if match:
                deps.append({
                    "name": match.group(1),
                    "version": match.group(2),
                    "source_file": source_file,
                })

    return deps
