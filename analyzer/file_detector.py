"""
File type detection, language classification, and important file identification.
"""
from pathlib import Path
from typing import Optional

# Extension → Language mapping
LANGUAGE_MAP: dict[str, str] = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".jsx": "JavaScript",
    ".java": "Java",
    ".c": "C",
    ".cpp": "C++",
    ".cc": "C++",
    ".h": "C",
    ".hpp": "C++",
    ".go": "Go",
    ".rs": "Rust",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".scala": "Scala",
    ".r": "R",
    ".R": "R",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SASS",
    ".less": "LESS",
    ".sql": "SQL",
    ".sh": "Shell",
    ".bash": "Shell",
    ".ps1": "PowerShell",
    ".md": "Markdown",
    ".rst": "reStructuredText",
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".xml": "XML",
    ".csv": "CSV",
    ".dockerfile": "Dockerfile",
}

# Source code extensions (not config/data)
SOURCE_EXTENSIONS: set[str] = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".c", ".cpp", ".cc",
    ".h", ".hpp", ".go", ".rs", ".rb", ".php", ".swift", ".kt", ".scala",
    ".r", ".R", ".html", ".htm", ".css", ".scss", ".sql", ".sh",
}

# Directories to always ignore during scanning
IGNORE_DIRS: set[str] = {
    ".git", "node_modules", "venv", ".venv", "__pycache__", "dist",
    "build", ".idea", ".vscode", ".mypy_cache", ".pytest_cache",
    ".tox", ".eggs", "egg-info", ".nox", "htmlcov", ".coverage",
    ".next", ".nuxt", "vendor", "target", "bower_components",
    ".terraform", ".serverless",
}

# Binary file extensions to skip
BINARY_EXTENSIONS: set[str] = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
    ".mp3", ".mp4", ".wav", ".avi", ".mov",
    ".zip", ".tar", ".gz", ".bz2", ".rar", ".7z",
    ".exe", ".dll", ".so", ".dylib",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".pyc", ".pyo", ".class", ".o", ".obj",
    ".woff", ".woff2", ".ttf", ".eot",
    ".db", ".sqlite", ".sqlite3",
    ".pkl", ".pickle", ".bin", ".dat",
}

# Important file patterns
IMPORTANT_FILES: dict[str, str] = {
    "README.md": "Project documentation and overview",
    "README.rst": "Project documentation and overview",
    "readme.md": "Project documentation and overview",
    "main.py": "Application entry point",
    "app.py": "Application entry point",
    "server.py": "Server entry point",
    "manage.py": "Django management script",
    "wsgi.py": "WSGI application entry point",
    "asgi.py": "ASGI application entry point",
    "requirements.txt": "Python dependencies",
    "pyproject.toml": "Python project configuration and dependencies",
    "setup.py": "Python package setup script",
    "setup.cfg": "Python package configuration",
    "Pipfile": "Pipenv dependencies",
    "package.json": "Node.js dependencies and scripts",
    "Dockerfile": "Docker container definition",
    "docker-compose.yml": "Docker service orchestration",
    "docker-compose.yaml": "Docker service orchestration",
    "Makefile": "Build automation commands",
    ".env.example": "Environment variable template",
    "config.py": "Application configuration",
    "settings.py": "Application settings",
    "urls.py": "URL routing configuration",
    "models.py": "Database models",
    "views.py": "View/controller definitions",
    "serializers.py": "Data serialization definitions",
    "conftest.py": "Test configuration and fixtures",
    "tox.ini": "Test automation configuration",
    "go.mod": "Go module dependencies",
    "Cargo.toml": "Rust project dependencies",
    "pom.xml": "Java Maven project configuration",
    "build.gradle": "Java Gradle build configuration",
    "Gemfile": "Ruby dependencies",
    "composer.json": "PHP dependencies",
}

DEPENDENCY_FILES: set[str] = {
    "requirements.txt", "requirements-dev.txt", "requirements_dev.txt",
    "pyproject.toml", "setup.py", "setup.cfg", "Pipfile", "Pipfile.lock",
    "package.json", "package-lock.json", "yarn.lock",
    "go.mod", "go.sum",
    "Cargo.toml", "Cargo.lock",
    "pom.xml", "build.gradle", "build.gradle.kts",
    "Gemfile", "Gemfile.lock",
    "composer.json", "composer.lock",
}


def detect_language(file_path: str) -> Optional[str]:
    """Detect programming language from file extension."""
    ext = Path(file_path).suffix.lower()
    # Special case for Dockerfile
    if Path(file_path).name.lower() in ("dockerfile", "containerfile"):
        return "Dockerfile"
    return LANGUAGE_MAP.get(ext)


def is_source_file(file_path: str) -> bool:
    """Check if a file is a source code file."""
    ext = Path(file_path).suffix.lower()
    return ext in SOURCE_EXTENSIONS


def is_binary_file(file_path: str) -> bool:
    """Check if a file is likely binary based on extension."""
    ext = Path(file_path).suffix.lower()
    return ext in BINARY_EXTENSIONS


def should_ignore_dir(dir_name: str) -> bool:
    """Check if a directory should be ignored during scanning."""
    return dir_name in IGNORE_DIRS or dir_name.startswith(".")


def is_important_file(file_name: str) -> bool:
    """Check if a file is considered important."""
    return file_name in IMPORTANT_FILES


def get_file_importance(file_name: str) -> Optional[str]:
    """Get the importance description for a file."""
    return IMPORTANT_FILES.get(file_name)


def is_dependency_file(file_name: str) -> bool:
    """Check if a file is a dependency specification file."""
    return file_name in DEPENDENCY_FILES


def calculate_language_distribution(file_languages: dict[str, str]) -> dict[str, dict]:
    """
    Calculate language distribution from file → language mapping.

    Returns dict of language → {count, percentage, bytes}.
    """
    lang_counts: dict[str, int] = {}
    for lang in file_languages.values():
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    total = sum(lang_counts.values()) if lang_counts else 1
    distribution = {}
    for lang, count in sorted(lang_counts.items(), key=lambda x: -x[1]):
        distribution[lang] = {
            "count": count,
            "percentage": round((count / total) * 100, 1),
        }
    return distribution
