"""
Comment Management & Engagement Bot - Main Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api import comments, videos, templates, metrics, auth, bulk_actions
from app.core.config import settings
from app.core.database import create_tables
from app.services.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    await create_tables()
    start_scheduler()
    yield
    # Shutdown
    stop_scheduler()


app = FastAPI(
    title="Comment Management & Engagement Bot",
    description="Automate comment moderation, responses, and engagement tracking for YouTube",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(comments.router, prefix="/api/comments", tags=["Comments"])
app.include_router(videos.router, prefix="/api/videos", tags=["Videos"])
app.include_router(templates.router, prefix="/api/templates", tags=["Templates"])
app.include_router(metrics.router, prefix="/api/metrics", tags=["Metrics"])
app.include_router(bulk_actions.router, prefix="/api/bulk", tags=["Bulk Actions"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Comment Management & Engagement Bot",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
