"""
Tests for GitHub URL validation.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.github_service import validate_github_url


class TestGitHubURLValidation:
    """Test GitHub URL validation."""

    def test_valid_url(self):
        result = validate_github_url("https://github.com/user/repo")
        assert result is not None
        assert result["owner"] == "user"
        assert result["repo"] == "repo"

    def test_valid_url_with_trailing_slash(self):
        result = validate_github_url("https://github.com/user/repo/")
        assert result is not None
        assert result["owner"] == "user"
        assert result["repo"] == "repo"

    def test_valid_url_with_dashes(self):
        result = validate_github_url("https://github.com/my-user/my-repo")
        assert result is not None
        assert result["owner"] == "my-user"
        assert result["repo"] == "my-repo"

    def test_valid_url_with_dots(self):
        result = validate_github_url("https://github.com/user/repo.name")
        assert result is not None
        assert result["repo"] == "repo.name"

    def test_valid_url_http(self):
        result = validate_github_url("http://github.com/user/repo")
        assert result is not None

    def test_invalid_url_empty(self):
        assert validate_github_url("") is None

    def test_invalid_url_not_github(self):
        assert validate_github_url("https://gitlab.com/user/repo") is None

    def test_invalid_url_no_repo(self):
        assert validate_github_url("https://github.com/user") is None

    def test_invalid_url_random_string(self):
        assert validate_github_url("not a url") is None

    def test_invalid_url_file_path(self):
        assert validate_github_url("/home/user/project") is None

    def test_whitespace_handling(self):
        result = validate_github_url("  https://github.com/user/repo  ")
        assert result is not None
        assert result["owner"] == "user"

    def test_git_suffix_stripped(self):
        result = validate_github_url("https://github.com/user/repo.git")
        assert result is not None
        assert result["repo"] == "repo"
