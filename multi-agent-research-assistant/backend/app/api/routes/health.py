"""
app/api/routes/health.py — Health Check Endpoints
==================================================
Health checks are critical in production deployments.
Load balancers, container orchestrators (Kubernetes), and monitoring tools
all rely on health endpoints to know if a service is healthy.

Types of health checks:
    /health         → "Liveness" — is the process running?
    /health/ready   → "Readiness" — is the service ready to accept traffic?
                       (database connected, external deps reachable)

In Phase 6, the readiness check will also verify PostgreSQL connectivity.
In Phase 7, it will also verify vector store availability.
"""

import logging
import time
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse, ReadinessResponse

logger = logging.getLogger(__name__)

router = APIRouter()

# Track when the application started (for uptime reporting)
_START_TIME = time.time()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness check",
    description="Returns 200 if the API process is running.",
)
async def health_check() -> HealthResponse:
    """
    Liveness health check.
    
    Used by:
    - Docker health checks
    - Kubernetes liveness probes
    - Load balancers
    - Monitoring dashboards
    
    Returns basic process health — not database or external service health.
    """
    uptime_seconds = int(time.time() - _START_TIME)
    
    logger.debug("Health check requested", extra={"uptime_seconds": uptime_seconds})
    
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc).isoformat(),
        uptime_seconds=uptime_seconds,
    )


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    summary="Readiness check",
    description="Returns 200 if all dependencies are reachable.",
)
async def readiness_check() -> ReadinessResponse:
    """
    Readiness health check.
    
    Checks whether all required dependencies are available.
    Returns 503 if any critical dependency is unavailable.
    
    Phase 1: Returns basic info (database not yet configured)
    Phase 6+: Will actually test database connectivity
    """
    checks = {
        "api": True,
        # "database": await check_database(),   # Added in Phase 6
        # "vector_store": await check_vector_store(),  # Added in Phase 7
    }
    
    all_healthy = all(checks.values())
    
    return ReadinessResponse(
        status="ready" if all_healthy else "not_ready",
        checks=checks,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
