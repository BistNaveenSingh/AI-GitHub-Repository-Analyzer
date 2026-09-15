"""
Tests for language detection and file classification.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analyzer.file_detector import (
    detect_language,
    is_source_file,
    is_binary_file,
    should_ignore_dir,
    is_important_file,
    calculate_language_distribution,
)


class TestLanguageDetection:
    """Test language detection by file extension."""

    def test_python(self):
        assert detect_language("main.py") == "Python"

    def test_javascript(self):
        assert detect_language("app.js") == "JavaScript"

    def test_typescript(self):
        assert detect_language("index.ts") == "TypeScript"

    def test_java(self):
        assert detect_language("Main.java") == "Java"

    def test_go(self):
        assert detect_language("main.go") == "Go"

    def test_rust(self):
        assert detect_language("lib.rs") == "Rust"

    def test_html(self):
        assert detect_language("index.html") == "HTML"

    def test_css(self):
        assert detect_language("styles.css") == "CSS"

    def test_json(self):
        assert detect_language("package.json") == "JSON"

    def test_yaml(self):
        assert detect_language("config.yaml") == "YAML"
        assert detect_language("config.yml") == "YAML"

    def test_unknown_extension(self):
        assert detect_language("file.xyz") is None

    def test_dockerfile(self):
        assert detect_language("Dockerfile") == "Dockerfile"


class TestFileClassification:
    """Test file classification functions."""

    def test_source_file(self):
        assert is_source_file("main.py") is True
        assert is_source_file("app.js") is True

    def test_non_source_file(self):
        assert is_source_file("config.json") is False
        assert is_source_file("readme.md") is False

    def test_binary_file(self):
        assert is_binary_file("image.png") is True
        assert is_binary_file("archive.zip") is True
        assert is_binary_file("data.db") is True

    def test_non_binary_file(self):
        assert is_binary_file("main.py") is False
        assert is_binary_file("readme.md") is False

    def test_ignore_dirs(self):
        assert should_ignore_dir("node_modules") is True
        assert should_ignore_dir("__pycache__") is True
        assert should_ignore_dir(".git") is True
        assert should_ignore_dir("venv") is True
        assert should_ignore_dir("src") is False

    def test_important_files(self):
        assert is_important_file("README.md") is True
        assert is_important_file("main.py") is True
        assert is_important_file("requirements.txt") is True
        assert is_important_file("Dockerfile") is True
        assert is_important_file("random_file.py") is False


class TestLanguageDistribution:
    """Test language distribution calculation."""

    def test_basic_distribution(self):
        files = {
            "a.py": "Python",
            "b.py": "Python",
            "c.js": "JavaScript",
        }
        dist = calculate_language_distribution(files)
        assert "Python" in dist
        assert dist["Python"]["count"] == 2
        assert dist["Python"]["percentage"] > 50

    def test_empty_distribution(self):
        dist = calculate_language_distribution({})
        assert len(dist) == 0

    def test_single_language(self):
        files = {"a.py": "Python", "b.py": "Python"}
        dist = calculate_language_distribution(files)
        assert dist["Python"]["percentage"] == 100.0
