from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class PropertyResponse(BaseModel):
    """Pydantic schema representing a property listing response."""

    model_config = ConfigDict(from_attributes=True)

    # Identifiers & Metadata
    id: int
    property_id: str
    listing_id: str
    data_source: Optional[str] = None

    # Location Information
    city: str
    district: str
    locality: str
    address: Optional[str] = None
    latitude_approx: Optional[float] = None
    longitude_approx: Optional[float] = None

    # Core Property Attributes
    property_type: str
    purpose: str
    title: Optional[str] = None
    size_marla: int
    area_sqft: int
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    floors: Optional[int] = None
    furnishing: Optional[str] = None
    road_width_ft: Optional[int] = None
    age_years: Optional[int] = None
    condition: Optional[str] = None
    facing: Optional[str] = None

    # Amenities & Utilities
    parking_available: bool = False
    parking_spaces: int = 0
    garage: bool = False
    basement: bool = False
    garden: bool = False
    servant_quarter: bool = False
    security: bool = False
    cctv: bool = False
    boundary_wall: bool = False
    electricity: bool = True
    gas: bool = False
    water_supply: bool = True
    sewerage: bool = True
    internet: bool = False
    solar: bool = False
    amenities: Optional[str] = None

    # Financial Attributes
    price_pkr: int
    rent_monthly_pkr: Optional[int] = None
    price_per_marla_pkr: Optional[int] = None

    # Distances (in km)
    nearby_school_km: Optional[float] = None
    nearby_hospital_km: Optional[float] = None
    nearby_market_km: Optional[float] = None
    nearby_mosque_km: Optional[float] = None

    # Listing Status & Dates
    status: Optional[str] = "Available"
    owner_type: Optional[str] = None
    description: Optional[str] = None
    listed_date: Optional[date] = None
    updated_date: Optional[date] = None
    verification_status: Optional[str] = None


class ChatRequest(BaseModel):
    """Request payload for the natural-language property assistant."""

    message: str = Field(..., min_length=1, description="User's property query or question")
    stream: Optional[bool] = Field(default=False, description="Whether to stream response in real-time")


class ChatResponse(BaseModel):
    """Response payload from the property assistant agent."""

    response: str = Field(..., description="Agent's synthesized answer")
