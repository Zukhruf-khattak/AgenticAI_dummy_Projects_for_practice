import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.mcp.property_server as mcp_server
from backend.database.connection import Base
from backend.database.seed import seed_properties

# Setup shared in-memory SQLite database for reliable test isolation
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module", autouse=True)
def setup_mcp_test_db():
    """Setup in-memory SQLite database for MCP testing and patch SessionLocal."""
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

    # Point MCP server's SessionLocal to our test sessionmaker
    original_session_local = mcp_server.SessionLocal
    mcp_server.SessionLocal = TestingSessionLocal

    yield TestingSessionLocal

    mcp_server.SessionLocal = original_session_local
    Base.metadata.drop_all(bind=engine)


def test_mcp_search_properties_city():
    """Test 1: search_properties filter by city."""
    results = mcp_server.search_properties(city="Peshawar", limit=10)
    assert isinstance(results, list)
    assert len(results) > 0
    for prop in results:
        assert "peshawar" in prop["city"].lower()


def test_mcp_search_properties_type():
    """Test 2: search_properties filter by property_type."""
    results = mcp_server.search_properties(property_type="House", limit=10)
    assert isinstance(results, list)
    assert len(results) > 0
    for prop in results:
        assert prop["property_type"].lower() == "house"


def test_mcp_search_properties_budget():
    """Test 3: search_properties filter by max_price."""
    max_price = 25000000
    results = mcp_server.search_properties(max_price=max_price, limit=10)
    assert isinstance(results, list)
    assert len(results) > 0
    for prop in results:
        assert prop["price_pkr"] <= max_price


def test_mcp_search_properties_multiple_filters():
    """Test 4: search_properties with multiple filters combined."""
    results = mcp_server.search_properties(
        city="Peshawar",
        property_type="House",
        bedrooms=3,
        limit=10,
    )
    assert isinstance(results, list)
    for prop in results:
        assert "peshawar" in prop["city"].lower()
        assert prop["property_type"].lower() == "house"
        assert prop["bedrooms"] == 3


def test_mcp_get_property_valid_id():
    """Test 5: get_property returns correct property details for valid ID."""
    result = mcp_server.get_property("KPK-PROP-00001")
    assert isinstance(result, dict)
    assert result.get("property_id") == "KPK-PROP-00001"
    assert result.get("city") == "Bannu"
    assert result.get("size_marla") == 10
    assert result.get("property_type") == "House"


def test_mcp_get_property_invalid_id():
    """Test 6: get_property handles non-existent ID gracefully without crashing."""
    result = mcp_server.get_property("NON_EXISTENT_KPK_ID_99999")
    assert isinstance(result, dict)
    assert "error" in result
    assert "not found" in result["error"].lower()


def test_mcp_get_properties_by_city():
    """Test 7: get_properties_by_city returns listings for specified city."""
    results = mcp_server.get_properties_by_city("Peshawar", limit=5)
    assert isinstance(results, list)
    assert len(results) > 0
    for prop in results:
        assert "peshawar" in prop["city"].lower()


def test_mcp_get_properties_by_locality():
    """Test 8: get_properties_by_locality returns listings for specified locality."""
    results = mcp_server.get_properties_by_locality("Hayatabad", limit=5)
    assert isinstance(results, list)
    assert len(results) > 0
    for prop in results:
        assert "hayatabad" in prop["locality"].lower()


def test_mcp_get_properties_by_budget():
    """Test 9: get_properties_by_budget returns listings within budget limit."""
    budget = 25000000
    results = mcp_server.get_properties_by_budget(max_price=budget, limit=5)
    assert isinstance(results, list)
    assert len(results) > 0
    for prop in results:
        assert prop["price_pkr"] <= budget


def test_mcp_result_format():
    """Test 10: Verify all returned records are pure JSON-serializable dictionaries."""
    results = mcp_server.search_properties(limit=3)
    assert isinstance(results, list)
    assert len(results) > 0

    for prop in results:
        assert isinstance(prop, dict)
        # Check that types are JSON-compatible primitives
        assert isinstance(prop["property_id"], str)
        assert isinstance(prop["city"], str)
        assert isinstance(prop["price_pkr"], int)
        assert isinstance(prop["size_marla"], int)
        assert isinstance(prop["parking_available"], bool)
        assert prop["listed_date"] is None or isinstance(prop["listed_date"], str)
