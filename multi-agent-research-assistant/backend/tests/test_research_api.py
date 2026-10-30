"""
tests/test_research_api.py — Research Endpoint Tests
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_create_research_session_valid(client: TestClient):
    """Valid query should create a research session and return 202."""
    response = client.post("/api/v1/research", json={
        "query": "Compare AI adoption in software engineering in Pakistan and India"
    })
    assert response.status_code == 202
    data = response.json()
    assert "id" in data
    assert data["status"] == "queued"
    assert "query" in data


def test_create_research_session_empty_query(client: TestClient):
    """Empty query should return 422 (validation error)."""
    response = client.post("/api/v1/research", json={"query": ""})
    assert response.status_code == 422


def test_create_research_session_too_short(client: TestClient):
    """Query under 10 chars should return 422."""
    response = client.post("/api/v1/research", json={"query": "short"})
    assert response.status_code == 422


def test_create_research_session_too_long(client: TestClient):
    """Query over 2000 chars should return 422."""
    response = client.post("/api/v1/research", json={"query": "a" * 2001})
    assert response.status_code == 422


def test_get_research_session(client: TestClient):
    """Should return the session after creating it."""
    # Create a session first
    create_response = client.post("/api/v1/research", json={
        "query": "Research the impact of remote work on software companies"
    })
    session_id = create_response.json()["id"]

    # Retrieve it
    response = client.get(f"/api/v1/research/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == session_id


def test_get_nonexistent_research_session(client: TestClient):
    """Requesting a non-existent session should return 404."""
    response = client.get("/api/v1/research/nonexistent-id-12345")
    assert response.status_code == 404


def test_list_research_sessions(client: TestClient):
    """List endpoint should return sessions list with total."""
    response = client.get("/api/v1/research")
    assert response.status_code == 200
    data = response.json()
    assert "sessions" in data
    assert "total" in data
    assert isinstance(data["sessions"], list)


def test_delete_research_session(client: TestClient):
    """Deleting a session should return 204 and remove it."""
    create_response = client.post("/api/v1/research", json={
        "query": "Test deletion of research session"
    })
    session_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/v1/research/{session_id}")
    assert delete_response.status_code == 204

    # Should 404 after deletion
    get_response = client.get(f"/api/v1/research/{session_id}")
    assert get_response.status_code == 404
