"""
tests/test_health.py — Health Endpoint Tests
=============================================
Tests for the /api/v1/health and /api/v1/health/ready endpoints.

Why test health endpoints?
- Health endpoints are critical for deployment (load balancers rely on them)
- They validate that the application initializes correctly
- They provide a baseline that "the server can start and respond"

FastAPI's TestClient uses httpx under the hood to make synchronous HTTP
requests to the FastAPI application without needing a running server.
"""

import pytest
from fastapi.testclient import TestClient

# Import the main FastAPI application
from app.main import app

# ---------------------------------------------------------------------------
# Test Client Setup
# ---------------------------------------------------------------------------
# TestClient creates a test HTTP client that talks to the app directly.
# No real network connection is made — requests are handled in-process.
@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# Health Tests
# ---------------------------------------------------------------------------

def test_health_check_returns_200(client: TestClient):
    """
    Liveness check must return HTTP 200.
    If this fails, the app can't start.
    """
    response = client.get("/api/v1/health")
    assert response.status_code == 200


def test_health_check_response_schema(client: TestClient):
    """
    Health response must include expected fields.
    This validates our Pydantic schema is working.
    """
    response = client.get("/api/v1/health")
    data = response.json()

    assert "status" in data
    assert "version" in data
    assert "environment" in data
    assert "timestamp" in data
    assert "uptime_seconds" in data
    assert data["status"] == "healthy"


def test_readiness_check_returns_200(client: TestClient):
    """Readiness check must return 200 in Phase 1 (database not yet checked)."""
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200


def test_readiness_check_schema(client: TestClient):
    """Readiness response must include status and checks."""
    response = client.get("/api/v1/health/ready")
    data = response.json()
    assert "status" in data
    assert "checks" in data
    assert "timestamp" in data
    assert data["checks"]["api"] is True


def test_root_returns_info(client: TestClient):
    """Root endpoint returns API info (not 404)."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "version" in data
    assert "docs" in data
