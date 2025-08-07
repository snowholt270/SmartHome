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
    """Detailed property information matching Django API schema."""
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
    
    # Additional fields from API schema
    bathrooms: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    elevator: Optional[bool] = None
    exterior_construction1: Optional[str] = None
    exterior_construction2: Optional[str] = None
    extras: Optional[List[str]] = Field(default_factory=list)
    numbath_rooms_Plus: Optional[int] = None  # Note: API has typo in field name
    num_bedrooms_plus: Optional[int] = None
    num_fireplaces: Optional[int] = None
    num_arage_spaces: Optional[int] = None  # Note: API has typo "arage" instead of "garage"
    num_parking_spaces: Optional[int] = None
    num_rooms: Optional[int] = None
    num_rooms_plus: Optional[int] = None
    patio: Optional[str] = None
    virtual_tourUrl: Optional[str] = None
    land_access_type: Optional[str] = None
    view_type: Optional[str] = None
    zoning_description: Optional[str] = None
    analytics_clicks: Optional[int] = None
    more_information_link: Optional[str] = None
    alternate_URL_ideo_link: Optional[str] = None
    flooring_type: Optional[List[str]] = Field(default_factory=list)
    foundation_type: Optional[str] = None
    landscape_features: Optional[List[str]] = Field(default_factory=list)
    fire_protection: Optional[List[str]] = Field(default_factory=list)
    roof_materials: Optional[List[str]] = Field(default_factory=list)
    farm_type: Optional[str] = None
    zoning_type: Optional[str] = None
    business_type: Optional[str] = None
    business_sub_type: Optional[str] = None
    land_disposition: Optional[str] = None
    storage_type: Optional[str] = None
    construction_style_splitLevel: Optional[str] = None
    construction_status: Optional[str] = None
    loading_type: Optional[str] = None
    ceiling_type: Optional[str] = None
    live_streamEventURL: Optional[str] = None
    energuide_rating: Optional[str] = None
    amperage: Optional[str] = None
    sewer_type: Optional[str] = None
    lease_terms: Optional[str] = None
    central_airConditioning: Optional[bool] = None
    certification_level: Optional[str] = None
    energy_certification: Optional[str] = None
    park_costMonthly: Optional[str] = None
    common_elements_included: Optional[bool] = None
    green_property_information_statement: Optional[str] = None
    handicapped_equipped: Optional[bool] = None
    laundry_level: Optional[str] = None
    numkitchens: Optional[int] = None
    num_kitchens_plus: Optional[int] = None
    sqft_range: Optional[str] = None
    num_driveway_spaces: Optional[int] = None
    HOAFee: Optional[str] = None
    HOAFee2: Optional[str] = None
    HOAFee3: Optional[str] = None
    num_bathrooms_half: Optional[int] = None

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
    dimensions_source: Optional[str] = None
    dimensions: Optional[str] = None
    square_feet: Optional[str] = None
    features: Optional[List[str]] = Field(default_factory=list)
    taxLot: Optional[str] = None


class Commercial(BaseModel):
    """Commercial property details."""
    id: Optional[int] = None
    amps: Optional[str] = None
    area_influences: Optional[Dict[str, Any]] = Field(default_factory=dict)
    bay_size: Optional[Dict[str, Any]] = Field(default_factory=dict)
    expenses: Optional[Dict[str, Any]] = Field(default_factory=dict)
    business_type: Optional[str] = None
    ceiling_height_inches: Optional[str] = None
    ceiling_height_feet: Optional[str] = None
    freestanding: Optional[str] = None
    industrial_area_code: Optional[str] = None
    lot_code: Optional[str] = None
    list_price_code: Optional[str] = None
    min_lease_term_months: Optional[str] = None
    retail_area: Optional[str] = None
    retail_area_code: Optional[str] = None
    shipping_doors: Optional[Dict[str, Any]] = Field(default_factory=dict)
    max_lease_term_months: Optional[str] = None
    total_area_code: Optional[str] = None
    tax_type: Optional[str] = None
    utilities: Optional[str] = None
    seller_property_info_statement: Optional[str] = None
    water: Optional[str] = None
    zoning: Optional[str] = None


class Rooms(BaseModel):
    """Property rooms information."""
    id: Optional[int] = None
    rooms: Optional[List[Dict[str, Any]]] = Field(default_factory=list)


class OpenHouse(BaseModel):
    """Open house information."""
    id: Optional[int] = None
    date: Optional[str] = None  # Can be null
    start_time: Optional[str] = None  # Can be null
    end_time: Optional[str] = None  # Can be null
    type: Optional[str] = None  # Can be null
    status: Optional[str] = None  # Can be null
    timezone: Optional[str] = None


class Listing(BaseModel):
    """Complete property listing model matching Django API schema."""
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
    permissions: Optional[int] = None
    
    # Relationships - all API nested objects
    address: Optional[Address] = None
    map_data: Optional[MapData] = None
    office: Optional[Office] = None
    taxes: Optional[Taxes] = None
    timestamps: Optional[Timestamps] = None
    commercial: Optional[Commercial] = None
    details: Optional[PropertyDetails] = None
    lot: Optional[Lot] = None
    open_house: Optional[OpenHouse] = None
    rooms: Optional[Rooms] = None
    agents: Optional[List[Agent]] = Field(default_factory=list)  # Can be null, should be list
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
    """Search filters for property queries matching Django API parameters."""
    # Price filters (use list_price in API)
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    
    # Property details filters (use details__ prefix in API)
    min_bedrooms: Optional[int] = None
    max_bedrooms: Optional[int] = None
    min_bathrooms: Optional[int] = None
    max_bathrooms: Optional[int] = None
    min_sqft: Optional[int] = None
    max_sqft: Optional[int] = None
    
    # Location filters (use address__ prefix in API)
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    
    # Property classification
    property_type: Optional[str] = None
    property_class: Optional[str] = None
    status: Optional[str] = None
    standard_status: Optional[str] = None
    occupancy: Optional[str] = None
    
    # Additional filters from API
    year_built_min: Optional[int] = None
    year_built_max: Optional[int] = None
    min_days_on_market: Optional[int] = None
    max_days_on_market: Optional[int] = None
    min_photo_count: Optional[int] = None
    board_id: Optional[int] = None
    
    # Boolean filters
    has_swimming_pool: Optional[bool] = None
    has_fireplace: Optional[bool] = None
    exclude_no_air_conditioning: Optional[bool] = None
    exclude_no_garage: Optional[bool] = None
    
    # Search parameters
    search_query: Optional[str] = None  # General search term
    
    # Pagination and response format
    page: Optional[int] = 1
    page_size: Optional[int] = 10
    detail: Optional[str] = "simple"  # "simple" or "full"
    ordering: Optional[str] = None  # API ordering parameter

    def to_query_params(self) -> Dict[str, Any]:
        """Convert filters to Django API query parameters."""
        params = {}
        
        # Price filters
        if self.min_price is not None:
            params["list_price__gte"] = str(self.min_price)
        if self.max_price is not None:
            params["list_price__lte"] = str(self.max_price)
        
        # Property details filters
        if self.min_bedrooms is not None:
            params["details__num_bedrooms__gte"] = self.min_bedrooms
        if self.max_bedrooms is not None:
            params["details__num_bedrooms__lte"] = self.max_bedrooms
        if self.min_bathrooms is not None:
            params["details__num_bathrooms__gte"] = self.min_bathrooms
        if self.max_bathrooms is not None:
            params["details__num_bathrooms__lte"] = self.max_bathrooms
        if self.min_sqft is not None:
            params["details__sqft__gte"] = self.min_sqft
        if self.max_sqft is not None:
            params["details__sqft__lte"] = self.max_sqft
        
        # Year built filters
        if self.year_built_min is not None:
            params["details__year_built__gte"] = self.year_built_min
        if self.year_built_max is not None:
            params["details__year_built__lte"] = self.year_built_max
        
        # Location filters
        if self.city:
            params["address__city__contains"] = self.city
        if self.state:
            params["address__state__contains"] = self.state
        if self.zip_code:
            params["address__zip_code__contains"] = self.zip_code
        
        # Property type and status
        if self.property_type:
            params["details__property_type__contains"] = self.property_type
        if self.property_class:
            params["property_class"] = self.property_class
        if self.status:
            params["status__contains"] = self.status
        if self.standard_status:
            params["standard_status"] = self.standard_status
        if self.occupancy:
            params["occupancy"] = self.occupancy
        
        # Days on market
        if self.min_days_on_market is not None:
            params["simple_days_on_market__gte"] = self.min_days_on_market
        if self.max_days_on_market is not None:
            params["simple_days_on_market__lte"] = self.max_days_on_market
        
        # Photo count
        if self.min_photo_count is not None:
            params["photo_count__gte"] = self.min_photo_count
        
        # Board ID
        if self.board_id is not None:
            params["board_id"] = self.board_id
        
        # Boolean filters
        if self.has_swimming_pool is not None:
            params["details__swimming_pool"] = self.has_swimming_pool
        if self.has_fireplace is not None:
            params["details__num_fireplaces__gte"] = 1 if self.has_fireplace else 0
        if self.exclude_no_air_conditioning:
            params["exclude_details_air_conditioning_is_null"] = True
        if self.exclude_no_garage:
            params["exclude_details_garage_is_null"] = True
        
        # General search
        if self.search_query:
            params["search"] = self.search_query
        
        # Pagination
        if self.page is not None:
            params["page"] = self.page
        if self.page_size is not None:
            params["page_size"] = self.page_size
        if self.detail:
            params["detail"] = self.detail
        if self.ordering:
            params["ordering"] = self.ordering
        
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
