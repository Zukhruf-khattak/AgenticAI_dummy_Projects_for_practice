"""
app/schemas/health.py — Health Check Response Schemas
======================================================
Pydantic models for health endpoint responses.

These schemas define the exact JSON structure returned by /health endpoints.
FastAPI automatically validates responses against these schemas.
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response schema for the liveness health check."""
    status: str                # "healthy" | "unhealthy"
    version: str               # Application version string
    environment: str           # "development" | "staging" | "production"
    timestamp: str             # ISO 8601 UTC timestamp
    uptime_seconds: int        # Seconds since process started


class ReadinessResponse(BaseModel):
    """
    Response schema for the readiness health check.
    
    The `checks` dict contains one key per dependency:
        {"database": True, "vector_store": True, "api": True}
    All values must be True for status to be "ready".
    """
    status: str                # "ready" | "not_ready"
    checks: dict[str, bool]    # Per-dependency health status
    timestamp: str             # ISO 8601 UTC timestamp
