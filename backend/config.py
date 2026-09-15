"""
Application configuration loaded from environment variables.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    # API Keys
    openai_api_key: Optional[str] = None
    github_token: Optional[str] = None

    # OpenAI
    openai_model: str = "gpt-4o-mini"

    # Backend
    backend_url: str = "http://localhost:8000"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    # Database
    database_url: str = "sqlite:///./data/analyzer.db"

    # Limits
    max_repo_size_mb: int = 500
    max_file_size_kb: int = 500
    max_files_to_analyze: int = 500
    max_files_for_ai: int = 30
    max_tokens_for_ai: int = 12000

    # Embeddings
    embedding_model: str = "all-MiniLM-L6-v2"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()
