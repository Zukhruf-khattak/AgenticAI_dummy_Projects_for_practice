import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine

from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from langgraph.graph.state import CompiledStateGraph

import backend.mcp.property_server as mcp_server
from backend.database.connection import Base
from backend.database.seed import seed_properties
from backend.workflows.state import PropertyWorkflowState
from backend.workflows.nodes import (
    parse_request,
    coordinator,
    property_search,
    unsupported_request,
    validate_results,
    generate_response,
)
from backend.workflows.graph import (
    create_property_workflow_graph,
    compiled_workflow,
    run_property_workflow,
    route_intent,
)
from backend.main import app

# Shared in-memory SQLite database for reliable test isolation
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module", autouse=True)
def setup_workflow_test_db():
    """Setup in-memory SQLite database and seed properties for workflow testing."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    seed_session = TestingSessionLocal()
    seed_properties(session=seed_session)
    seed_session.close()

    original_session_local = mcp_server.SessionLocal
    mcp_server.SessionLocal = TestingSessionLocal

    yield TestingSessionLocal

    mcp_server.SessionLocal = original_session_local
    Base.metadata.drop_all(bind=engine)



# =====================================================================
# Graph Structure & Compilation Tests
# =====================================================================


def test_workflow_graph_compilation():
    """Test 1: LangGraph StateGraph builds and compiles without errors."""
    graph = create_property_workflow_graph()
    assert graph is not None
    compiled = graph.compile()
    assert isinstance(compiled, CompiledStateGraph)
    assert isinstance(compiled_workflow, CompiledStateGraph)


# =====================================================================
# Node Unit Tests
# =====================================================================


def test_node_parse_request_comprehensive():
    """Test 2: parse_request correctly extracts entities and constraints."""
    state: PropertyWorkflowState = {
        "user_query": "I need a 10 marla house in Hayatabad Peshawar under 3 crore with 3 bedrooms and parking and gas"
    }
    extracted = parse_request(state)

    assert extracted["location"] in ("Hayatabad", "Peshawar")
    assert extracted["property_type"] == "House"
    assert extracted["budget"] == 30_000_000.0
    assert extracted["size_marla"] == 10.0
    assert "3 bedrooms" in extracted["requirements"]
    assert "parking" in extracted["requirements"]
    assert "gas" in extracted["requirements"]


def test_node_parse_request_kanal_and_lakh():
    """Test 3: parse_request handles Kanal conversion and Lakh budget."""
    state: PropertyWorkflowState = {
        "user_query": "Looking for 1 kanal plot for sale in Abbottabad under 80 lakh"
    }
    extracted = parse_request(state)

    assert extracted["location"] == "Abbottabad"
    assert extracted["property_type"] == "Plot"
    assert extracted["purpose"] == "For Sale"
    assert extracted["budget"] == 8_000_000.0
    assert extracted["size_marla"] == 20.0  # 1 Kanal = 20 Marla


def test_node_coordinator_routing_decision():
    """Test 4: coordinator classifies property vs unsupported queries."""
    # Case A: Property query with extracted data
    state_prop: PropertyWorkflowState = {
        "user_query": "Find houses in Peshawar",
        "location": "Peshawar",
        "property_type": "House",
    }
    coord_prop = coordinator(state_prop)
    assert coord_prop["intent"] == "property_search"
    assert coord_prop["selected_agent"] == "property_search"
    assert route_intent(coord_prop) == "property_search"

    # Case B: Unsupported general knowledge query
    state_unsupp: PropertyWorkflowState = {
        "user_query": "What is the capital of Australia?",
        "location": None,
        "property_type": None,
    }
    coord_unsupp = coordinator(state_unsupp)
    assert coord_unsupp["intent"] == "unsupported"
    assert coord_unsupp["selected_agent"] == "none"
    assert route_intent(coord_unsupp) == "unsupported_request"


def test_node_unsupported_request():
    """Test 5: unsupported_request sets polite out-of-scope response."""
    state: PropertyWorkflowState = {
        "user_query": "Can you explain quantum computing?",
        "intent": "unsupported",
    }
    res = unsupported_request(state)
    assert "outside the current property-search" in res["final_response"]
    assert "KPK" in res["final_response"] or "Khyber Pakhtunkhwa" in res["final_response"]
    assert res["error"] is None


def test_node_property_search_success():
    """Test 6: property_search calls run_property_agent and stores tool_results."""
    with patch("backend.workflows.nodes.run_property_agent") as mock_agent:
        mock_agent.return_value = "Found 2 houses in Peshawar: KPK-PROP-00010, KPK-PROP-00020."
        state: PropertyWorkflowState = {"user_query": "Find houses in Peshawar"}
        res = property_search(state)

        assert mock_agent.called
        assert res["tool_results"] == "Found 2 houses in Peshawar: KPK-PROP-00010, KPK-PROP-00020."
        assert res["error"] is None


def test_node_property_search_error_handling():
    """Test 7: property_search captures agent exceptions gracefully."""
    with patch("backend.workflows.nodes.run_property_agent") as mock_agent:
        mock_agent.side_effect = RuntimeError("Gemini service unavailable")
        state: PropertyWorkflowState = {"user_query": "Find houses in Peshawar"}
        res = property_search(state)

        assert res["tool_results"] is None
        assert "Gemini service unavailable" in res["error"]


def test_node_validate_results():
    """Test 8: validate_results catches empty output or passes valid results."""
    # Valid output
    assert validate_results({"tool_results": "Listing 123", "error": None})["error"] is None

    # Empty output
    assert validate_results({"tool_results": "", "error": None})["error"] is not None

    # Error already present
    assert validate_results({"tool_results": None, "error": "DB Failed"})["error"] == "DB Failed"


def test_node_generate_response():
    """Test 9: generate_response formats output properly for success and error cases."""
    # Success case
    state_ok: PropertyWorkflowState = {
        "tool_results": "Here is KPK-PROP-00001 in Hayatabad.",
        "error": None,
    }
    assert "KPK-PROP-00001" in generate_response(state_ok)["final_response"]

    # Pre-existing final_response (e.g. from unsupported_request)
    state_preset: PropertyWorkflowState = {
        "final_response": "Already computed response.",
        "tool_results": None,
    }
    assert generate_response(state_preset)["final_response"] == "Already computed response."

    # Error case
    state_err: PropertyWorkflowState = {
        "tool_results": None,
        "error": "Connection timed out",
    }
    assert "Connection timed out" in generate_response(state_err)["final_response"]


# =====================================================================
# End-to-End Workflow Execution Tests
# =====================================================================


def test_workflow_empty_query_rejected():
    """Test 10: run_property_workflow rejects empty query with ValueError."""
    with pytest.raises(ValueError, match="cannot be empty"):
        run_property_workflow("")
    with pytest.raises(ValueError, match="cannot be empty"):
        run_property_workflow("    ")


def test_workflow_e2e_property_query():
    """Test 11: End-to-end execution of a valid property query through LangGraph."""
    with patch("backend.workflows.nodes.run_property_agent") as mock_agent:
        mock_agent.return_value = "Found 5 Marla House in Hayatabad, Peshawar priced at PKR 18,000,000."
        
        response = run_property_workflow("Find a 5 marla house in Hayatabad under 2 crore")
        
        assert mock_agent.called
        assert "Hayatabad" in response
        assert "18,000,000" in response


def test_workflow_e2e_unsupported_query():
    """Test 12: End-to-end execution of an unsupported query routes to unsupported_request."""
    with patch("backend.workflows.nodes.run_property_agent") as mock_agent:
        response = run_property_workflow("Tell me the recipe for Biryani")
        
        # Property agent must NOT be called for unsupported request
        assert not mock_agent.called
        assert "outside the current property-search" in response


# =====================================================================
# FastAPI Route Integration Tests
# =====================================================================


def test_chat_api_with_langgraph():
    """Test 13: POST /api/chat correctly triggers LangGraph workflow."""
    client = TestClient(app)

    # Valid property request via LangGraph
    with patch("backend.workflows.nodes.run_property_agent") as mock_agent:
        mock_agent.return_value = "Found 10 Marla House in Peshawar: KPK-PROP-00005."
        res = client.post(
            "/api/chat",
            json={"message": "10 marla house in Peshawar"},
        )
        assert res.status_code == 200
        data = res.json()
        assert "KPK-PROP-00005" in data["response"]

    # Unsupported query via LangGraph
    res_unsupp = client.post(
        "/api/chat",
        json={"message": "What is the capital of France?"},
    )
    assert res_unsupp.status_code == 200
    assert "outside the current property-search" in res_unsupp.json()["response"]

    # Empty query validation error
    res_empty = client.post(
        "/api/chat",
        json={"message": "   "},
    )
    assert res_empty.status_code in (400, 422)
