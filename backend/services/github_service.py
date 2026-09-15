"""
GitHub API integration — URL validation, metadata fetching, repository cloning.
"""
import re
import shutil
import tempfile
import logging
from pathlib import Path
from typing import Optional

import httpx
from git import Repo, GitCommandError

from backend.config import settings

logger = logging.getLogger(__name__)

GITHUB_URL_PATTERN = re.compile(
    r"^https?://github\.com/(?P<owner>[a-zA-Z0-9\-_.]+)/(?P<repo>[a-zA-Z0-9\-_.]+)/?$"
)

GITHUB_API_BASE = "https://api.github.com"


def validate_github_url(url: str) -> Optional[dict[str, str]]:
    """
    Validate a GitHub repository URL.

    Returns dict with 'owner' and 'repo' if valid, None otherwise.
    """
    url = url.strip().rstrip("/")
    match = GITHUB_URL_PATTERN.match(url)
    if not match:
        return None
    return {
        "owner": match.group("owner"),
        "repo": match.group("repo").removesuffix(".git"),
    }


async def fetch_repo_metadata(owner: str, repo: str) -> dict:
    """
    Fetch repository metadata from the GitHub REST API.

    Returns parsed JSON response or raises an exception.
    """
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}"
    headers = {"Accept": "application/vnd.github.v3+json"}

    if settings.github_token:
        headers["Authorization"] = f"token {settings.github_token}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)

        if response.status_code == 404:
            raise ValueError(f"Repository '{owner}/{repo}' not found. Make sure it exists and is public.")
        elif response.status_code == 403:
            raise ValueError("GitHub API rate limit exceeded. Set GITHUB_TOKEN in .env to increase limits.")
        elif response.status_code != 200:
            raise ValueError(f"GitHub API error: {response.status_code}")

        data = response.json()

    return {
        "name": data.get("name", repo),
        "owner": data.get("owner", {}).get("login", owner),
        "full_name": data.get("full_name", f"{owner}/{repo}"),
        "description": data.get("description"),
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "open_issues": data.get("open_issues_count", 0),
        "default_branch": data.get("default_branch", "main"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "license": data.get("license", {}).get("name") if data.get("license") else None,
        "primary_language": data.get("language"),
        "url": data.get("html_url", f"https://github.com/{owner}/{repo}"),
        "size_kb": data.get("size", 0),
    }


async def fetch_repo_languages(owner: str, repo: str) -> dict[str, int]:
    """Fetch language distribution from the GitHub API."""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/languages"
    headers = {"Accept": "application/vnd.github.v3+json"}

    if settings.github_token:
        headers["Authorization"] = f"token {settings.github_token}"

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            return response.json()
    return {}


def clone_repository(owner: str, repo: str) -> str:
    """
    Clone a GitHub repository to a temporary directory.

    Returns the path to the cloned repository.
    Raises ValueError on failure.
    """
    clone_url = f"https://github.com/{owner}/{repo}.git"
    temp_dir = tempfile.mkdtemp(prefix=f"analyzer_{owner}_{repo}_")

    logger.info(f"Cloning {clone_url} to {temp_dir}")

    try:
        Repo.clone_from(
            clone_url,
            temp_dir,
            depth=1,  # Shallow clone for speed
            single_branch=True,
        )
    except GitCommandError as e:
        cleanup_repo(temp_dir)
        error_msg = str(e).lower()
        if "not found" in error_msg or "does not exist" in error_msg:
            raise ValueError(f"Repository '{owner}/{repo}' not found or is private.")
        raise ValueError(f"Failed to clone repository: {e}")

    return temp_dir


def cleanup_repo(repo_path: str) -> None:
    """Clean up a cloned repository directory."""
    try:
        if Path(repo_path).exists():
            shutil.rmtree(repo_path, ignore_errors=True)
            logger.info(f"Cleaned up {repo_path}")
    except Exception as e:
        logger.warning(f"Failed to cleanup {repo_path}: {e}")
