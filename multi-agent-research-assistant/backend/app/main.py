"""
Multi-Agent Research Assistant — FastAPI Backend
=================================================
This is the main application entry point.

Architecture:
    main.py initializes the FastAPI app and mounts routers.
    It does NOT contain business logic — that lives in:
        app/api/routes/     → HTTP route handlers
        app/agents/         → LangGraph agents
        app/services/       → Business logic services
        app/models/         → SQLAlchemy ORM models
        app/schemas/        → Pydantic request/response schemas
        app/core/           → Configuration, security, logging

Why FastAPI?
    - Native async support (critical for I/O-bound agent workflows)
    - Automatic OpenAPI/Swagger docs from type hints
    - Pydantic-first: request validation is automatic
    - First-class support for SSE and WebSockets (real-time progress)
    - High performance: comparable to Node.js and Go for I/O workloads
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, research, documents, health
from app.core.config import settings
from app.core.logging import setup_logging

# Initialize structured logging before anything else.
# This ensures all modules that import logging see the configured handlers.
setup_logging()

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Application Lifespan
# ---------------------------------------------------------------------------
# FastAPI's lifespan context manager replaces the old @app.on_event("startup")
# pattern. Code before `yield` runs on startup; code after runs on shutdown.
# Use this for:
#   - Database connection pool initialization
#   - Loading ML models into memory
#   - Starting background workers
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown lifecycle."""
    logger.info("Starting Multi-Agent Research Assistant API", extra={
        "environment": settings.ENVIRONMENT,
        "version": settings.APP_VERSION,
    })
    
    # --- Startup: Auto-initialize database tables if PostgreSQL/SQLite available ---
    try:
        from app.database.session import engine, Base
        import app.models  # Ensure all models are registered
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.warning(f"Database table auto-init skipped or failed ({e}); using resilient in-memory session store.")
    
    yield  # Application runs here
    
    # --- Shutdown ---
    logger.info("Shutting down Multi-Agent Research Assistant API")


# ---------------------------------------------------------------------------
# FastAPI Application Instance
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Multi-Agent Research Assistant API",
    description=(
        "A production-style multi-agent AI research platform. "
        "Agents collaborate through a LangGraph workflow to plan, research, "
        "fact-check, and synthesize research reports from web sources."
    ),
    version=settings.APP_VERSION,
    # OpenAPI docs available at /docs (Swagger) and /redoc
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan,
)


# ---------------------------------------------------------------------------
# CORS Middleware
# ---------------------------------------------------------------------------
# Cross-Origin Resource Sharing: allows the React frontend (running on a
# different port/domain) to make API requests to this backend.
#
# Security note: In production, BACKEND_CORS_ORIGINS must be set to the
# specific frontend domain(s). Never use ["*"] in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
    allow_credentials=True,  # Required for Authorization headers
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Request-ID"],
)


# ---------------------------------------------------------------------------
# Route Registration
# ---------------------------------------------------------------------------
# All routes are prefixed with /api/v1 for API versioning.
# Versioning allows us to introduce breaking changes in /api/v2 without
# breaking existing clients.
API_PREFIX = "/api/v1"

app.include_router(health.router, prefix=API_PREFIX, tags=["Health"])
app.include_router(auth.router, prefix=f"{API_PREFIX}/auth", tags=["Authentication"])
app.include_router(research.router, prefix=f"{API_PREFIX}/research", tags=["Research"])
app.include_router(documents.router, prefix=f"{API_PREFIX}/documents", tags=["Documents"])


# ---------------------------------------------------------------------------
# Root Redirect
# ---------------------------------------------------------------------------
@app.get("/", include_in_schema=False)
async def root():
    """Redirect root to API documentation."""
    return {
        "message": "Multi-Agent Research Assistant API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": f"{API_PREFIX}/health",
    }
