"""
tests/conftest.py — Shared pytest fixtures
==========================================
Fixtures defined here are automatically available to all tests.
"""

import sys
from pathlib import Path

# Ensure backend root is always in sys.path regardless of execution directory
BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session")
def client():
    """
    Session-scoped test client.
    Created once per test session for efficiency.
    """
    with TestClient(app) as test_client:
        yield test_client
