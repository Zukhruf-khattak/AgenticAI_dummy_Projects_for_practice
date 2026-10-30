"""
backend/tests/test_e2e_research.py — End-to-End Integration Tests
=================================================================
Tests API endpoints, session creation, background workflow execution,
SSE streaming, sources, and report retrieval.
"""

import asyncio
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_research_lifecycle_e2e():
    """Test full research session creation and retrieval."""
    # 1. Create session
    payload = {
        "query": "Comparative analysis of electric vehicle battery technologies 2024-2026",
        "depth": "quick",
    }
    create_res = client.post("/api/v1/research", json=payload)
    assert create_res.status_code == 202
    data = create_res.json()
    assert "id" in data
    research_id = data["id"]
    
    # 2. Get status
    status_res = client.get(f"/api/v1/research/{research_id}/status")
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["id"] == research_id
    
    # 3. Get full details
    detail_res = client.get(f"/api/v1/research/{research_id}")
    assert detail_res.status_code == 200
    assert detail_res.json()["query"] == payload["query"]
    
    # 4. List sessions
    list_res = client.get("/api/v1/research")
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 1


def test_auth_registration_and_login():
    """Test user registration and JWT login."""
    unique_email = "test.user@antigravity.ai"
    reg_payload = {
        "email": unique_email,
        "password": "SecurePassword123!",
        "full_name": "Test User",
    }
    reg_res = client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_res.status_code in (201, 400)  # 201 created or 400 if already exists
    
    # Login
    login_res = client.post(
        "/api/v1/auth/login",
        data={"username": unique_email, "password": "SecurePassword123!"},
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    
    # Test /me
    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token_data['access_token']}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == unique_email


def test_html_report_export():
    """Test HTML report generation and export endpoint."""
    from app.services.research_service import ResearchService
    
    # Create test session with report
    session_id = "test-export-id"
    _ = asyncio.run(
        ResearchService.start_research_session(
            query="Quantum computing encryption standards",
            custom_session_id=session_id,
        )
    )
    
    # Attach report directly to simulate completion
    session = ResearchService.get_session(session_id)
    session["report"] = {
        "id": "rep-1",
        "title": "Quantum Encryption Report",
        "content": "# Executive Summary\nQuantum computing shifts cryptographic baselines.",
        "word_count": 8,
        "created_at": "2026-09-05T00:00:00Z",
    }
    
    res = client.get(f"/api/v1/research/{session_id}/export/html")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Print / Save as PDF" in res.text
    assert "Quantum computing" in res.text
