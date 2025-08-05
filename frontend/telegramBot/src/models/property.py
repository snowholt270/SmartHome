"""
Data models for the SmartHome Telegram Bot.

This module defines Pydantic models for property data and API responses,
ensuring type safety and data validation throughout the application.
"""

from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from pydantic import BaseModel, Field, validator
from decimal import Decimal


class Address(BaseModel):
    """Property address information."""
    id: Optional[int] = None
    area: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    district: Optional[str] = None
    major_intersection: Optional[str] = None
    neighborhood: Optional[str] = None
    street_direction: Optional[str] = None
    street_name: Optional[str] = None
    street_number: Optional[str] = None
    street_suffix: Optional[str] = None
    unit_number: Optional[str] = None
    zip_code: Optional[str] = None
    state: Optional[str] = None
    community_code: Optional[str] = None
    street_direction_prefix: Optional[str] = None
    address_key: Optional[str] = None

    def full_address(self) -> str:
        """Get formatted full address."""
        parts = []
        if self.street_number:
            parts.append(self.street_number)
        if self.street_name:
            parts.append(self.street_name)
        if self.street_suffix:
            parts.append(self.street_suffix)
        if self.unit_number:
            parts.append(f"Unit {self.unit_number}")
        if self.city:
            parts.append(self.city)
        if self.state:
            parts.append(self.state)
        if self.zip_code:
            parts.append(self.zip_code)
        
        return ", ".join(filter(None, parts))


class MapData(BaseModel):
    """Property map and location data."""
    id: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    point: Optional[str] = None
    place_id: Optional[str] = None


class Office(BaseModel):
    """Real estate office information."""
    id: Optional[int] = None
    brokerage_name: Optional[str] = None


class Taxes(BaseModel):
    """Property tax information."""
    id: Optional[int] = None
    annual_amount: Optional[str] = None
    assessment_year: Optional[int] = None

    @property
    def annual_amount_decimal(self) -> Optional[Decimal]:
        """Get annual amount as Decimal."""
        if self.annual_amount:
            try:
                return Decimal(self.annual_amount)
            except:
                return None
        return None


class Timestamps(BaseModel):
    """Property listing timestamps."""
    id: Optional[int] = None
    idx_updated: Optional[datetime] = None
    listing_updated: Optional[datetime] = None
    photos_updated: Optional[datetime] = None
    conditional_expiry_date: Optional[datetime] = None
    terminated_date: Optional[datetime] = None
    suspended_date: Optional[datetime] = None
    listing_entry_date: Optional[datetime] = None
    closed_date: Optional[datetime] = None
    unavailable_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None
    extension_entry_date: Optional[datetime] = None
    possession_date: Optional[datetime] = None
    repliers_updated_on: Optional[datetime] = None


class PropertyDetails(BaseModel):
    """Detailed property information."""
    id: Optional[int] = None
    air_conditioning: Optional[str] = None
    basement1: Optional[str] = None
    basement2: Optional[str] = None
    central_vac: Optional[str] = None
    den: Optional[str] = None
    description: Optional[str] = None
    garage: Optional[str] = None
    heating: Optional[str] = None
    num_bathrooms: Optional[int] = None
    num_bedrooms: Optional[int] = None
    sqft: Optional[str] = None
    style: Optional[str] = None
    year_built: Optional[str] = None
    property_type: Optional[str] = None
    swimming_pool: Optional[bool] = None
    family_room: Optional[bool] = None
    furnished: Optional[bool] = None
    zoning: Optional[str] = None
    driveway: Optional[str] = None
    water_source: Optional[str] = None
    water_front: Optional[bool] = None

    @property
    def sqft_int(self) -> Optional[int]:
        """Get square footage as integer."""
        if self.sqft:
            try:
                return int(float(self.sqft))
            except:
                return None
        return None

    @property
    def year_built_int(self) -> Optional[int]:
        """Get year built as integer."""
        if self.year_built:
            try:
                return int(self.year_built)
            except:
                return None
        return None


class PropertyImage(BaseModel):
    """Property image information."""
    id: Optional[int] = None
    image_url: Optional[str] = None
    listing: Optional[int] = None


class Agent(BaseModel):
    """Real estate agent information."""
    id: Optional[int] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

    @property
    def full_name(self) -> str:
        """Get agent's full name."""
        parts = [self.first_name, self.last_name]
        return " ".join(filter(None, parts))


class Lot(BaseModel):
    """Property lot information."""
    id: Optional[int] = None
    acres: Optional[str] = None
    depth: Optional[str] = None
    legal_description: Optional[str] = None
    measurement: Optional[str] = None
    width: Optional[str] = None
    size: Optional[str] = None
    source: Optional[str] = None
    irregular: Optional[bool] = None


class Listing(BaseModel):
    """Complete property listing model."""
    id: int
    mls_number: Optional[str] = None
    resource: Optional[str] = None
    status: Optional[str] = None
    property_class: Optional[str] = None
    type: Optional[str] = None
    list_price: Optional[str] = None
    list_date: Optional[datetime] = None
    last_status: Optional[str] = None
    sold_price: Optional[str] = None
    sold_date: Optional[datetime] = None
    original_price: Optional[str] = None
    assignment: Optional[str] = None
    photo_count: Optional[int] = None
    occupancy: Optional[str] = None
    updated_on: Optional[datetime] = None
    coop_compensation: Optional[str] = None
    board_id: Optional[int] = None
    simple_days_on_market: Optional[int] = None
    standard_status: Optional[str] = None
    nearby_amenities: Optional[str] = None
    
    # Relationships
    address: Optional[Address] = None
    map_data: Optional[MapData] = None
    office: Optional[Office] = None
    taxes: Optional[Taxes] = None
    timestamps: Optional[Timestamps] = None
    details: Optional[PropertyDetails] = None
    lot: Optional[Lot] = None
    agents: Optional[Agent] = None
    images: Optional[List[PropertyImage]] = Field(default_factory=list)

    @property
    def list_price_decimal(self) -> Optional[Decimal]:
        """Get list price as Decimal."""
        if self.list_price:
            try:
                return Decimal(self.list_price)
            except:
                return None
        return None

    @property
    def sold_price_decimal(self) -> Optional[Decimal]:
        """Get sold price as Decimal."""
        if self.sold_price:
            try:
                return Decimal(self.sold_price)
            except:
                return None
        return None

    @property
    def main_image_url(self) -> Optional[str]:
        """Get the main property image URL."""
        if self.images and len(self.images) > 0:
            return self.images[0].image_url
        return None

    @property
    def price_display(self) -> str:
        """Get formatted price for display."""
        if self.list_price_decimal:
            return f"${self.list_price_decimal:,.2f}"
        return "Price not available"

    @property
    def brief_description(self) -> str:
        """Get a brief property description."""
        parts = []
        
        if self.details:
            if self.details.num_bedrooms:
                parts.append(f"{self.details.num_bedrooms} bed")
            if self.details.num_bathrooms:
                parts.append(f"{self.details.num_bathrooms} bath")
            if self.details.sqft_int:
                parts.append(f"{self.details.sqft_int:,} sqft")
        
        if self.address and self.address.city:
            parts.append(self.address.city)
        
        return " • ".join(parts) if parts else "Property details available"


class ListingSimple(BaseModel):
    """Simplified listing model for list views."""
    id: int
    mls_number: Optional[str] = None
    status: Optional[str] = None
    property_class: Optional[str] = None
    type: Optional[str] = None
    list_price: Optional[str] = None
    list_date: Optional[datetime] = None
    sold_price: Optional[str] = None
    sold_date: Optional[datetime] = None
    photo_count: Optional[int] = None
    simple_days_on_market: Optional[int] = None
    standard_status: Optional[str] = None

    @property
    def price_display(self) -> str:
        """Get formatted price for display."""
        if self.list_price:
            try:
                price = Decimal(self.list_price)
                return f"${price:,.2f}"
            except:
                pass
        return "Price not available"


class APIResponse(BaseModel):
    """Standard API response wrapper."""
    count: Optional[int] = None
    next: Optional[str] = None
    previous: Optional[str] = None
    results: List[Union[Listing, ListingSimple, Dict[str, Any]]] = Field(default_factory=list)


class SearchFilters(BaseModel):
    """Search filters for property queries."""
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    min_bedrooms: Optional[int] = None
    max_bedrooms: Optional[int] = None
    min_bathrooms: Optional[int] = None
    max_bathrooms: Optional[int] = None
    city: Optional[str] = None
    state: Optional[str] = None
    property_type: Optional[str] = None
    property_class: Optional[str] = None
    status: Optional[str] = None
    min_sqft: Optional[int] = None
    max_sqft: Optional[int] = None
    page: Optional[int] = 1
    page_size: Optional[int] = 10
    detail: Optional[str] = "simple"

    def to_query_params(self) -> Dict[str, Any]:
        """Convert filters to query parameters dictionary."""
        params = {}
        
        for field_name, field_value in self:
            if field_value is not None:
                if isinstance(field_value, Decimal):
                    params[field_name] = str(field_value)
                else:
                    params[field_name] = field_value
        
        return params


class BotUserState(BaseModel):
    """User session state for the bot."""
    user_id: int
    current_page: int = 1
    current_filters: Optional[SearchFilters] = None
    viewing_property_id: Optional[int] = None
    last_search_results: Optional[APIResponse] = None
    conversation_history: List[str] = Field(default_factory=list)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def update_timestamp(self):
        """Update the last activity timestamp."""
        self.updated_at = datetime.utcnow()
