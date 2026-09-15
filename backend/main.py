"""
FastAPI application entry point.

AI GitHub Repository Analyzer — Backend API
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.routes.repository import router as repository_router
from backend.routes.chat import router as chat_router
from backend.schemas.repository import HealthResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown."""
    logger.info("🚀 AI GitHub Repository Analyzer API starting...")
    logger.info(f"   OpenAI configured: {'✅' if settings.openai_api_key else '❌'}")
    logger.info(f"   GitHub token: {'✅' if settings.github_token else '❌ (public repos only)'}")
    logger.info(f"   Model: {settings.openai_model}")
    yield
    logger.info("👋 API shutting down...")


app = FastAPI(
    title="AI GitHub Repository Analyzer",
    description="Analyze, understand and explore any public GitHub repository with AI.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(repository_router)
app.include_router(chat_router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok", version="1.0.0")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=True,
    )
