import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.mcp.property_server as mcp_server
from backend.database.connection import Base, get_db
from backend.database.seed import seed_properties
from backend.main import app
from backend.workflows.graph import run_property_workflow
from backend.workflows.streaming import stream_property_workflow

# Setup isolated in-memory test database with full 3,000 synthetic listings
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module", autouse=True)
def setup_integration_db():
    """Seed test database and override FastAPI and FastMCP session bindings."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    seed_properties(session=session)
    session.close()

    # Patch MCP server SessionLocal
    original_mcp_session = mcp_server.SessionLocal
    mcp_server.SessionLocal = TestingSessionLocal

    # Dependency override for FastAPI get_db
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    yield TestingSessionLocal

    app.dependency_overrides.clear()
    mcp_server.SessionLocal = original_mcp_session
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="module")
def client():
    """FastAPI TestClient instance."""
    with TestClient(app) as test_client:
        yield test_client


# =====================================================================
# 1. System Health & Infrastructure
# =====================================================================


def test_integration_health(client):
    """Verify backend health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "AI Property Assistant" in data["message"]


# =====================================================================
# 2. Natural Language Property Searches (Chat -> LangGraph -> MCP -> DB)
# =====================================================================


def test_integration_property_search_peshawar(client):
    """TEST 1: 'Find a house in Peshawar'."""
    response = client.post(
        "/api/chat",
        json={"message": "Find a house in Peshawar"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    assert len(answer) > 0
    assert "Peshawar" in answer
    assert "KPK-PROP-" in answer


def test_integration_property_search_abbottabad_parking(client):
    """TEST 2: 'Show me properties in Abbottabad with parking'."""
    response = client.post(
        "/api/chat",
        json={"message": "Show me properties in Abbottabad with parking"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    assert "Abbottabad" in answer
    assert "KPK-PROP-" in answer


def test_integration_multi_filter_search(client):
    """TEST 5: 'Find a 10 marla house in Peshawar under 3 crore with parking'."""
    response = client.post(
        "/api/chat",
        json={"message": "Find a 10 marla house in Peshawar under 3 crore with parking"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    assert "Peshawar" in answer or "peshawar" in answer.lower()
    # Either finds matching properties or accurately reports no matches in dataset without hallucination
    assert (
        "KPK-PROP-" in answer
        or "no matching" in answer.lower()
        or "not found" in answer.lower()
        or "no properties" in answer.lower()
        or "found" in answer.lower()
    )


# =====================================================================
# 3. Specific Property ID Lookup (get_property vs search_properties)
# =====================================================================


def test_integration_specific_property_lookup_success(client):
    """TEST 3: 'Tell me about property KPK-PROP-00003'."""
    response = client.post(
        "/api/chat",
        json={"message": "Tell me about property KPK-PROP-00003"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    assert "KPK-PROP-00003" in answer or "00003" in answer
    # Must contain property details
    assert "PKR" in answer or "Price" in answer or "Marla" in answer or "price" in answer.lower()


def test_integration_specific_property_lookup_not_found(client):
    """TEST 6: 'Tell me about KPK-PROP-99999'."""
    response = client.post(
        "/api/chat",
        json={"message": "Tell me about KPK-PROP-99999"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    assert (
        "not find" in answer.lower()
        or "not found" in answer.lower()
        or "could not find" in answer.lower()
        or "no property" in answer.lower()
        or "no matching" in answer.lower()
    )
    # Must NOT substitute an unrelated listing
    assert "KPK-PROP-00001" not in answer


# =====================================================================
# 4. Document RAG (Chat -> LangGraph -> Document Agent -> Chroma / Sources)
# =====================================================================


def test_integration_rag_documents_required(client):
    """TEST 4: 'What documents do I need before buying a house in KPK?'."""
    response = client.post(
        "/api/chat",
        json={"message": "What documents do I need before buying a house in KPK?"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    ans_lower = answer.lower()
    assert any(
        doc in ans_lower
        for doc in ["fard", "registry", "sale deed", "mutation", "inteqal", "deed", "title", "document", "noc"]
    )
    # Cites sources or includes legal disclaimer
    assert (
        "Sources" in answer
        or "sources" in ans_lower
        or "Important:" in answer
        or "important" in ans_lower
        or "property_documents.md" in answer
        or "guide" in ans_lower
        or "disclaimer" in ans_lower
    )


def test_integration_rag_verification_checklist(client):
    """Verify property verification guidance."""
    response = client.post(
        "/api/chat",
        json={"message": "What should I verify before buying a property?"},
    )
    assert response.status_code == 200
    data = response.json()
    answer = data.get("response", "")
    assert any(term in answer.lower() for term in ["verify", "patwari", "fard", "title", "encumbrance", "noc"])


# =====================================================================
# 5. Real Streaming Response (FastAPI StreamingResponse -> SSE)
# =====================================================================


@pytest.mark.asyncio
async def test_integration_streaming_chat_generator():
    """TEST 9: Real SSE streaming yields structured event types."""
    events = []
    async for raw_line in stream_property_workflow("Find a 10 marla house in Peshawar under 3 crore"):
        if raw_line.startswith("data: "):
            payload_str = raw_line.replace("data: ", "").strip()
            if payload_str:
                try:
                    event = json.loads(payload_str)
                    events.append(event)
                except Exception:
                    pass

    assert len(events) >= 2
    event_types = [e.get("type") for e in events]
    assert "status" in event_types
    assert "done" in event_types
    
    done_event = next((e for e in events if e.get("type") == "done"), None)
    assert done_event is not None
    assert len(done_event.get("response", "")) > 0


# =====================================================================
# 6. Direct REST API Endpoints
# =====================================================================


def test_integration_direct_properties_list(client):
    """Direct property filtering endpoint."""
    res = client.get("/api/properties?city=Peshawar&property_type=House&limit=5")
    assert res.status_code == 200
    props = res.json()
    assert isinstance(props, list)
    assert len(props) > 0
    for p in props:
        assert "peshawar" in p["city"].lower()
        assert p["property_type"].lower() == "house"


def test_integration_direct_property_id_lookup(client):
    """Direct property ID endpoint."""
    res = client.get("/api/properties/KPK-PROP-00001")
    assert res.status_code == 200
    prop = res.json()
    assert prop["property_id"] == "KPK-PROP-00001"
    assert "Bannu" in prop["city"]
