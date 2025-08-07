"""
Recommendation-specific data models and schemas for RecommendationAgent
Provides data validation and state management for personalized property recommendations
"""

from typing import Dict, Any, Optional, List, Union, Tuple
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator, ConfigDict
from enum import Enum

from src.agents.base_agent import BaseAgentState
from src.models.property import SearchFilters, Listing, ListingSimple, APIResponse
from src.utils.session_manager import UserSession


class RecommendationType(str, Enum):
    """Types of recommendations supported"""
    SIMILAR_TO_VIEWED = "similar_to_viewed"
    BASED_ON_SEARCHES = "based_on_searches"
    PREFERENCE_BASED = "preference_based"
    BUDGET_OPTIMIZED = "budget_optimized"
    LOCATION_BASED = "location_based"
    LIFESTYLE_MATCH = "lifestyle_match"
    INVESTMENT_POTENTIAL = "investment_potential"


class UserLifestyle(str, Enum):
    """User lifestyle preferences"""
    FAMILY_ORIENTED = "family_oriented"
    PROFESSIONAL = "professional"
    RETIREE = "retiree"
    STUDENT = "student"
    YOUNG_PROFESSIONAL = "young_professional"
    INVESTOR = "investor"
    FIRST_TIME_BUYER = "first_time_buyer"
    DOWNSIZING = "downsizing"
    LUXURY_SEEKER = "luxury_seeker"


class PropertyFeaturePreference(BaseModel):
    """User preference for specific property features"""
    feature_name: str = Field(..., description="Name of the feature")
    importance: float = Field(..., description="Importance score (0.0-1.0)")
    required: bool = Field(default=False, description="Whether this feature is required")
    
    @field_validator("importance")
    @classmethod
    def validate_importance(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Importance must be between 0.0 and 1.0")
        return v


class LocationPreference(BaseModel):
    """User location preferences"""
    preferred_cities: List[str] = Field(default_factory=list, description="Preferred cities")
    preferred_neighborhoods: List[str] = Field(default_factory=list, description="Preferred neighborhoods")
    max_commute_distance: Optional[int] = Field(default=None, description="Maximum commute distance in km")
    proximity_to_amenities: List[str] = Field(default_factory=list, description="Required nearby amenities")
    avoid_areas: List[str] = Field(default_factory=list, description="Areas to avoid")


class BudgetPreference(BaseModel):
    """User budget preferences"""
    min_price: Optional[Decimal] = Field(default=None, description="Minimum price")
    max_price: Optional[Decimal] = Field(default=None, description="Maximum price")
    preferred_price_range: Optional[Tuple[Decimal, Decimal]] = Field(default=None, description="Preferred price range")
    financing_type: Optional[str] = Field(default=None, description="Financing preferences (cash, mortgage, etc.)")
    monthly_payment_limit: Optional[Decimal] = Field(default=None, description="Maximum monthly payment")


class UserPreferences(BaseModel):
    """Comprehensive user preferences model"""
    # Basic preferences
    property_types: List[str] = Field(default_factory=list, description="Preferred property types")
    property_type: Optional[str] = Field(default=None, description="Primary property type preference")
    min_bedrooms: Optional[int] = Field(default=None, description="Minimum bedrooms")
    max_bedrooms: Optional[int] = Field(default=None, description="Maximum bedrooms")
    min_bathrooms: Optional[float] = Field(default=None, description="Minimum bathrooms")
    min_square_feet: Optional[int] = Field(default=None, description="Minimum square footage")
    max_square_feet: Optional[int] = Field(default=None, description="Maximum square footage")
    
    # Price preferences (for backward compatibility)
    min_price: Optional[Decimal] = Field(default=None, description="Minimum price")
    max_price: Optional[Decimal] = Field(default=None, description="Maximum price")
    
    # Budget preferences
    budget: BudgetPreference = Field(default_factory=BudgetPreference, description="Budget preferences")
    
    # Location preferences
    location: LocationPreference = Field(default_factory=LocationPreference, description="Location preferences")
    
    # Lifestyle and features
    lifestyle: Optional[UserLifestyle] = Field(default=None, description="User lifestyle type")
    feature_preferences: List[PropertyFeaturePreference] = Field(default_factory=list, description="Feature preferences")
    
    # Specific requirements
    parking_required: Optional[bool] = Field(default=None, description="Parking requirement")
    pets_allowed: Optional[bool] = Field(default=None, description="Pet-friendly requirement")
    furnished: Optional[bool] = Field(default=None, description="Furnished preference")
    
    # Investment criteria (if applicable)
    investment_focused: bool = Field(default=False, description="Whether user is investment-focused")
    expected_roi: Optional[float] = Field(default=None, description="Expected return on investment")
    
    # Metadata
    last_updated: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    confidence_score: float = Field(default=0.0, description="Confidence in preference accuracy")
    
    @field_validator("confidence_score")
    @classmethod
    def validate_confidence_score(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Confidence score must be between 0.0 and 1.0")
        return v


class PropertyRecommendation(BaseModel):
    """Individual property recommendation with scoring and reasoning"""
    property: Union[Listing, ListingSimple] = Field(..., description="Property data")
    score: float = Field(..., description="Recommendation score (0.0-1.0)")
    confidence: float = Field(..., description="Confidence in recommendation (0.0-1.0)")
    reasoning: str = Field(..., description="Explanation for recommendation")
    recommendation_type: RecommendationType = Field(..., description="Type of recommendation")
    
    # Detailed scoring breakdown
    location_score: float = Field(default=0.0, description="Location match score")
    price_score: float = Field(default=0.0, description="Price match score")
    features_score: float = Field(default=0.0, description="Features match score")
    lifestyle_score: float = Field(default=0.0, description="Lifestyle match score")
    
    # Matching criteria
    matching_criteria: List[str] = Field(default_factory=list, description="Criteria that matched")
    potential_concerns: List[str] = Field(default_factory=list, description="Potential concerns or mismatches")
    
    @field_validator("score", "confidence", "location_score", "price_score", "features_score", "lifestyle_score")
    @classmethod
    def validate_scores(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("All scores must be between 0.0 and 1.0")
        return v


class RecommendationCriteria(BaseModel):
    """Criteria for filtering and ranking recommendations"""
    recommendation_types: List[RecommendationType] = Field(
        default_factory=lambda: [RecommendationType.PREFERENCE_BASED],
        description="Types of recommendations to generate"
    )
    max_recommendations: int = Field(default=5, description="Maximum recommendations to return")
    min_score_threshold: float = Field(default=0.3, description="Minimum score threshold")
    include_reasoning: bool = Field(default=True, description="Include recommendation reasoning")
    diversify_results: bool = Field(default=True, description="Diversify recommendation types")
    exclude_viewed: bool = Field(default=True, description="Exclude already viewed properties")
    
    @field_validator("min_score_threshold")
    @classmethod
    def validate_threshold(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Score threshold must be between 0.0 and 1.0")
        return v
    
    @field_validator("max_recommendations")
    @classmethod
    def validate_max_recommendations(cls, v):
        if not 1 <= v <= 20:
            raise ValueError("Max recommendations must be between 1 and 20")
        return v


class UserBehaviorAnalysis(BaseModel):
    """Analysis of user behavior patterns"""
    most_viewed_property_types: List[str] = Field(default_factory=list, description="Most viewed property types")
    preferred_property_types: List[str] = Field(default_factory=list, description="Preferred property types from behavior")
    average_price_range: Optional[Tuple[Decimal, Decimal]] = Field(default=None, description="Average price range viewed")
    average_budget_max: Optional[Decimal] = Field(default=None, description="Average maximum budget")
    preferred_locations: List[str] = Field(default_factory=list, description="Most searched locations")
    common_search_criteria: Dict[str, Any] = Field(default_factory=dict, description="Common search filters")
    viewing_patterns: Dict[str, int] = Field(default_factory=dict, description="Property viewing patterns")
    time_spent_per_property: float = Field(default=0.0, description="Average time spent viewing properties")
    search_frequency: int = Field(default=0, description="Number of searches performed")
    last_activity: Optional[datetime] = Field(default=None, description="Last activity timestamp")


class RecommendationRequest(BaseModel):
    """Request model for recommendation operations"""
    user_id: int = Field(..., description="User ID requesting recommendations")
    recommendation_types: List[RecommendationType] = Field(
        default_factory=lambda: [RecommendationType.PREFERENCE_BASED],
        description="Types of recommendations requested"
    )
    max_results: int = Field(default=5, description="Maximum recommendations to return")
    include_explanation: bool = Field(default=True, description="Include explanation for recommendations")
    reference_property_id: Optional[int] = Field(default=None, description="Reference property for similarity-based recommendations")
    custom_criteria: Optional[Dict[str, Any]] = Field(default=None, description="Custom recommendation criteria")
    
    @field_validator("max_results")
    @classmethod
    def validate_max_results(cls, v):
        if not 1 <= v <= 20:
            raise ValueError("Max results must be between 1 and 20")
        return v


class RecommendationResponse(BaseModel):
    """Response model for recommendation operations"""
    success: bool = Field(..., description="Whether recommendation generation was successful")
    recommendations: List[PropertyRecommendation] = Field(default_factory=list, description="Generated recommendations")
    formatted_message: str = Field(..., description="Formatted response message")
    total_found: int = Field(default=0, description="Total recommendations generated")
    user_preferences: Optional[UserPreferences] = Field(default=None, description="User preferences used")
    behavior_analysis: Optional[UserBehaviorAnalysis] = Field(default=None, description="User behavior analysis")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    suggestions: List[str] = Field(default_factory=list, description="Suggestions for improving recommendations")
    workflow_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Workflow execution metadata")


class RecommendationAgentState(BaseAgentState):
    """
    State model for RecommendationAgent workflow
    Extends BaseAgentState with recommendation-specific data
    """
    # Request and response
    request: Optional[RecommendationRequest] = Field(default=None, description="Current recommendation request")
    response: Optional[RecommendationResponse] = Field(default=None, description="Current recommendation response")
    
    # User data and session
    user_session: Optional[Any] = Field(default=None, description="Current user session")
    user_preferences: Optional[UserPreferences] = Field(default=None, description="User preferences")
    behavior_analysis: Optional[UserBehaviorAnalysis] = Field(default=None, description="User behavior analysis")
    search_history: List[Dict[str, Any]] = Field(default_factory=list, description="User search history")
    viewed_properties: List[int] = Field(default_factory=list, description="Recently viewed property IDs")
    
    # Workflow state
    properties: List[Union[Listing, ListingSimple]] = Field(default_factory=list, description="Properties fetched from API")
    available_properties: List[Union[Listing, ListingSimple]] = Field(default_factory=list, description="Available properties for recommendation")
    scored_properties: List[PropertyRecommendation] = Field(default_factory=list, description="Properties with scores")
    final_recommendations: List[PropertyRecommendation] = Field(default_factory=list, description="Final recommendations")
    
    # Processing metadata
    analysis_complete: bool = Field(default=False, description="Whether user analysis is complete")
    scoring_complete: bool = Field(default=False, description="Whether property scoring is complete")
    recommendations_generated: bool = Field(default=False, description="Whether recommendations are generated")
    
    # Error handling
    error_message: Optional[str] = Field(default=None, description="Error message if workflow step fails")
    
    class Config:
        """Pydantic configuration"""
        arbitrary_types_allowed = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: str(v)
        }


# Template responses for different recommendation scenarios
RECOMMENDATION_TEMPLATES = {
    "no_preferences": (
        "I notice you haven't set up your preferences yet. "
        "Let me help you find properties by asking a few questions about what you're looking for!"
    ),
    "no_results": (
        "I couldn't find properties that match your exact preferences right now. "
        "Here are some suggestions to expand your search:\n{suggestions}"
    ),
    "success": (
        "Based on your preferences and search history, here are my top recommendations:\n\n{recommendations}"
    ),
    "similar_to_viewed": (
        "Since you were interested in that property, here are similar options you might like:\n\n{recommendations}"
    ),
    "preference_update": (
        "I've updated your preferences based on your recent activity. "
        "Here are new recommendations that better match what you're looking for:\n\n{recommendations}"
    ),
    "error": (
        "I'm having trouble generating recommendations right now. "
        "Please try again in a moment, or let me know if you'd like to search for specific properties instead."
    )
}
