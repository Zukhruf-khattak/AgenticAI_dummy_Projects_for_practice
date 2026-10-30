from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    String,
    Text,
    Boolean,
    Float,
    Date,
)
from .connection import Base


class Property(Base):
    """SQLAlchemy model representing a KPK property listing."""

    __tablename__ = "properties"

    # Primary Key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Identifiers & Metadata
    property_id = Column(String(50), unique=True, nullable=False, index=True)
    listing_id = Column(String(50), nullable=False, index=True)
    data_source = Column(String(50), nullable=True)

    # Location Information
    city = Column(String(100), nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    locality = Column(String(150), nullable=False, index=True)
    address = Column(Text, nullable=True)
    latitude_approx = Column(Float, nullable=True)
    longitude_approx = Column(Float, nullable=True)

    # Core Property Attributes
    property_type = Column(String(50), nullable=False, index=True)
    purpose = Column(String(50), nullable=False, index=True)
    title = Column(Text, nullable=True)
    size_marla = Column(Integer, nullable=False, index=True)
    area_sqft = Column(Integer, nullable=False)
    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Integer, nullable=True)
    floors = Column(Integer, nullable=True)
    furnishing = Column(String(50), nullable=True)
    road_width_ft = Column(Integer, nullable=True)
    age_years = Column(Integer, nullable=True)
    condition = Column(String(50), nullable=True)
    facing = Column(String(50), nullable=True)

    # Amenities & Utilities
    parking_available = Column(Boolean, default=False, index=True)
    parking_spaces = Column(Integer, default=0)
    garage = Column(Boolean, default=False)
    basement = Column(Boolean, default=False)
    garden = Column(Boolean, default=False)
    servant_quarter = Column(Boolean, default=False)
    security = Column(Boolean, default=False)
    cctv = Column(Boolean, default=False)
    boundary_wall = Column(Boolean, default=False)
    electricity = Column(Boolean, default=True)
    gas = Column(Boolean, default=False)
    water_supply = Column(Boolean, default=True)
    sewerage = Column(Boolean, default=True)
    internet = Column(Boolean, default=False)
    solar = Column(Boolean, default=False)
    amenities = Column(Text, nullable=True)

    # Financial Attributes
    price_pkr = Column(BigInteger, nullable=False, index=True)
    rent_monthly_pkr = Column(BigInteger, nullable=True)
    price_per_marla_pkr = Column(BigInteger, nullable=True)

    # Nearby Landmarks / Distances (in km)
    nearby_school_km = Column(Float, nullable=True)
    nearby_hospital_km = Column(Float, nullable=True)
    nearby_market_km = Column(Float, nullable=True)
    nearby_mosque_km = Column(Float, nullable=True)

    # Listing Status & Dates
    status = Column(String(50), default="Available", index=True)
    owner_type = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    listed_date = Column(Date, nullable=True)
    updated_date = Column(Date, nullable=True)
    verification_status = Column(String(50), nullable=True)

    def __repr__(self):
        return f"<Property(id={self.id}, property_id='{self.property_id}', city='{self.city}', locality='{self.locality}', type='{self.property_type}', price={self.price_pkr})>"
