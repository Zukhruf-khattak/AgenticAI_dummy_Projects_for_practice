import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database.connection import Base, get_db
from backend.database.seed import seed_properties

# Setup shared in-memory SQLite database using StaticPool for reliable test isolation
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module")
def client_with_db():
    """Create test client with in-memory seeded database dependency override."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()

    # Seed the test database using the raw CSV dataset
    seed_properties(session=session)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    session.close()
    Base.metadata.drop_all(bind=engine)


def test_health_check(client_with_db):
    """Test 1: Health check endpoint returns 200 and expected status."""
    response = client_with_db.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["message"] == "AI Property Assistant API is running"


def test_get_all_properties(client_with_db):
    """Test 2: GET /api/properties returns HTTP 200 and a list of properties."""
    response = client_with_db.get("/api/properties")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "property_id" in data[0]
    assert "city" in data[0]
    assert "price_pkr" in data[0]


def test_filter_by_city(client_with_db):
    """Test 3: Filter properties by city."""
    response = client_with_db.get("/api/properties?city=Peshawar")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for prop in data:
        assert "peshawar" in prop["city"].lower()


def test_filter_by_property_type(client_with_db):
    """Test 4: Filter properties by property_type."""
    response = client_with_db.get("/api/properties?property_type=House")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for prop in data:
        assert prop["property_type"].lower() == "house"


def test_filter_by_max_price(client_with_db):
    """Test 5: Filter properties by maximum price."""
    max_price = 25000000
    response = client_with_db.get(f"/api/properties?max_price={max_price}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for prop in data:
        assert prop["price_pkr"] <= max_price


def test_multiple_filters(client_with_db):
    """Test 6: Multiple filters combined together."""
    response = client_with_db.get(
        "/api/properties?city=Peshawar&property_type=House&max_price=50000000"
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    for prop in data:
        assert "peshawar" in prop["city"].lower()
        assert prop["property_type"].lower() == "house"
        assert prop["price_pkr"] <= 50000000


def test_get_property_by_id_success(client_with_db):
    """Test 7: Retrieve a property by valid property_id."""
    response = client_with_db.get("/api/properties/KPK-PROP-00001")
    assert response.status_code == 200
    data = response.json()
    assert data["property_id"] == "KPK-PROP-00001"
    assert data["city"] == "Bannu"
    assert data["size_marla"] == 10


def test_get_property_by_id_not_found(client_with_db):
    """Test 8: Invalid property_id returns HTTP 404."""
    response = client_with_db.get("/api/properties/NON_EXISTENT_ID_99999")
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data


def test_get_properties_by_city_endpoint(client_with_db):
    """Test 9: GET /api/properties/city/{city} endpoint."""
    response = client_with_db.get("/api/properties/city/Peshawar")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for prop in data:
        assert "peshawar" in prop["city"].lower()


def test_get_properties_by_locality_endpoint(client_with_db):
    """Test 10: GET /api/properties/locality/{locality} endpoint."""
    response = client_with_db.get("/api/properties/locality/Hayatabad")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for prop in data:
        assert "hayatabad" in prop["locality"].lower()


def test_property_sorting(client_with_db):
    """Test 11: Sorting by price_asc and price_desc."""
    # Test ascending price sort
    res_asc = client_with_db.get("/api/properties?sort_by=price_asc&limit=10")
    assert res_asc.status_code == 200
    data_asc = res_asc.json()
    prices_asc = [p["price_pkr"] for p in data_asc]
    assert prices_asc == sorted(prices_asc)

    # Test descending price sort
    res_desc = client_with_db.get("/api/properties?sort_by=price_desc&limit=10")
    assert res_desc.status_code == 200
    data_desc = res_desc.json()
    prices_desc = [p["price_pkr"] for p in data_desc]
    assert prices_desc == sorted(prices_desc, reverse=True)


def test_property_limit(client_with_db):
    """Test 12: Limit parameter restricts result count."""
    response = client_with_db.get("/api/properties?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5
