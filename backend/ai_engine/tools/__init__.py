"""
Tools package for the SmartHome AI Engine.

This package contains LangChain tools for property search, database operations,
and recommendation generation following Kaggle best practices.

Author: Nariman Jafari
Date: September 14, 2025
"""

from .property_tools import (
    search_properties,
    get_property_details,
    search_properties_by_location,
    calculate_affordability,
    get_property_market_summary,
    PropertySearchParams,
    AffordabilityParams,
    PropertyLocationParams,
)

from .database_tools import (
    fetch_user_preferences,
    save_search_history,
    get_user_profile,
    update_user_preferences,
    get_search_history,
)

from .recommendation_tools import (
    generate_recommendations,
    analyze_user_behavior,
    calculate_property_score,
    PropertyScore,
    RecommendationParams,
)

from .services_tools import (
    search_services,
    ServiceSearchParams,
)

__all__ = [
    # Property tools
    "search_properties",
    "get_property_details",
    "search_properties_by_location",
    "calculate_affordability",
    "get_property_market_summary",
    "PropertySearchParams",
    "AffordabilityParams",
    "PropertyLocationParams",
    # Database tools
    "fetch_user_preferences",
    "save_search_history",
    "get_user_profile",
    "update_user_preferences",
    "get_search_history",
    # Recommendation tools
    "generate_recommendations",
    "analyze_user_behavior",
    "calculate_property_score",
    "PropertyScore",
    "RecommendationParams",
    # Service tools
    "search_services",
    "ServiceSearchParams",
]
