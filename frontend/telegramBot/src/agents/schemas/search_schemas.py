"""
Search-specific data models and schemas for PropertySearchAgent
Provides data validation and state management for property search workflows
"""

from typing import Dict, Any, Optional, List, Union
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator, ConfigDict
from enum import Enum

from src.agents.base_agent import BaseAgentState
from src.models.property import SearchFilters, Listing, ListingSimple, APIResponse


class SearchType(str, Enum):
    """Types of property searches supported"""
    GENERAL = "general"
    PRICE_RANGE = "price_range"
    LOCATION_BASED = "location_based"
    BEDROOMS = "bedrooms"
    PROPERTY_TYPE = "property_type"
    COMBINED = "combined"


class SearchIntent(BaseModel):
    """Extracted search intent from user message"""
    search_type: SearchType = Field(..., description="Type of search requested")
    confidence: float = Field(..., description="Confidence score (0.0-1.0)")
    extracted_filters: Dict[str, Any] = Field(default_factory=dict, description="Extracted search parameters")
    original_message: str = Field(..., description="Original user message")
    
    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        return v


class SearchRequest(BaseModel):
    """Request model for property search operations"""
    query: str = Field(..., description="Natural language search query")
    filters: Optional[SearchFilters] = Field(default=None, description="Structured search filters")
    search_type: Optional[SearchType] = Field(default=None, description="Override search type")
    page: int = Field(default=1, description="Page number for pagination")
    page_size: int = Field(default=10, description="Results per page")
    detail_level: str = Field(default="simple", description="Level of detail (simple/full)")
    
    @field_validator("page")
    @classmethod
    def validate_page(cls, v):
        if v < 1:
            raise ValueError("Page must be >= 1")
        return v
    
    @field_validator("page_size")
    @classmethod
    def validate_page_size(cls, v):
        if not 1 <= v <= 50:
            raise ValueError("Page size must be between 1 and 50")
        return v


class SearchResponse(BaseModel):
    """Response model for property search operations"""
    success: bool = Field(..., description="Whether search was successful")
    results: Optional[APIResponse] = Field(default=None, description="Search results from API")
    formatted_message: str = Field(..., description="Formatted response message")
    search_summary: str = Field(..., description="Summary of search criteria")
    total_found: int = Field(default=0, description="Total properties found")
    page_info: Optional[Dict[str, Any]] = Field(default=None, description="Pagination information")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    suggestions: List[str] = Field(default_factory=list, description="Search suggestions")
    workflow_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Workflow execution metadata")


class ParsedSearchCriteria(BaseModel):
    """Parsed search criteria from natural language"""
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    min_bedrooms: Optional[int] = None
    max_bedrooms: Optional[int] = None
    min_bathrooms: Optional[int] = None
    max_bathrooms: Optional[int] = None
    city: Optional[str] = None
    state: Optional[str] = None
    property_type: Optional[str] = None
    min_sqft: Optional[int] = None
    max_sqft: Optional[int] = None
    keywords: List[str] = Field(default_factory=list)
    
    def to_search_filters(self, page: int = 1, page_size: int = 10, detail: str = "simple") -> SearchFilters:
        """Convert to SearchFilters model"""
        return SearchFilters(
            min_price=self.min_price,
            max_price=self.max_price,
            min_bedrooms=self.min_bedrooms,
            max_bedrooms=self.max_bedrooms,
            min_bathrooms=self.min_bathrooms,
            max_bathrooms=self.max_bathrooms,
            city=self.city,
            state=self.state,
            property_type=self.property_type,
            min_sqft=self.min_sqft,
            max_sqft=self.max_sqft,
            page=page,
            page_size=page_size,
            detail=detail
        )


class SearchValidationResult(BaseModel):
    """Result of search parameter validation"""
    is_valid: bool = Field(..., description="Whether parameters are valid")
    validated_filters: Optional[SearchFilters] = Field(default=None, description="Validated filters")
    errors: List[str] = Field(default_factory=list, description="Validation errors")
    warnings: List[str] = Field(default_factory=list, description="Validation warnings")
    suggestions: List[str] = Field(default_factory=list, description="Improvement suggestions")


class SearchAgentState(BaseAgentState):
    """
    Extended state model for PropertySearchAgent workflow
    Includes search-specific state information
    """
    # Search workflow state
    search_intent: Optional[SearchIntent] = Field(default=None, description="Extracted search intent")
    parsed_criteria: Optional[ParsedSearchCriteria] = Field(default=None, description="Parsed search criteria")
    current_search: Optional[SearchRequest] = Field(default=None, description="Current search request")
    search_results: Optional[SearchResponse] = Field(default=None, description="Latest search results")
    validation_result: Optional[SearchValidationResult] = Field(default=None, description="Search validation result")
    
    # Search history and context
    search_history: List[SearchRequest] = Field(default_factory=list, description="Previous searches")
    result_history: List[SearchResponse] = Field(default_factory=list, description="Previous results")
    
    # Workflow control
    needs_clarification: bool = Field(default=False, description="Whether clarification is needed")
    clarification_message: str = Field(default="", description="Clarification request message")
    retry_count: int = Field(default=0, description="Number of retry attempts")
    enable_suggestions: bool = Field(default=True, description="Whether to generate smart suggestions")
    
    # User preferences (learned from interactions)
    preferred_price_range: Optional[Dict[str, Decimal]] = Field(default=None, description="Learned price preferences")
    preferred_locations: List[str] = Field(default_factory=list, description="Preferred locations")
    preferred_property_types: List[str] = Field(default_factory=list, description="Preferred property types")
    
    @property
    def user_query(self) -> str:
        """Backward compatibility alias for user_message"""
        return self.user_message
    
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    def add_search_to_history(self, search_request: SearchRequest, search_response: SearchResponse):
        """Add a search to the history"""
        self.search_history.append(search_request)
        self.result_history.append(search_response)
        
        # Keep only last 10 searches to prevent memory bloat
        if len(self.search_history) > 10:
            self.search_history = self.search_history[-10:]
            self.result_history = self.result_history[-10:]
    
    def get_last_successful_search(self) -> Optional[SearchRequest]:
        """Get the last successful search request"""
        for i, result in enumerate(reversed(self.result_history)):
            if result.success and result.total_found > 0:
                return self.search_history[-(i+1)]
        return None
    
    def update_preferences_from_search(self, search_request: SearchRequest):
        """Update user preferences based on search patterns"""
        if not search_request.filters:
            return
        
        filters = search_request.filters
        
        # Update price range preferences
        if filters.min_price or filters.max_price:
            if not self.preferred_price_range:
                self.preferred_price_range = {}
            if filters.min_price:
                self.preferred_price_range["min"] = filters.min_price
            if filters.max_price:
                self.preferred_price_range["max"] = filters.max_price
        
        # Update location preferences
        if filters.city and filters.city not in self.preferred_locations:
            self.preferred_locations.append(filters.city)
            # Keep only last 5 locations
            if len(self.preferred_locations) > 5:
                self.preferred_locations = self.preferred_locations[-5:]
        
        # Update property type preferences
        if filters.property_type and filters.property_type not in self.preferred_property_types:
            self.preferred_property_types.append(filters.property_type)
            # Keep only last 3 types
            if len(self.preferred_property_types) > 3:
                self.preferred_property_types = self.preferred_property_types[-3:]


class FormattedSearchResult(BaseModel):
    """Formatted search result for display"""
    property_id: int = Field(..., description="Property ID")
    title: str = Field(..., description="Property title")
    price: str = Field(..., description="Formatted price")
    location: str = Field(..., description="Property location")
    details: str = Field(..., description="Property details summary")
    image_url: Optional[str] = Field(default=None, description="Main property image")
    
    @classmethod
    def from_listing(cls, listing: Union[Listing, ListingSimple]) -> "FormattedSearchResult":
        """Create formatted result from listing"""
        if isinstance(listing, Listing):
            return cls(
                property_id=listing.id,
                title=f"{listing.mls_number or 'Property'} - {listing.type or 'Residential'}",
                price=listing.price_display,
                location=listing.address.full_address() if listing.address else "Location not available",
                details=listing.brief_description,
                image_url=listing.main_image_url
            )
        else:  # ListingSimple
            return cls(
                property_id=listing.id,
                title=f"{listing.mls_number or 'Property'} - {listing.type or 'Residential'}",
                price=listing.price_display,
                location="Location available in details",
                details=f"Status: {listing.standard_status or 'Available'}",
                image_url=None
            )
