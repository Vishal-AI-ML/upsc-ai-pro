"""
FastAPI Main Application
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.api.routes import mentor, planner, ncert, lecture, current_affairs, upload, pyq, evaluator

# ─────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────
# LIFESPAN
# ─────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"📍 API Prefix: {settings.api_prefix}")
    logger.info(f"🔧 Debug Mode: {settings.debug}")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down...")


# ─────────────────────────────────────────
# APP
# ─────────────────────────────────────────

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Powered UPSC Preparation System",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ─────────────────────────────────────────
# CORS
# ─────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.app_version,
        "app": settings.app_name,
    }


# API Routes
app.include_router(mentor.router, prefix=settings.api_prefix, tags=["Mentor"])
app.include_router(planner.router, prefix=settings.api_prefix, tags=["Planner"])
app.include_router(ncert.router, prefix=settings.api_prefix, tags=["NCERT"])
app.include_router(lecture.router, prefix=settings.api_prefix, tags=["Lecture"])
app.include_router(current_affairs.router, prefix=settings.api_prefix, tags=["Current Affairs"])
app.include_router(upload.router, prefix=settings.api_prefix, tags=["Upload"])
app.include_router(pyq.router, prefix=settings.api_prefix, tags=["PYQ"])
app.include_router(evaluator.router, prefix=settings.api_prefix, tags=["Evaluator"])


# Root
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }
