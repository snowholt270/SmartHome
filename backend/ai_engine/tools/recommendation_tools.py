"""
AI-powered recommendation tools for the SmartHome AI Engine.

This module provides LangChain tools for generating personalized property
recommendations using AI models and user behavior analysis.

Author: Nariman Jafari
Date: September 14, 2025
"""

import json
import logging
import math
from typing import Dict, List, Optional, Any, Union, Tuple
from decimal import Decimal

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from config.models import ModelManager
from config.settings import get_settings

# Configure logging
logger = logging.getLogger(__name__)

# Get settings instance
settings = get_settings()


class PropertyScore(BaseModel):
    """Property scoring result"""

    property_id: str = Field(..., description="Property identifier")
    score: float = Field(..., description="Recommendation score (0-100)")
    reasons: List[str] = Field(
        default_factory=list, description="Reasons for recommendation"
    )
    price_match: float = Field(..., description="Price compatibility score")
    location_match: float = Field(..., description="Location preference match")
    feature_match: float = Field(..., description="Feature preference match")


class RecommendationParams(BaseModel):
    """Parameters for generating recommendations"""

    user_preferences: Dict[str, Any] = Field(
        ..., description="User preferences and search criteria"
    )
    properties: List[Dict[str, Any]] = Field(..., description="Properties to evaluate")
    user_behavior: Optional[Dict[str, Any]] = Field(
        None, description="User behavior patterns"
    )
    max_recommendations: int = Field(
        10, description="Maximum number of recommendations"
    )


def _calculate_price_score(
    property_price: float, user_budget: Dict[str, Any], weight: float = 0.3
) -> Tuple[float, List[str]]:
    """
    Calculate price compatibility score.

    Args:
        property_price: Property listing price
        user_budget: User budget preferences with min/max
        weight: Weight factor for price in overall score

    Returns:
        Tuple of (score, reasons)
    """
    reasons = []
    score = 0.0

    try:
        min_price = user_budget.get("min", 0)
        max_price = user_budget.get("max")
        preferred_price = user_budget.get("preferred")

        # If no budget constraints, give neutral score
        if not max_price and not min_price:
            return 50.0 * weight, ["No specific budget constraints"]

        # Check if within budget range
        if min_price and property_price < min_price:
            score = 20.0  # Below minimum budget
            reasons.append(f"Below minimum budget (${min_price:,.0f})")
        elif max_price and property_price > max_price:
            # Calculate how much over budget
            over_percentage = ((property_price - max_price) / max_price) * 100
            if over_percentage <= 10:
                score = 40.0  # Slightly over budget
                reasons.append(f"Slightly over budget by {over_percentage:.1f}%")
            elif over_percentage <= 25:
                score = 20.0  # Moderately over budget
                reasons.append(f"Moderately over budget by {over_percentage:.1f}%")
            else:
                score = 5.0  # Significantly over budget
                reasons.append(f"Significantly over budget by {over_percentage:.1f}%")
        else:
            # Within budget range
            if preferred_price:
                # Calculate distance from preferred price
                price_diff = abs(property_price - preferred_price)
                percentage_diff = (price_diff / preferred_price) * 100

                if percentage_diff <= 5:
                    score = 95.0  # Very close to preferred price
                    reasons.append("Very close to preferred price")
                elif percentage_diff <= 15:
                    score = 85.0  # Close to preferred price
                    reasons.append("Close to preferred price")
                elif percentage_diff <= 30:
                    score = 70.0  # Somewhat close to preferred price
                    reasons.append("Within reasonable range of preferred price")
                else:
                    score = 60.0  # Within budget but far from preferred
                    reasons.append("Within budget range")
            else:
                # No specific preferred price, just within range
                if max_price:
                    # Calculate position within budget range
                    budget_range = max_price - min_price
                    position = (property_price - min_price) / budget_range

                    if position <= 0.7:  # In lower 70% of budget
                        score = 80.0
                        reasons.append("Good value within budget")
                    else:
                        score = 65.0
                        reasons.append("Within budget range")
                else:
                    score = 70.0
                    reasons.append("Above minimum budget")

        return score * weight, reasons

    except Exception as e:
        logger.error(f"Error calculating price score: {e}")
        return 50.0 * weight, ["Unable to evaluate price compatibility"]


def _calculate_location_score(
    property_location: Dict[str, Any],
    user_preferences: Dict[str, Any],
    weight: float = 0.25,
) -> Tuple[float, List[str]]:
    """
    Calculate location preference match score.

    Args:
        property_location: Property address and location data
        user_preferences: User location preferences
        weight: Weight factor for location in overall score

    Returns:
        Tuple of (score, reasons)
    """
    reasons = []
    score = 50.0  # Default neutral score

    try:
        # Extract property location info
        prop_city = property_location.get("city", "").lower()
        prop_neighborhood = property_location.get("neighborhood", "").lower()
        prop_state = property_location.get("state", "").lower()

        # Extract user preferences
        favorite_neighborhoods = user_preferences.get("favorite_neighborhoods", [])
        favorite_cities = user_preferences.get("favorite_cities", [])
        preferred_locations = user_preferences.get("locations", [])

        # Convert to lowercase for comparison
        favorite_neighborhoods = [n.lower() for n in favorite_neighborhoods]
        favorite_cities = [c.lower() for c in favorite_cities]
        preferred_locations = [l.lower() for l in preferred_locations]

        # Check for exact neighborhood match
        if prop_neighborhood and prop_neighborhood in favorite_neighborhoods:
            score = 90.0
            reasons.append(
                f"In favorite neighborhood: {property_location.get('neighborhood')}"
            )

        # Check for city match
        elif prop_city and prop_city in favorite_cities:
            score = 80.0
            reasons.append(f"In favorite city: {property_location.get('city')}")

        # Check for general location preferences
        elif any(
            loc in prop_city or loc in prop_neighborhood for loc in preferred_locations
        ):
            score = 75.0
            reasons.append("Matches location preferences")

        # Check for state match (less important)
        elif prop_state and any(
            prop_state in loc.lower() for loc in preferred_locations
        ):
            score = 60.0
            reasons.append("In preferred state/region")

        # If no specific preferences, check for desirable area indicators
        else:
            # Look for keywords that might indicate desirable areas
            location_text = f"{prop_city} {prop_neighborhood}".lower()
            desirable_keywords = [
                "downtown",
                "center",
                "historic",
                "waterfront",
                "hills",
                "park",
            ]

            if any(keyword in location_text for keyword in desirable_keywords):
                score = 65.0
                reasons.append("In potentially desirable area")
            else:
                score = 50.0
                reasons.append("Location not specifically preferred")

        return score * weight, reasons

    except Exception as e:
        logger.error(f"Error calculating location score: {e}")
        return 50.0 * weight, ["Unable to evaluate location compatibility"]


def _calculate_feature_score(
    property_features: Dict[str, Any],
    user_preferences: Dict[str, Any],
    weight: float = 0.25,
) -> Tuple[float, List[str]]:
    """
    Calculate feature preference match score.

    Args:
        property_features: Property details and features
        user_preferences: User feature preferences
        weight: Weight factor for features in overall score

    Returns:
        Tuple of (score, reasons)
    """
    reasons = []
    total_score = 0.0
    feature_count = 0

    try:
        # Define feature mappings and weights
        feature_checks = [
            # (property_key, user_pref_key, feature_name, max_points)
            ("num_bedrooms", "bedrooms", "bedrooms", 20),
            ("num_bathrooms_half", "bathrooms", "bathrooms", 15),
            ("sqft", "sqft", "square footage", 15),
            ("property_type", "property_types", "property type", 20),
            ("swimming_pool", "pool", "swimming pool", 10),
            ("garage", "garage", "garage", 10),
            ("year_built", "year_built", "year built", 10),
        ]

        for prop_key, pref_key, feature_name, max_points in feature_checks:
            feature_count += 1
            prop_value = property_features.get(prop_key)
            pref_value = user_preferences.get(pref_key)

            if prop_value is None:
                continue  # Skip if property doesn't have this feature

            if pref_value is None:
                # No preference set, give neutral score
                total_score += max_points * 0.5
                continue

            # Handle different types of preferences
            if prop_key == "num_bedrooms":
                if isinstance(pref_value, dict):
                    min_bed = pref_value.get("min", 0)
                    max_bed = pref_value.get("max", 999)
                    preferred_bed = pref_value.get("preferred")

                    if min_bed <= prop_value <= max_bed:
                        if preferred_bed and prop_value == preferred_bed:
                            total_score += max_points
                            reasons.append(
                                f"Perfect bedroom count match ({prop_value})"
                            )
                        else:
                            total_score += max_points * 0.8
                            reasons.append(f"Good bedroom count ({prop_value})")
                    else:
                        total_score += max_points * 0.2
                        reasons.append(f"Bedroom count outside preferred range")
                elif isinstance(pref_value, int) and prop_value == pref_value:
                    total_score += max_points
                    reasons.append(f"Perfect bedroom count match ({prop_value})")

            elif prop_key == "num_bathrooms_half":
                if isinstance(pref_value, dict):
                    min_bath = pref_value.get("min", 0)
                    if prop_value >= min_bath:
                        total_score += max_points
                        reasons.append(f"Sufficient bathrooms ({prop_value})")
                    else:
                        total_score += max_points * 0.3
                elif isinstance(pref_value, (int, float)) and prop_value >= pref_value:
                    total_score += max_points
                    reasons.append(f"Sufficient bathrooms ({prop_value})")

            elif prop_key == "sqft":
                if isinstance(pref_value, dict):
                    min_sqft = pref_value.get("min", 0)
                    max_sqft = pref_value.get("max", 999999)

                    try:
                        prop_sqft = int(str(prop_value).replace(",", ""))
                        if min_sqft <= prop_sqft <= max_sqft:
                            total_score += max_points
                            reasons.append(f"Good size match ({prop_sqft:,} sqft)")
                        else:
                            total_score += max_points * 0.3
                    except (ValueError, TypeError):
                        total_score += max_points * 0.5
                elif isinstance(pref_value, (int, str)):
                    try:
                        pref_sqft = int(str(pref_value).replace(",", ""))
                        prop_sqft = int(str(prop_value).replace(",", ""))
                        if prop_sqft >= pref_sqft * 0.8:  # Within 20% of preference
                            total_score += max_points
                            reasons.append(f"Good size match ({prop_sqft:,} sqft)")
                    except (ValueError, TypeError):
                        total_score += max_points * 0.5

            elif prop_key == "property_type":
                if isinstance(pref_value, list):
                    if prop_value.lower() in [pt.lower() for pt in pref_value]:
                        total_score += max_points
                        reasons.append(f"Preferred property type ({prop_value})")
                    else:
                        total_score += max_points * 0.2
                elif isinstance(pref_value, str):
                    if prop_value.lower() == pref_value.lower():
                        total_score += max_points
                        reasons.append(f"Preferred property type ({prop_value})")

            elif prop_key in ["swimming_pool", "garage"]:
                if isinstance(pref_value, bool) and pref_value:
                    if prop_value:
                        total_score += max_points
                        reasons.append(f"Has desired {feature_name}")
                    else:
                        total_score += max_points * 0.1
                        reasons.append(f"Missing desired {feature_name}")
                elif not pref_value:
                    total_score += max_points * 0.7  # Neutral if not important

            elif prop_key == "year_built":
                if isinstance(pref_value, dict):
                    min_year = pref_value.get("min", 1800)
                    max_year = pref_value.get("max", 2030)

                    try:
                        prop_year = int(str(prop_value))
                        if min_year <= prop_year <= max_year:
                            total_score += max_points
                            reasons.append(
                                f"Built in preferred timeframe ({prop_year})"
                            )
                        else:
                            total_score += max_points * 0.3
                    except (ValueError, TypeError):
                        total_score += max_points * 0.5

        # Calculate average score
        if feature_count > 0:
            average_score = (total_score / (feature_count * 20)) * 100
        else:
            average_score = 50.0

        return average_score * weight, reasons

    except Exception as e:
        logger.error(f"Error calculating feature score: {e}")
        return 50.0 * weight, ["Unable to evaluate feature compatibility"]


def _calculate_behavior_score(
    property_data: Dict[str, Any], user_behavior: Dict[str, Any], weight: float = 0.2
) -> Tuple[float, List[str]]:
    """
    Calculate score based on user behavior patterns.

    Args:
        property_data: Property information
        user_behavior: User behavior patterns and history
        weight: Weight factor for behavior in overall score

    Returns:
        Tuple of (score, reasons)
    """
    reasons = []
    score = 50.0  # Default neutral score

    try:
        if not user_behavior:
            return score * weight, ["No behavior data available"]

        # Analyze search patterns
        search_patterns = user_behavior.get("search_patterns", {})
        viewed_properties = user_behavior.get("viewed_properties", [])
        time_preferences = user_behavior.get("time_preferences", {})

        # Check if similar to previously viewed properties
        if viewed_properties:
            prop_type = (
                property_data.get("details", {}).get("property_type", "").lower()
            )
            prop_price = property_data.get("list_price", 0)

            similar_views = 0
            for viewed in viewed_properties:
                viewed_type = viewed.get("property_type", "").lower()
                viewed_price = viewed.get("price", 0)

                # Check type similarity
                if prop_type == viewed_type:
                    similar_views += 1

                # Check price similarity (within 20%)
                if (
                    viewed_price > 0
                    and abs(prop_price - viewed_price) / viewed_price <= 0.2
                ):
                    similar_views += 1

            if similar_views > 0:
                similarity_score = min(90.0, 60.0 + (similar_views * 10))
                score = similarity_score
                reasons.append(
                    f"Similar to {similar_views} previously viewed properties"
                )

        # Check search frequency patterns
        if search_patterns:
            frequent_cities = search_patterns.get("frequent_cities", [])
            frequent_types = search_patterns.get("frequent_property_types", [])

            prop_city = property_data.get("address", {}).get("city", "").lower()
            prop_type = (
                property_data.get("details", {}).get("property_type", "").lower()
            )

            if prop_city in [c.lower() for c in frequent_cities]:
                score += 10
                reasons.append("In frequently searched city")

            if prop_type in [t.lower() for t in frequent_types]:
                score += 10
                reasons.append("Frequently searched property type")

        # Cap the score at 100
        score = min(100.0, score)

        return score * weight, reasons

    except Exception as e:
        logger.error(f"Error calculating behavior score: {e}")
        return 50.0 * weight, ["Unable to evaluate behavior compatibility"]


@tool
async def generate_recommendations(
    user_preferences: Dict[str, Any],
    properties: List[Dict[str, Any]],
    user_behavior: Optional[Dict[str, Any]] = None,
    max_recommendations: int = 10,
) -> str:
    """
    Generate personalized property recommendations using AI analysis.

    This tool analyzes user preferences, search behavior, and property features
    to generate personalized recommendations with scoring and explanations.

    Args:
        user_preferences: User preferences including budget, location, and features
        properties: List of properties to evaluate and rank
        user_behavior: Optional user behavior patterns and search history
        max_recommendations: Maximum number of recommendations to return

    Returns:
        Formatted string with top property recommendations and explanations
    """
    try:
        logger.info(f"Generating recommendations for {len(properties)} properties")

        if not properties:
            return "❌ **No Properties Available:** No properties provided for recommendation analysis"

        if not user_preferences:
            return "❌ **No Preferences:** User preferences required for personalized recommendations"

        # Score all properties
        scored_properties = []

        for property_data in properties:
            try:
                # Extract property information
                property_id = property_data.get("mls_number", "Unknown")
                property_price = property_data.get("list_price", 0)
                property_location = property_data.get("address", {})
                property_features = property_data.get("details", {})

                # Calculate individual scores
                price_score, price_reasons = _calculate_price_score(
                    property_price, user_preferences.get("budget", {}), weight=0.3
                )

                location_score, location_reasons = _calculate_location_score(
                    property_location, user_preferences, weight=0.25
                )

                feature_score, feature_reasons = _calculate_feature_score(
                    property_features, user_preferences, weight=0.25
                )

                behavior_score, behavior_reasons = _calculate_behavior_score(
                    property_data, user_behavior or {}, weight=0.2
                )

                # Calculate total score
                total_score = (
                    price_score + location_score + feature_score + behavior_score
                )

                # Combine all reasons
                all_reasons = (
                    price_reasons
                    + location_reasons
                    + feature_reasons
                    + behavior_reasons
                )

                # Create property score object
                property_score = PropertyScore(
                    property_id=property_id,
                    score=total_score,
                    reasons=all_reasons,
                    price_match=price_score / 0.3,  # Normalize back to 0-100
                    location_match=location_score / 0.25,
                    feature_match=feature_score / 0.25,
                )

                scored_properties.append((property_score, property_data))

            except Exception as e:
                logger.error(
                    f"Error scoring property {property_data.get('mls_number', 'Unknown')}: {e}"
                )
                continue

        if not scored_properties:
            return "❌ **Scoring Error:** Unable to score any properties for recommendations"

        # Sort by score (highest first)
        scored_properties.sort(key=lambda x: x[0].score, reverse=True)

        # Take top recommendations
        top_recommendations = scored_properties[:max_recommendations]

        # Format recommendations
        result_parts = [
            f"🎯 **Personalized Property Recommendations**",
            f"📊 **Analyzed:** {len(properties)} properties",
            f"🏆 **Top Recommendations:** {len(top_recommendations)}",
            "",
        ]

        # Add user preference summary
        if user_preferences.get("budget"):
            budget = user_preferences["budget"]
            budget_str = (
                f"${budget.get('min', 0):,.0f} - ${budget.get('max', 'No limit')}"
            )
            if budget.get("max"):
                budget_str = f"${budget.get('min', 0):,.0f} - ${budget['max']:,.0f}"
            result_parts.append(f"💰 **Your Budget:** {budget_str}")

        if user_preferences.get("favorite_neighborhoods"):
            neighborhoods = ", ".join(user_preferences["favorite_neighborhoods"][:3])
            result_parts.append(f"🏘️ **Preferred Areas:** {neighborhoods}")

        if user_preferences.get("favorite_property_types"):
            types = ", ".join(user_preferences["favorite_property_types"][:3])
            result_parts.append(f"🏠 **Preferred Types:** {types}")

        result_parts.extend(["", "**🌟 Recommended Properties:**"])

        # Format each recommendation
        for i, (score_obj, property_data) in enumerate(top_recommendations, 1):
            # Basic property info
            mls = property_data.get("mls_number", "N/A")
            price = property_data.get("list_price")
            price_str = f"${price:,.0f}" if price else "Price not available"

            # Address
            address = property_data.get("address", {})
            street = f"{address.get('street_number', '')} {address.get('street_name', '')}".strip()
            city = address.get("city", "")

            # Property details
            details = property_data.get("details", {})
            bedrooms = details.get("num_bedrooms")
            bathrooms = details.get("num_bathrooms_half") or details.get(
                "num_bathrooms"
            )
            sqft = details.get("sqft")
            property_type = details.get("property_type", "Property")

            # Score visualization
            score_stars = "⭐" * min(5, max(1, int(score_obj.score / 20)))
            score_color = (
                "🟢"
                if score_obj.score >= 80
                else "🟡" if score_obj.score >= 60 else "🔴"
            )

            result_parts.extend(
                [
                    f"\n**{i}.** {score_color} **{property_type}** - MLS #{mls} {score_stars}",
                    f"   💰 **Price:** {price_str}",
                    (
                        f"   📍 **Location:** {street}, {city}"
                        if street and city
                        else f"   📍 **Location:** {city}"
                    ),
                ]
            )

            # Property details
            details_parts = []
            if bedrooms is not None:
                details_parts.append(f"{bedrooms} bed")
            if bathrooms is not None:
                details_parts.append(f"{bathrooms} bath")
            if sqft:
                details_parts.append(f"{sqft} sqft")

            if details_parts:
                result_parts.append(f"   🏡 **Details:** {' | '.join(details_parts)}")

            # Recommendation score and reasons
            result_parts.append(f"   📊 **Match Score:** {score_obj.score:.1f}/100")

            # Top reasons for recommendation
            top_reasons = score_obj.reasons[:3]  # Show top 3 reasons
            if top_reasons:
                result_parts.append(
                    f"   💡 **Why recommended:** {'; '.join(top_reasons)}"
                )

            # Individual score breakdown for top recommendation
            if i == 1:
                result_parts.extend(
                    [
                        f"   📈 **Score Breakdown:**",
                        f"      • Price Match: {score_obj.price_match:.0f}/100",
                        f"      • Location Match: {score_obj.location_match:.0f}/100",
                        f"      • Feature Match: {score_obj.feature_match:.0f}/100",
                    ]
                )

        # Add summary statistics
        avg_score = sum(score.score for score, _ in top_recommendations) / len(
            top_recommendations
        )
        best_score = top_recommendations[0][0].score

        result_parts.extend(
            [
                "",
                f"📈 **Recommendation Quality:**",
                f"• Best match score: {best_score:.1f}/100",
                f"• Average score: {avg_score:.1f}/100",
            ]
        )

        # Add personalization tip
        if avg_score < 70:
            result_parts.append(
                "\n💡 **Tip:** Consider adjusting your preferences or budget to find better matches"
            )
        elif best_score > 85:
            result_parts.append(
                "\n🎉 **Great news:** We found excellent matches for your preferences!"
            )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error generating recommendations: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Recommendation Error:** {error_msg}"


@tool
async def analyze_user_behavior(
    search_history: List[Dict[str, Any]],
    viewed_properties: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Analyze user behavior patterns to improve recommendations.

    Analyzes search history and property viewing patterns to identify
    user preferences and behavior trends.

    Args:
        search_history: List of user's search history entries
        viewed_properties: Optional list of properties the user has viewed

    Returns:
        Behavioral analysis insights and patterns
    """
    try:
        logger.info(f"Analyzing behavior from {len(search_history)} searches")

        if not search_history:
            return "📊 **No Search History:** No search data available for behavior analysis"

        # Initialize analysis containers
        cities_searched = {}
        property_types_searched = {}
        price_ranges = []
        bedroom_preferences = []
        bathroom_preferences = []
        search_frequency = {}
        feature_preferences = {}

        # Analyze search patterns
        for search in search_history:
            search_filters = search.get("search_filters", {})
            search_date = search.get("created_at", "")

            # Extract search date for frequency analysis
            if search_date:
                date_key = search_date[:10]  # YYYY-MM-DD
                search_frequency[date_key] = search_frequency.get(date_key, 0) + 1

            # Analyze location preferences
            city = search_filters.get("city")
            if city:
                cities_searched[city] = cities_searched.get(city, 0) + 1

            # Analyze property type preferences
            prop_type = search_filters.get("property_type")
            if prop_type:
                property_types_searched[prop_type] = (
                    property_types_searched.get(prop_type, 0) + 1
                )

            # Analyze price preferences
            min_price = search_filters.get("min_price")
            max_price = search_filters.get("max_price")
            if min_price or max_price:
                price_ranges.append((min_price or 0, max_price or float("inf")))

            # Analyze bedroom/bathroom preferences
            min_bedrooms = search_filters.get("min_bedrooms")
            max_bedrooms = search_filters.get("max_bedrooms")
            if min_bedrooms:
                bedroom_preferences.append(min_bedrooms)
            if max_bedrooms:
                bedroom_preferences.append(max_bedrooms)

            min_bathrooms = search_filters.get("min_bathrooms")
            if min_bathrooms:
                bathroom_preferences.append(min_bathrooms)

            # Analyze feature preferences
            if search_filters.get("has_pool"):
                feature_preferences["pool"] = feature_preferences.get("pool", 0) + 1
            if search_filters.get("has_garage"):
                feature_preferences["garage"] = feature_preferences.get("garage", 0) + 1

        # Format analysis results
        result_parts = [
            f"📊 **User Behavior Analysis**",
            f"🔍 **Total Searches Analyzed:** {len(search_history)}",
            "",
        ]

        # Most searched locations
        if cities_searched:
            sorted_cities = sorted(
                cities_searched.items(), key=lambda x: x[1], reverse=True
            )
            result_parts.append("📍 **Location Preferences:**")
            for city, count in sorted_cities[:5]:  # Top 5 cities
                percentage = (count / len(search_history)) * 100
                result_parts.append(f"• {city}: {count} searches ({percentage:.1f}%)")
            result_parts.append("")

        # Property type preferences
        if property_types_searched:
            sorted_types = sorted(
                property_types_searched.items(), key=lambda x: x[1], reverse=True
            )
            result_parts.append("🏠 **Property Type Preferences:**")
            for prop_type, count in sorted_types:
                percentage = (count / len(search_history)) * 100
                result_parts.append(
                    f"• {prop_type}: {count} searches ({percentage:.1f}%)"
                )
            result_parts.append("")

        # Price range analysis
        if price_ranges:
            min_prices = [pr[0] for pr in price_ranges if pr[0] > 0]
            max_prices = [pr[1] for pr in price_ranges if pr[1] != float("inf")]

            if min_prices or max_prices:
                result_parts.append("💰 **Price Range Patterns:**")

                if min_prices:
                    avg_min = sum(min_prices) / len(min_prices)
                    result_parts.append(f"• Average minimum budget: ${avg_min:,.0f}")

                if max_prices:
                    avg_max = sum(max_prices) / len(max_prices)
                    result_parts.append(f"• Average maximum budget: ${avg_max:,.0f}")

                result_parts.append("")

        # Bedroom preferences
        if bedroom_preferences:
            avg_bedrooms = sum(bedroom_preferences) / len(bedroom_preferences)
            most_common_bed = max(
                set(bedroom_preferences), key=bedroom_preferences.count
            )
            result_parts.append("🛏️ **Bedroom Preferences:**")
            result_parts.append(f"• Most searched: {most_common_bed} bedrooms")
            result_parts.append(f"• Average preference: {avg_bedrooms:.1f} bedrooms")
            result_parts.append("")

        # Feature preferences
        if feature_preferences:
            result_parts.append("✨ **Feature Preferences:**")
            total_searches = len(search_history)
            for feature, count in feature_preferences.items():
                percentage = (count / total_searches) * 100
                result_parts.append(
                    f"• {feature.title()}: {percentage:.1f}% of searches"
                )
            result_parts.append("")

        # Search frequency patterns
        if len(search_frequency) >= 7:  # At least a week of data
            daily_searches = list(search_frequency.values())
            avg_daily = sum(daily_searches) / len(daily_searches)
            max_daily = max(daily_searches)

            result_parts.append("📈 **Search Activity Patterns:**")
            result_parts.append(f"• Average searches per day: {avg_daily:.1f}")
            result_parts.append(f"• Peak activity: {max_daily} searches in one day")

            # Determine search intensity
            if avg_daily >= 3:
                intensity = "Very Active"
            elif avg_daily >= 1.5:
                intensity = "Active"
            elif avg_daily >= 0.5:
                intensity = "Moderate"
            else:
                intensity = "Casual"

            result_parts.append(f"• Search intensity: {intensity}")
            result_parts.append("")

        # Generate insights and recommendations
        result_parts.append("💡 **Behavioral Insights:**")

        insights = []

        # Location consistency
        if cities_searched:
            top_city_searches = max(cities_searched.values())
            total_searches = len(search_history)
            location_consistency = (top_city_searches / total_searches) * 100

            if location_consistency >= 70:
                insights.append(
                    f"Strong location preference - {location_consistency:.0f}% searches in preferred area"
                )
            elif location_consistency >= 40:
                insights.append(
                    f"Moderate location preference - exploring multiple areas"
                )
            else:
                insights.append(
                    "Open to various locations - exploring many different areas"
                )

        # Property type consistency
        if property_types_searched:
            top_type_searches = max(property_types_searched.values())
            type_consistency = (top_type_searches / len(search_history)) * 100

            if type_consistency >= 70:
                insights.append(
                    f"Clear property type preference - focused search approach"
                )
            else:
                insights.append(
                    "Exploring multiple property types - keeping options open"
                )

        # Price stability
        if len(price_ranges) >= 3:
            price_variations = []
            for min_p, max_p in price_ranges:
                if min_p > 0 and max_p != float("inf"):
                    price_variations.append(max_p - min_p)

            if price_variations:
                avg_range = sum(price_variations) / len(price_variations)
                if avg_range <= 100000:
                    insights.append("Narrow price range - clear budget constraints")
                elif avg_range <= 300000:
                    insights.append(
                        "Moderate price flexibility - reasonable budget range"
                    )
                else:
                    insights.append("Wide price range - flexible budget approach")

        # Search evolution
        if len(search_history) >= 5:
            recent_searches = search_history[:3]  # Most recent 3
            older_searches = search_history[-3:]  # Oldest 3

            # Compare price ranges between recent and older searches
            recent_prices = []
            older_prices = []

            for search in recent_searches:
                max_price = search.get("search_filters", {}).get("max_price")
                if max_price:
                    recent_prices.append(max_price)

            for search in older_searches:
                max_price = search.get("search_filters", {}).get("max_price")
                if max_price:
                    older_prices.append(max_price)

            if recent_prices and older_prices:
                recent_avg = sum(recent_prices) / len(recent_prices)
                older_avg = sum(older_prices) / len(older_prices)
                price_change = ((recent_avg - older_avg) / older_avg) * 100

                if price_change > 10:
                    insights.append(
                        f"Budget increasing over time (+{price_change:.0f}%)"
                    )
                elif price_change < -10:
                    insights.append(
                        f"Budget decreasing over time ({price_change:.0f}%)"
                    )
                else:
                    insights.append("Stable budget preferences over time")

        # Add insights to results
        for insight in insights:
            result_parts.append(f"• {insight}")

        # Viewed properties analysis (if available)
        if viewed_properties:
            result_parts.extend(["", f"👁️ **Property Viewing Analysis:**"])
            result_parts.append(f"• Total properties viewed: {len(viewed_properties)}")

            # Analyze viewed property characteristics
            viewed_cities = {}
            viewed_types = {}
            viewed_prices = []

            for prop in viewed_properties:
                city = prop.get("city")
                if city:
                    viewed_cities[city] = viewed_cities.get(city, 0) + 1

                prop_type = prop.get("property_type")
                if prop_type:
                    viewed_types[prop_type] = viewed_types.get(prop_type, 0) + 1

                price = prop.get("price")
                if price:
                    viewed_prices.append(price)

            if viewed_prices:
                avg_viewed_price = sum(viewed_prices) / len(viewed_prices)
                result_parts.append(
                    f"• Average price of viewed properties: ${avg_viewed_price:,.0f}"
                )

            if viewed_types:
                most_viewed_type = max(viewed_types.items(), key=lambda x: x[1])
                result_parts.append(
                    f"• Most viewed property type: {most_viewed_type[0]} ({most_viewed_type[1]} properties)"
                )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error analyzing user behavior: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Analysis Error:** {error_msg}"


@tool
def calculate_property_score(
    property_data: Dict[str, Any],
    user_preferences: Dict[str, Any],
    weights: Optional[Dict[str, float]] = None,
) -> str:
    """
    Calculate a detailed compatibility score for a single property.

    Provides detailed scoring breakdown for price, location, features,
    and overall compatibility with user preferences.

    Args:
        property_data: Complete property information
        user_preferences: User preferences and criteria
        weights: Optional custom weights for different scoring factors

    Returns:
        Detailed scoring breakdown and analysis
    """
    try:
        logger.info(
            f"Calculating score for property: {property_data.get('mls_number', 'Unknown')}"
        )

        # Default weights if not provided
        if not weights:
            weights = {
                "price": 0.3,
                "location": 0.25,
                "features": 0.25,
                "behavior": 0.2,
            }

        # Extract property information
        property_id = property_data.get("mls_number", "Unknown")
        property_price = property_data.get("list_price", 0)
        property_location = property_data.get("address", {})
        property_features = property_data.get("details", {})

        # Calculate individual scores
        price_score, price_reasons = _calculate_price_score(
            property_price, user_preferences.get("budget", {}), weight=weights["price"]
        )

        location_score, location_reasons = _calculate_location_score(
            property_location, user_preferences, weight=weights["location"]
        )

        feature_score, feature_reasons = _calculate_feature_score(
            property_features, user_preferences, weight=weights["features"]
        )

        # Calculate total score
        total_score = price_score + location_score + feature_score

        # Normalize individual scores for display
        price_display = price_score / weights["price"]
        location_display = location_score / weights["location"]
        feature_display = feature_score / weights["features"]

        # Format property basic info
        address = property_location
        street = f"{address.get('street_number', '')} {address.get('street_name', '')}".strip()
        city = address.get("city", "")

        details = property_features
        bedrooms = details.get("num_bedrooms")
        bathrooms = details.get("num_bathrooms_half") or details.get("num_bathrooms")
        sqft = details.get("sqft")
        property_type = details.get("property_type", "Property")

        # Format results
        result_parts = [
            f"📊 **Property Compatibility Analysis**",
            f"🏠 **Property:** {property_type} - MLS #{property_id}",
            (
                f"💰 **Price:** ${property_price:,.0f}"
                if property_price
                else "💰 **Price:** Not available"
            ),
            (
                f"📍 **Location:** {street}, {city}"
                if street and city
                else f"📍 **Location:** {city}"
            ),
            "",
        ]

        # Property details
        details_parts = []
        if bedrooms is not None:
            details_parts.append(f"{bedrooms} bed")
        if bathrooms is not None:
            details_parts.append(f"{bathrooms} bath")
        if sqft:
            details_parts.append(f"{sqft} sqft")

        if details_parts:
            result_parts.append(f"🏡 **Details:** {' | '.join(details_parts)}")
            result_parts.append("")

        # Overall compatibility score
        score_color = "🟢" if total_score >= 80 else "🟡" if total_score >= 60 else "🔴"
        score_stars = "⭐" * min(5, max(1, int(total_score / 20)))

        result_parts.extend(
            [
                f"🎯 **Overall Compatibility Score**",
                f"{score_color} **{total_score:.1f}/100** {score_stars}",
                "",
            ]
        )

        # Detailed score breakdown
        result_parts.extend(
            [
                f"📈 **Score Breakdown:**",
                f"💰 **Price Compatibility:** {price_display:.1f}/100 (Weight: {weights['price']*100:.0f}%)",
                f"📍 **Location Match:** {location_display:.1f}/100 (Weight: {weights['location']*100:.0f}%)",
                f"✨ **Feature Match:** {feature_display:.1f}/100 (Weight: {weights['features']*100:.0f}%)",
                "",
            ]
        )

        # Detailed reasons for each category
        if price_reasons:
            result_parts.append("💰 **Price Analysis:**")
            for reason in price_reasons:
                result_parts.append(f"• {reason}")
            result_parts.append("")

        if location_reasons:
            result_parts.append("📍 **Location Analysis:**")
            for reason in location_reasons:
                result_parts.append(f"• {reason}")
            result_parts.append("")

        if feature_reasons:
            result_parts.append("✨ **Feature Analysis:**")
            for reason in feature_reasons:
                result_parts.append(f"• {reason}")
            result_parts.append("")

        # Overall recommendation
        if total_score >= 85:
            recommendation = (
                "🌟 **Highly Recommended** - Excellent match for your preferences!"
            )
        elif total_score >= 70:
            recommendation = "👍 **Recommended** - Good match with minor compromises"
        elif total_score >= 55:
            recommendation = (
                "🤔 **Consider** - Moderate match, review details carefully"
            )
        else:
            recommendation = "❌ **Not Recommended** - Poor match for your preferences"

        result_parts.extend(["🎯 **Recommendation:**", recommendation])

        # Improvement suggestions
        if total_score < 80:
            result_parts.extend(["", "💡 **For Better Matches:**"])

            suggestions = []
            if price_display < 60:
                suggestions.append("Consider adjusting your budget range")
            if location_display < 60:
                suggestions.append("Expand your preferred location criteria")
            if feature_display < 60:
                suggestions.append("Review your must-have features list")

            for suggestion in suggestions:
                result_parts.append(f"• {suggestion}")

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error calculating property score: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Scoring Error:** {error_msg}"


# Export all tools for easy import
__all__ = [
    "generate_recommendations",
    "analyze_user_behavior",
    "calculate_property_score",
    "PropertyScore",
    "RecommendationParams",
]
