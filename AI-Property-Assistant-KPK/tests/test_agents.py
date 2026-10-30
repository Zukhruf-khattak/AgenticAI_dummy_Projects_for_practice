import json
import pytest
from unittest.mock import MagicMock
from langchain_core.messages import AIMessage, ToolCall
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.mcp.property_server as mcp_server
from backend.database.connection import Base
from backend.database.seed import seed_properties
from backend.agents.property_agent import run_property_agent, get_mcp_tools
from backend.main import app

# Shared in-memory SQLite database for reliable test isolation
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module", autouse=True)
def setup_agent_test_db():
    """Setup in-memory SQLite database and seed properties for agent testing."""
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


def test_agent_empty_query_rejected():
    """Test 1: Empty or whitespace query raises ValueError."""
    with pytest.raises(ValueError, match="cannot be empty"):
        run_property_agent("")
    with pytest.raises(ValueError, match="cannot be empty"):
        run_property_agent("   ")


def test_agent_tool_discovery():
    """Test 2: Agent can discover all 5 FastMCP property tools."""
    tools = get_mcp_tools()
    tool_names = [t.name for t in tools]
    assert "search_properties" in tool_names
    assert "get_property" in tool_names
    assert "get_properties_by_city" in tool_names
    assert "get_properties_by_locality" in tool_names
    assert "get_properties_by_budget" in tool_names


def test_agent_search_houses_peshawar():
    """Test 3: Agent executes tool call for 'Find houses in Peshawar'."""
    mock_llm = MagicMock()
    # First call: LLM emits a tool call
    mock_llm.bind_tools.return_value.invoke.return_value = AIMessage(
        content="",
        tool_calls=[
            ToolCall(
                name="search_properties",
                args={"city": "Peshawar", "property_type": "House"},
                id="call_001",
            )
        ],
    )
    # Second call: LLM synthesizes response from tool message
    mock_llm.invoke.return_value = AIMessage(
        content="Here are the available houses in Peshawar from our dataset: KPK-PROP-00100 in Hayatabad."
    )

    response = run_property_agent("Find houses in Peshawar", llm_instance=mock_llm)
    assert "Peshawar" in response
    assert mock_llm.bind_tools.called
    assert mock_llm.invoke.called


def test_agent_budget_constraint():
    """Test 4: Agent executes tool call for budget constraint query."""
    mock_llm = MagicMock()
    mock_llm.bind_tools.return_value.invoke.return_value = AIMessage(
        content="",
        tool_calls=[
            ToolCall(
                name="get_properties_by_budget",
                args={"max_price": 25000000},
                id="call_002",
            )
        ],
    )
    mock_llm.invoke.return_value = AIMessage(
        content="Found 60 properties under PKR 25,000,000."
    )

    response = run_property_agent("Find properties under 25000000", llm_instance=mock_llm)
    assert "25,000,000" in response or "Found" in response


def test_agent_locality_query():
    """Test 5: Agent executes get_properties_by_locality for Hayatabad."""
    mock_llm = MagicMock()
    mock_llm.bind_tools.return_value.invoke.return_value = AIMessage(
        content="",
        tool_calls=[
            ToolCall(
                name="get_properties_by_locality",
                args={"locality": "Hayatabad"},
                id="call_003",
            )
        ],
    )
    mock_llm.invoke.return_value = AIMessage(
        content="Found properties in Hayatabad, Peshawar."
    )

    response = run_property_agent("Find properties in Hayatabad", llm_instance=mock_llm)
    assert "Hayatabad" in response


def test_agent_property_lookup_by_id():
    """Test 6: Agent executes get_property for a specific property ID."""
    mock_llm = MagicMock()
    mock_llm.bind_tools.return_value.invoke.return_value = AIMessage(
        content="",
        tool_calls=[
            ToolCall(
                name="get_property",
                args={"property_id": "KPK-PROP-00001"},
                id="call_004",
            )
        ],
    )
    mock_llm.invoke.return_value = AIMessage(
        content="Property KPK-PROP-00001 is a 10 Marla New House in Bannu City priced at PKR 149,900,000."
    )

    response = run_property_agent("Tell me about KPK-PROP-00001", llm_instance=mock_llm)
    assert "KPK-PROP-00001" in response
    assert "Bannu" in response


def test_agent_non_property_query():
    """Test 7: Non-property query answered directly without calling property tools."""
    mock_llm = MagicMock()
    mock_llm.bind_tools.return_value.invoke.return_value = AIMessage(
        content="I am a specialized KPK Property Assistant and can only assist with property-related inquiries."
    )

    response = run_property_agent("What is the weather in London today?", llm_instance=mock_llm)
    assert "Property Assistant" in response or "property" in response.lower()
    # Verify no second invoke call was made because no tool was called
    assert mock_llm.invoke.call_count == 0


def test_chat_api_endpoint():
    """Test 8: POST /api/chat endpoint with valid and invalid requests."""
    client = TestClient(app)

    # Empty payload rejection
    res_empty = client.post("/api/chat", json={"message": "   "})
    assert res_empty.status_code in (400, 422)

    # Missing field rejection
    res_invalid = client.post("/api/chat", json={})
    assert res_invalid.status_code == 422
