import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
from mcp.server.fastmcp import FastMCP

# Ensure project root is in sys.path when executed directly
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.database.connection import SessionLocal, get_engine
from backend.database.models import Property

# Initialize FastMCP Server
mcp = FastMCP("Property MCP Server")


def property_to_dict(prop: Property) -> Dict[str, Any]:
    """Convert a SQLAlchemy Property model instance into a clean JSON-serializable dictionary."""
    if not prop:
        return {}
    return {
        "property_id": prop.property_id,
        "listing_id": prop.listing_id,
        "data_source": prop.data_source,
        "city": prop.city,
        "district": prop.district,
        "locality": prop.locality,
        "address": prop.address,
        "latitude_approx": prop.latitude_approx,
        "longitude_approx": prop.longitude_approx,
        "property_type": prop.property_type,
        "purpose": prop.purpose,
        "title": prop.title,
        "size_marla": prop.size_marla,
        "area_sqft": prop.area_sqft,
        "bedrooms": prop.bedrooms,
        "bathrooms": prop.bathrooms,
        "floors": prop.floors,
        "furnishing": prop.furnishing,
        "road_width_ft": prop.road_width_ft,
        "age_years": prop.age_years,
        "condition": prop.condition,
        "facing": prop.facing,
        "parking_available": prop.parking_available,
        "parking_spaces": prop.parking_spaces,
        "garage": prop.garage,
        "basement": prop.basement,
        "garden": prop.garden,
        "servant_quarter": prop.servant_quarter,
        "security": prop.security,
        "cctv": prop.cctv,
        "boundary_wall": prop.boundary_wall,
        "electricity": prop.electricity,
        "gas": prop.gas,
        "water_supply": prop.water_supply,
        "sewerage": prop.sewerage,
        "internet": prop.internet,
        "solar": prop.solar,
        "amenities": prop.amenities,
        "price_pkr": prop.price_pkr,
        "rent_monthly_pkr": prop.rent_monthly_pkr,
        "price_per_marla_pkr": prop.price_per_marla_pkr,
        "nearby_school_km": prop.nearby_school_km,
        "nearby_hospital_km": prop.nearby_hospital_km,
        "nearby_market_km": prop.nearby_market_km,
        "nearby_mosque_km": prop.nearby_mosque_km,
        "status": prop.status,
        "owner_type": prop.owner_type,
        "description": prop.description,
        "listed_date": prop.listed_date.isoformat() if prop.listed_date else None,
        "updated_date": prop.updated_date.isoformat() if prop.updated_date else None,
        "verification_status": prop.verification_status,
    }


def _get_session():
    """Helper to safely obtain a database session."""
    if SessionLocal is not None:
        return SessionLocal()
    engine = get_engine()
    from sqlalchemy.orm import Session
    return Session(bind=engine)


@mcp.tool()
def search_properties(
    city: Optional[str] = None,
    locality: Optional[str] = None,
    property_type: Optional[str] = None,
    purpose: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    min_size: Optional[int] = None,
    max_size: Optional[int] = None,
    bedrooms: Optional[int] = None,
    bathrooms: Optional[int] = None,
    parking_available: Optional[bool] = None,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """Search KPK properties using multiple optional filters such as city, locality, property type, purpose, price budget, size in marla, bedrooms, bathrooms, and parking availability. Returns a list of matching property dictionaries."""
    clamped_limit = max(1, min(limit, 100))
    session = _get_session()
    try:
        query = session.query(Property)

        if city:
            query = query.filter(Property.city.ilike(f"%{city.strip()}%"))
        if locality:
            query = query.filter(Property.locality.ilike(f"%{locality.strip()}%"))
        if property_type:
            query = query.filter(Property.property_type.ilike(property_type.strip()))
        if purpose:
            query = query.filter(Property.purpose.ilike(purpose.strip()))
        if min_price is not None and min_price >= 0:
            query = query.filter(Property.price_pkr >= min_price)
        if max_price is not None and max_price >= 0:
            query = query.filter(Property.price_pkr <= max_price)
        if min_size is not None and min_size >= 0:
            query = query.filter(Property.size_marla >= min_size)
        if max_size is not None and max_size >= 0:
            query = query.filter(Property.size_marla <= max_size)
        if bedrooms is not None and bedrooms >= 0:
            query = query.filter(Property.bedrooms == bedrooms)
        if bathrooms is not None and bathrooms >= 0:
            query = query.filter(Property.bathrooms == bathrooms)
        if parking_available is not None:
            query = query.filter(Property.parking_available == parking_available)

        results = query.order_by(Property.id.asc()).limit(clamped_limit).all()
        return [property_to_dict(p) for p in results]
    finally:
        session.close()


@mcp.tool()
def get_property(property_id: str) -> Dict[str, Any]:
    """Retrieve full details for a single KPK property by its unique property ID (e.g. KPK-PROP-00001). Returns the property details dictionary or an error message if not found."""
    if not property_id:
        return {"error": "property_id must not be empty"}

    session = _get_session()
    try:
        prop = (
            session.query(Property)
            .filter(Property.property_id.ilike(property_id.strip()))
            .first()
        )
        if not prop:
            return {"error": f"Property with ID '{property_id}' not found"}
        return property_to_dict(prop)
    finally:
        session.close()


@mcp.tool()
def get_properties_by_city(city: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Retrieve property listings belonging to a specific city in Khyber Pakhtunkhwa (e.g., Peshawar, Abbottabad, Mardan, Swat)."""
    if not city:
        return []

    clamped_limit = max(1, min(limit, 100))
    session = _get_session()
    try:
        results = (
            session.query(Property)
            .filter(Property.city.ilike(f"%{city.strip()}%"))
            .order_by(Property.id.asc())
            .limit(clamped_limit)
            .all()
        )
        return [property_to_dict(p) for p in results]
    finally:
        session.close()


@mcp.tool()
def get_properties_by_locality(locality: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Retrieve property listings belonging to a specific locality, area, or sector in KPK (e.g., Hayatabad, University Town, Regi Model Town)."""
    if not locality:
        return []

    clamped_limit = max(1, min(limit, 100))
    session = _get_session()
    try:
        results = (
            session.query(Property)
            .filter(Property.locality.ilike(f"%{locality.strip()}%"))
            .order_by(Property.id.asc())
            .limit(clamped_limit)
            .all()
        )
        return [property_to_dict(p) for p in results]
    finally:
        session.close()


@mcp.tool()
def get_properties_by_budget(max_price: int, limit: int = 20) -> List[Dict[str, Any]]:
    """Find property listings in KPK within a maximum budget in PKR (where price_pkr <= max_price)."""
    if max_price is None or max_price < 0:
        return []

    clamped_limit = max(1, min(limit, 100))
    session = _get_session()
    try:
        results = (
            session.query(Property)
            .filter(Property.price_pkr <= max_price)
            .order_by(Property.price_pkr.asc())
            .limit(clamped_limit)
            .all()
        )
        return [property_to_dict(p) for p in results]
    finally:
        session.close()


if __name__ == "__main__":
    # Start the FastMCP server over standard I/O (stdio)
    mcp.run()
