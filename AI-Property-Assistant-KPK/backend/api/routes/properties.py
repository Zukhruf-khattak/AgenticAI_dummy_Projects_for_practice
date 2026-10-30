from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Property
from backend.api.schemas import PropertyResponse

router = APIRouter(
    prefix="/api/properties",
    tags=["Properties"],
)


@router.get("", response_model=List[PropertyResponse])
def get_properties(
    city: Optional[str] = Query(None, description="Filter by city name"),
    locality: Optional[str] = Query(None, description="Filter by locality/area"),
    property_type: Optional[str] = Query(None, description="Filter by property type (e.g. House, Flat, Plot)"),
    purpose: Optional[str] = Query(None, description="Filter by purpose (Rent or Sale)"),
    min_price: Optional[int] = Query(None, ge=0, description="Minimum price in PKR"),
    max_price: Optional[int] = Query(None, ge=0, description="Maximum price in PKR"),
    min_size: Optional[int] = Query(None, ge=0, description="Minimum size in Marla"),
    max_size: Optional[int] = Query(None, ge=0, description="Maximum size in Marla"),
    bedrooms: Optional[int] = Query(None, ge=0, description="Exact number of bedrooms"),
    bathrooms: Optional[int] = Query(None, ge=0, description="Exact number of bathrooms"),
    parking_available: Optional[bool] = Query(None, description="Whether parking is available"),
    sort_by: Optional[str] = Query(None, description="Sorting options: 'price_asc' or 'price_desc'"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of properties to return"),
    db: Session = Depends(get_db),
):
    """Retrieve a list of properties with optional database-level filtering and sorting."""
    query = db.query(Property)

    # Apply database-level filters
    if city:
        query = query.filter(Property.city.ilike(f"%{city.strip()}%"))
    if locality:
        query = query.filter(Property.locality.ilike(f"%{locality.strip()}%"))
    if property_type:
        query = query.filter(Property.property_type.ilike(property_type.strip()))
    if purpose:
        query = query.filter(Property.purpose.ilike(purpose.strip()))
    if min_price is not None:
        query = query.filter(Property.price_pkr >= min_price)
    if max_price is not None:
        query = query.filter(Property.price_pkr <= max_price)
    if min_size is not None:
        query = query.filter(Property.size_marla >= min_size)
    if max_size is not None:
        query = query.filter(Property.size_marla <= max_size)
    if bedrooms is not None:
        query = query.filter(Property.bedrooms == bedrooms)
    if bathrooms is not None:
        query = query.filter(Property.bathrooms == bathrooms)
    if parking_available is not None:
        query = query.filter(Property.parking_available == parking_available)

    # Apply sorting
    if sort_by == "price_asc":
        query = query.order_by(Property.price_pkr.asc())
    elif sort_by == "price_desc":
        query = query.order_by(Property.price_pkr.desc())
    else:
        query = query.order_by(Property.id.asc())

    properties = query.limit(limit).all()
    return properties


@router.get("/city/{city}", response_model=List[PropertyResponse])
def get_properties_by_city(
    city: str,
    limit: int = Query(20, ge=1, le=100, description="Maximum number of properties to return"),
    db: Session = Depends(get_db),
):
    """Retrieve properties belonging to a specific city."""
    properties = (
        db.query(Property)
        .filter(Property.city.ilike(f"%{city.strip()}%"))
        .order_by(Property.id.asc())
        .limit(limit)
        .all()
    )
    return properties


@router.get("/locality/{locality}", response_model=List[PropertyResponse])
def get_properties_by_locality(
    locality: str,
    limit: int = Query(20, ge=1, le=100, description="Maximum number of properties to return"),
    db: Session = Depends(get_db),
):
    """Retrieve properties belonging to a specific locality/area."""
    properties = (
        db.query(Property)
        .filter(Property.locality.ilike(f"%{locality.strip()}%"))
        .order_by(Property.id.asc())
        .limit(limit)
        .all()
    )
    return properties


@router.get("/{property_id}", response_model=PropertyResponse)
def get_property_by_id(
    property_id: str,
    db: Session = Depends(get_db),
):
    """Retrieve single property details by unique property_id."""
    prop = (
        db.query(Property)
        .filter(Property.property_id.ilike(property_id.strip()))
        .first()
    )
    if not prop:
        raise HTTPException(
            status_code=404,
            detail=f"Property with ID '{property_id}' not found",
        )
    return prop
