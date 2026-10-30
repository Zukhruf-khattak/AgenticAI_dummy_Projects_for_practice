import os
import pytest
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import sessionmaker
from backend.database.connection import Base
from backend.database.models import Property
from backend.database.seed import seed_properties


# Setup a dedicated test database (in-memory SQLite for reliable test isolation)
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module")
def test_db():
    """Create a fresh test database with seeded properties."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()

    # Seed the test database using the raw CSV dataset
    seed_properties(session=session)

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


def test_database_connection(test_db):
    """Test 1: Database connection works."""
    assert test_db is not None
    # Execute a simple scalar query to verify connection
    result = test_db.execute(select(1)).scalar()
    assert result == 1


def test_properties_table_exists(test_db):
    """Test 2: properties table exists in the database schema."""
    engine = test_db.get_bind()
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert "properties" in tables

    # Verify key columns exist
    columns = [col["name"] for col in inspector.get_columns("properties")]
    assert "property_id" in columns
    assert "city" in columns
    assert "locality" in columns
    assert "property_type" in columns
    assert "price_pkr" in columns
    assert "parking_available" in columns


def test_records_can_be_queried(test_db):
    """Test 3: Records can be queried with various filters."""
    # Query houses in Hayatabad or any valid locality
    hayatabad_props = test_db.query(Property).filter(Property.locality == "Hayatabad").all()
    assert isinstance(hayatabad_props, list)

    # Query houses
    houses = test_db.query(Property).filter(Property.property_type == "House").all()
    assert len(houses) > 0

    # Query budget filter
    budget_props = test_db.query(Property).filter(Property.price_pkr <= 25000000).all()
    assert len(budget_props) > 0

    # Query 10 marla houses with parking
    ten_marla_parking = (
        test_db.query(Property)
        .filter(
            Property.property_type == "House",
            Property.size_marla == 10,
            Property.parking_available.is_(True),
        )
        .all()
    )
    assert isinstance(ten_marla_parking, list)


def test_database_contains_3000_records(test_db):
    """Test 4: The seeded database contains 3000 records."""
    total_count = test_db.query(Property).count()
    assert total_count == 3000


def test_retrieve_property_by_id(test_db):
    """Test 5: A property can be retrieved using property_id."""
    prop = test_db.query(Property).filter(Property.property_id == "KPK-PROP-00001").first()
    assert prop is not None
    assert prop.property_id == "KPK-PROP-00001"
    assert prop.city == "Bannu"
    assert prop.size_marla == 10
    assert prop.price_pkr == 149900000
    assert prop.verification_status == "Unverified"
