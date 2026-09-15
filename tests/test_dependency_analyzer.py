"""
Tests for dependency analyzer.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.dependency_analyzer import (
    _parse_requirements_txt,
    _parse_package_json,
    _parse_go_mod,
)


class TestRequirementsTxtParser:
    """Test requirements.txt parsing."""

    def test_basic_packages(self):
        content = "flask\nrequests\nnumpy"
        deps = _parse_requirements_txt(content, "requirements.txt")
        names = [d["name"] for d in deps]
        assert "flask" in names
        assert "requests" in names
        assert "numpy" in names

    def test_versioned_packages(self):
        content = "flask==2.3.0\nrequests>=2.28.0\nnumpy~=1.24"
        deps = _parse_requirements_txt(content, "requirements.txt")
        assert len(deps) == 3
        flask_dep = [d for d in deps if d["name"] == "flask"][0]
        assert flask_dep["version"] is not None

    def test_comments_ignored(self):
        content = "# This is a comment\nflask\n# Another comment"
        deps = _parse_requirements_txt(content, "requirements.txt")
        assert len(deps) == 1

    def test_empty_lines_ignored(self):
        content = "flask\n\n\nrequests\n"
        deps = _parse_requirements_txt(content, "requirements.txt")
        assert len(deps) == 2

    def test_options_ignored(self):
        content = "--index-url https://pypi.org/simple\nflask"
        deps = _parse_requirements_txt(content, "requirements.txt")
        assert len(deps) == 1


class TestPackageJsonParser:
    """Test package.json parsing."""

    def test_basic_deps(self):
        content = '{"dependencies": {"react": "^18.0.0", "express": "^4.18.0"}}'
        deps = _parse_package_json(content, "package.json")
        names = [d["name"] for d in deps]
        assert "react" in names
        assert "express" in names

    def test_dev_deps(self):
        content = '{"devDependencies": {"jest": "^29.0.0"}}'
        deps = _parse_package_json(content, "package.json")
        assert len(deps) == 1
        assert deps[0]["name"] == "jest"

    def test_empty_deps(self):
        content = '{"name": "test"}'
        deps = _parse_package_json(content, "package.json")
        assert len(deps) == 0

    def test_invalid_json(self):
        content = "not valid json"
        deps = _parse_package_json(content, "package.json")
        assert len(deps) == 0


class TestGoModParser:
    """Test go.mod parsing."""

    def test_basic_requires(self):
        content = """module example.com/myapp

go 1.21

require (
    github.com/gin-gonic/gin v1.9.1
    github.com/lib/pq v1.10.9
)
"""
        deps = _parse_go_mod(content, "go.mod")
        assert len(deps) == 2
        names = [d["name"] for d in deps]
        assert "github.com/gin-gonic/gin" in names
