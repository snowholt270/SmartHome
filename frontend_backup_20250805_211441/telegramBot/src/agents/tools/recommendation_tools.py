"""
Recommendation tools for RecommendationAgent
Provides core functionality for analyzing user preferences, scoring properties, and generating recommendations
"""

import asyncio
from typing import Dict, Any, List, Optional, Tuple, Union
from datetime import datetime, timedelta
from decimal import Decimal
from collections import Counter
import re

import structlog
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

from src.agents.schemas.recommendation_schemas import (
    UserPreferences, PropertyRecommendation, RecommendationCriteria,
    UserBehaviorAnalysis, BudgetPreference, LocationPreference,
    PropertyFeaturePreference, RecommendationType, UserLifestyle
)
from src.models.property import BotUserState, SearchFilters, Listing, ListingSimple, APIResponse
from src.services.api_client import PropertyAPIService, APIServiceError

logger = structlog.get_logger(__name__)


async def analyze_user_preferences_tool(
    user_state: BotUserState,
    search_history: List[Dict[str, Any]],
    viewed_properties: List[int]
) -> UserPreferences:
    """
    Analyze user behavior and extract preferences from search history and activity
    
    Args:
        user_state: Current user state with existing preferences
        search_history: List of previous search queries and filters
        viewed_properties: List of property IDs user has viewed
        
    Returns:
        UserPreferences: Analyzed and updated user preferences
    """
    logger.info("Analyzing user preferences", user_id=user_state.user_id)
    
    try:
        # Start with existing preferences if available
        existing_prefs = user_state.preferences or {}
        
        # Analyze search history patterns
        search_patterns = _analyze_search_patterns(search_history)
        
        # Extract budget preferences
        budget_pref = _extract_budget_preferences(search_history, existing_prefs)
        
        # Extract location preferences
        location_pref = _extract_location_preferences(search_history, existing_prefs)
        
        # Determine property type preferences
        property_types = _extract_property_type_preferences(search_history, existing_prefs)
        
        # Analyze bedroom/bathroom preferences
        bedrooms, bathrooms = _extract_size_preferences(search_history, existing_prefs)
        
        # Determine lifestyle from patterns
        lifestyle = _infer_lifestyle(search_patterns, existing_prefs)
        
        # Calculate confidence score based on data availability
        confidence_score = _calculate_preference_confidence(search_history, viewed_properties, existing_prefs)
        
        user_preferences = UserPreferences(
            property_types=property_types,
            min_bedrooms=bedrooms.get('min'),
            max_bedrooms=bedrooms.get('max'),
            min_bathrooms=bathrooms.get('min'),
            budget=budget_pref,
            location=location_pref,
            lifestyle=lifestyle,
            last_updated=datetime.now(),
            confidence_score=confidence_score
        )
        
        logger.info(
            "User preferences analyzed",
            user_id=user_state.user_id,
            confidence=confidence_score,
            property_types=property_types,
            lifestyle=lifestyle
        )
        
        return user_preferences
        
    except Exception as e:
        logger.error("Error analyzing user preferences", error=str(e), user_id=user_state.user_id)
        # Return minimal preferences on error
        return UserPreferences(
            confidence_score=0.1,
            last_updated=datetime.now()
        )


async def score_properties_tool(
    properties: List[Union[Listing, ListingSimple]],
    user_preferences: UserPreferences,
    recommendation_type: RecommendationType,
    user_behavior: Optional[UserBehaviorAnalysis] = None
) -> List[PropertyRecommendation]:
    """
    Score and rank properties based on user preferences and recommendation type
    
    Args:
        properties: List of properties to score
        user_preferences: User preference model
        recommendation_type: Type of recommendation being generated
        user_behavior: Optional user behavior analysis
        
    Returns:
        List[PropertyRecommendation]: Scored and ranked property recommendations
    """
    logger.info(
        "Scoring properties for recommendations",
        property_count=len(properties),
        recommendation_type=recommendation_type
    )
    
    try:
        scored_properties = []
        
        for property_item in properties:
            try:
                # Calculate individual scores
                location_score = _calculate_location_score(property_item, user_preferences)
                price_score = _calculate_price_score(property_item, user_preferences)
                features_score = _calculate_features_score(property_item, user_preferences)
                lifestyle_score = _calculate_lifestyle_score(property_item, user_preferences)
                
                # Calculate overall score with weights based on recommendation type
                weights = _get_scoring_weights(recommendation_type)
                overall_score = (
                    location_score * weights['location'] +
                    price_score * weights['price'] +
                    features_score * weights['features'] +
                    lifestyle_score * weights['lifestyle']
                )
                
                # Generate reasoning
                reasoning = _generate_recommendation_reasoning(
                    property_item, user_preferences, recommendation_type,
                    location_score, price_score, features_score, lifestyle_score
                )
                
                # Identify matching criteria and concerns
                matching_criteria = _identify_matching_criteria(property_item, user_preferences)
                potential_concerns = _identify_potential_concerns(property_item, user_preferences)
                
                # Calculate confidence based on preference certainty and score
                confidence = min(overall_score * user_preferences.confidence_score, 1.0)
                
                recommendation = PropertyRecommendation(
                    property=property_item,
                    score=overall_score,
                    confidence=confidence,
                    reasoning=reasoning,
                    recommendation_type=recommendation_type,
                    location_score=location_score,
                    price_score=price_score,
                    features_score=features_score,
                    lifestyle_score=lifestyle_score,
                    matching_criteria=matching_criteria,
                    potential_concerns=potential_concerns
                )
                
                scored_properties.append(recommendation)
                
            except Exception as e:
                logger.warning(
                    "Error scoring individual property",
                    property_id=getattr(property_item, 'id', 'unknown'),
                    error=str(e)
                )
                continue
        
        # Sort by score (descending)
        scored_properties.sort(key=lambda x: x.score, reverse=True)
        
        logger.info(
            "Properties scored successfully",
            scored_count=len(scored_properties),
            avg_score=sum(p.score for p in scored_properties) / len(scored_properties) if scored_properties else 0
        )
        
        return scored_properties
        
    except Exception as e:
        logger.error("Error scoring properties", error=str(e))
        return []


async def generate_recommendations_tool(
    scored_properties: List[PropertyRecommendation],
    criteria: RecommendationCriteria,
    user_preferences: UserPreferences
) -> List[PropertyRecommendation]:
    """
    Generate final recommendations from scored properties based on criteria
    
    Args:
        scored_properties: List of scored property recommendations
        criteria: Recommendation criteria for filtering and selection
        user_preferences: User preferences for additional filtering
        
    Returns:
        List[PropertyRecommendation]: Final filtered and ranked recommendations
    """
    logger.info(
        "Generating final recommendations",
        input_count=len(scored_properties),
        max_results=criteria.max_recommendations,
        threshold=criteria.min_score_threshold
    )
    
    try:
        # Filter by minimum score threshold
        filtered_properties = [
            prop for prop in scored_properties
            if prop.score >= criteria.min_score_threshold
        ]
        
        # Diversify results if requested
        if criteria.diversify_results:
            filtered_properties = _diversify_recommendations(filtered_properties, criteria.max_recommendations)
        
        # Select top recommendations
        final_recommendations = filtered_properties[:criteria.max_recommendations]
        
        logger.info(
            "Final recommendations generated",
            final_count=len(final_recommendations),
            filtered_count=len(filtered_properties)
        )
        
        return final_recommendations
        
    except Exception as e:
        logger.error("Error generating final recommendations", error=str(e))
        return []


async def explain_recommendation_tool(
    recommendation: PropertyRecommendation,
    user_preferences: UserPreferences,
    gemini_model: ChatGoogleGenerativeAI
) -> str:
    """
    Generate detailed explanation for a specific recommendation using AI
    
    Args:
        recommendation: Property recommendation to explain
        user_preferences: User preferences for context
        gemini_model: AI model for generating explanations
        
    Returns:
        str: Detailed explanation of the recommendation
    """
    try:
        # Create context for AI explanation
        property_summary = _create_property_summary(recommendation.property)
        preferences_summary = _create_preferences_summary(user_preferences)
        
        prompt = f"""
        Explain why this property is recommended for the user:
        
        Property Details:
        {property_summary}
        
        User Preferences:
        {preferences_summary}
        
        Recommendation Score: {recommendation.score:.2f}
        Matching Criteria: {', '.join(recommendation.matching_criteria)}
        
        Provide a friendly, personalized explanation in 2-3 sentences focusing on why this property matches their needs.
        """
        
        # Generate AI explanation with fallback
        try:
            response = await gemini_model.ainvoke(prompt)
            explanation = response.content.strip()
            
            # Validate and clean the response
            if len(explanation) > 500:
                explanation = explanation[:497] + "..."
            
            return explanation
            
        except Exception as ai_error:
            logger.warning("AI explanation failed, using template", error=str(ai_error))
            return recommendation.reasoning
            
    except Exception as e:
        logger.error("Error generating explanation", error=str(e))
        return recommendation.reasoning


# Helper functions for preference analysis

def _analyze_search_patterns(search_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze patterns in search history"""
    patterns = {
        'price_ranges': [],
        'locations': [],
        'property_types': [],
        'bedrooms': [],
        'bathrooms': [],
        'features': []
    }
    
    for search in search_history:
        filters = search.get('filters', {})
        
        # Extract price patterns
        if 'min_price' in filters or 'max_price' in filters:
            patterns['price_ranges'].append({
                'min': filters.get('min_price'),
                'max': filters.get('max_price')
            })
        
        # Extract location patterns
        if 'location' in filters:
            patterns['locations'].append(filters['location'])
        
        # Extract property type patterns
        if 'property_type' in filters:
            patterns['property_types'].append(filters['property_type'])
        
        # Extract bedroom patterns
        if 'bedrooms' in filters:
            patterns['bedrooms'].append(filters['bedrooms'])
        
        # Extract bathroom patterns
        if 'bathrooms' in filters:
            patterns['bathrooms'].append(filters['bathrooms'])
    
    return patterns


def _extract_budget_preferences(search_history: List[Dict[str, Any]], existing_prefs: Dict[str, Any]) -> BudgetPreference:
    """Extract budget preferences from search patterns"""
    price_ranges = []
    
    for search in search_history:
        filters = search.get('filters', {})
        min_price = filters.get('min_price')
        max_price = filters.get('max_price')
        
        if min_price or max_price:
            price_ranges.append({
                'min': Decimal(str(min_price)) if min_price else None,
                'max': Decimal(str(max_price)) if max_price else None
            })
    
    if price_ranges:
        # Calculate average ranges
        min_prices = [p['min'] for p in price_ranges if p['min']]
        max_prices = [p['max'] for p in price_ranges if p['max']]
        
        avg_min = sum(min_prices) / len(min_prices) if min_prices else None
        avg_max = sum(max_prices) / len(max_prices) if max_prices else None
        
        return BudgetPreference(
            min_price=avg_min,
            max_price=avg_max,
            preferred_price_range=(avg_min, avg_max) if avg_min and avg_max else None
        )
    
    # Fallback to existing preferences
    budget_prefs = existing_prefs.get('budget', {})
    return BudgetPreference(
        min_price=Decimal(str(budget_prefs.get('min_price'))) if budget_prefs.get('min_price') else None,
        max_price=Decimal(str(budget_prefs.get('max_price'))) if budget_prefs.get('max_price') else None
    )


def _extract_location_preferences(search_history: List[Dict[str, Any]], existing_prefs: Dict[str, Any]) -> LocationPreference:
    """Extract location preferences from search patterns"""
    locations = []
    
    for search in search_history:
        filters = search.get('filters', {})
        location = filters.get('location', '').strip()
        if location:
            locations.append(location.lower())
    
    # Count frequency of locations
    location_counts = Counter(locations)
    preferred_cities = [loc for loc, count in location_counts.most_common(5)]
    
    return LocationPreference(
        preferred_cities=preferred_cities,
        preferred_neighborhoods=existing_prefs.get('neighborhoods', [])
    )


def _extract_property_type_preferences(search_history: List[Dict[str, Any]], existing_prefs: Dict[str, Any]) -> List[str]:
    """Extract property type preferences"""
    property_types = []
    
    for search in search_history:
        filters = search.get('filters', {})
        prop_type = filters.get('property_type', '').strip()
        if prop_type:
            property_types.append(prop_type.lower())
    
    # Count frequency and return most common
    type_counts = Counter(property_types)
    return [ptype for ptype, count in type_counts.most_common(3)]


def _extract_size_preferences(search_history: List[Dict[str, Any]], existing_prefs: Dict[str, Any]) -> Tuple[Dict, Dict]:
    """Extract bedroom and bathroom preferences"""
    bedrooms = []
    bathrooms = []
    
    for search in search_history:
        filters = search.get('filters', {})
        
        if 'bedrooms' in filters:
            bedrooms.append(int(filters['bedrooms']))
        
        if 'bathrooms' in filters:
            bathrooms.append(float(filters['bathrooms']))
    
    bedroom_prefs = {}
    if bedrooms:
        bedroom_prefs = {
            'min': min(bedrooms),
            'max': max(bedrooms)
        }
    
    bathroom_prefs = {}
    if bathrooms:
        bathroom_prefs = {
            'min': min(bathrooms)
        }
    
    return bedroom_prefs, bathroom_prefs


def _infer_lifestyle(search_patterns: Dict[str, Any], existing_prefs: Dict[str, Any]) -> Optional[UserLifestyle]:
    """Infer user lifestyle from search patterns"""
    # Simple heuristics for lifestyle inference
    bedrooms = search_patterns.get('bedrooms', [])
    property_types = search_patterns.get('property_types', [])
    
    if bedrooms:
        avg_bedrooms = sum(bedrooms) / len(bedrooms)
        
        if avg_bedrooms >= 3:
            return UserLifestyle.FAMILY_ORIENTED
        elif avg_bedrooms <= 1:
            return UserLifestyle.YOUNG_PROFESSIONAL
    
    if any('condo' in ptype for ptype in property_types):
        return UserLifestyle.PROFESSIONAL
    
    return existing_prefs.get('lifestyle')


def _calculate_preference_confidence(
    search_history: List[Dict[str, Any]],
    viewed_properties: List[int],
    existing_prefs: Dict[str, Any]
) -> float:
    """Calculate confidence score for preferences"""
    score = 0.0
    
    # Search history contributes to confidence
    if len(search_history) >= 5:
        score += 0.4
    elif len(search_history) >= 2:
        score += 0.2
    
    # Viewed properties contribute to confidence
    if len(viewed_properties) >= 10:
        score += 0.3
    elif len(viewed_properties) >= 3:
        score += 0.15
    
    # Existing preferences contribute
    if existing_prefs:
        score += 0.3
    
    return min(score, 1.0)


# Helper functions for property scoring

def _calculate_location_score(property_item: Union[Listing, ListingSimple], user_preferences: UserPreferences) -> float:
    """Calculate location match score"""
    if not user_preferences.location.preferred_cities:
        return 0.5  # Neutral score if no preferences
    
    property_city = ''
    # For full Listing model with address
    if hasattr(property_item, 'address') and property_item.address:
        property_city = getattr(property_item.address, 'city', '').lower()
    # For ListingSimple, we might not have detailed address info
    # Return neutral score for now
    else:
        return 0.5
    
    if property_city in [city.lower() for city in user_preferences.location.preferred_cities]:
        return 1.0
    
    return 0.2  # Low score for non-preferred locations


def _calculate_price_score(property_item: Union[Listing, ListingSimple], user_preferences: UserPreferences) -> float:
    """Calculate price match score"""
    # Try both list_price (from API) and listing_price (legacy)
    price_str = getattr(property_item, 'list_price', None)
    if not price_str:
        return 0.5
    
    try:
        price = Decimal(str(price_str))
    except (ValueError, TypeError):
        return 0.5
    
    budget = user_preferences.budget
    
    # If no budget preferences, return neutral
    if not budget.min_price and not budget.max_price:
        return 0.5
    
    # Check if within budget range
    within_budget = True
    
    if budget.min_price and price < budget.min_price:
        within_budget = False
    
    if budget.max_price and price > budget.max_price:
        within_budget = False
    
    if within_budget:
        return 1.0
    
    # Calculate proximity to budget if outside range
    if budget.max_price and price > budget.max_price:
        overage = float((price - budget.max_price) / budget.max_price)
        return max(0.0, 1.0 - overage)
    
    return 0.3


def _calculate_features_score(property_item: Union[Listing, ListingSimple], user_preferences: UserPreferences) -> float:
    """Calculate features match score"""
    score = 0.0
    checks = 0
    
    # Check bedrooms (from details if available)
    if user_preferences.min_bedrooms:
        checks += 1
        property_bedrooms = None
        # For full Listing model with details
        if hasattr(property_item, 'details') and property_item.details:
            property_bedrooms = getattr(property_item.details, 'num_bedrooms', None)
        # For ListingSimple or fallback
        elif hasattr(property_item, 'bedrooms'):
            property_bedrooms = getattr(property_item, 'bedrooms', None)
            
        if property_bedrooms and property_bedrooms >= user_preferences.min_bedrooms:
            score += 1.0
    
    # Check bathrooms (from details if available)
    if user_preferences.min_bathrooms:
        checks += 1
        property_bathrooms = None
        # For full Listing model with details
        if hasattr(property_item, 'details') and property_item.details:
            property_bathrooms = getattr(property_item.details, 'num_bathrooms', None)
        # For ListingSimple or fallback
        elif hasattr(property_item, 'bathrooms'):
            property_bathrooms = getattr(property_item, 'bathrooms', None)
            
        if property_bathrooms and property_bathrooms >= user_preferences.min_bathrooms:
            score += 1.0
    
    # Check property type (from details or main type field)
    if user_preferences.property_types:
        checks += 1
        property_type = None
        if hasattr(property_item, 'details') and property_item.details and hasattr(property_item.details, 'property_type'):
            property_type = property_item.details.property_type
        elif hasattr(property_item, 'type'):
            property_type = property_item.type
        elif hasattr(property_item, 'property_type'):
            property_type = property_item.property_type
        
        if property_type and property_type.lower() in [pt.lower() for pt in user_preferences.property_types]:
            score += 1.0
    
    return score / checks if checks > 0 else 0.5


def _calculate_lifestyle_score(property_item: Union[Listing, ListingSimple], user_preferences: UserPreferences) -> float:
    """Calculate lifestyle match score"""
    if not user_preferences.lifestyle:
        return 0.5
    
    # Simple lifestyle matching logic
    lifestyle = user_preferences.lifestyle
    
    if lifestyle == UserLifestyle.FAMILY_ORIENTED:
        property_bedrooms = None
        # For full Listing model with details
        if hasattr(property_item, 'details') and property_item.details:
            property_bedrooms = getattr(property_item.details, 'num_bedrooms', None)
        # For ListingSimple or fallback
        elif hasattr(property_item, 'bedrooms'):
            property_bedrooms = getattr(property_item, 'bedrooms', None)
            
        if property_bedrooms and property_bedrooms >= 3:
            return 1.0
        return 0.3
    
    elif lifestyle == UserLifestyle.YOUNG_PROFESSIONAL:
        # Check for condo/apartment types
        property_type = None
        if hasattr(property_item, 'details') and property_item.details and hasattr(property_item.details, 'property_type'):
            property_type = property_item.details.property_type
        elif hasattr(property_item, 'type'):
            property_type = property_item.type
            
        if property_type and 'condo' in property_type.lower():
            return 1.0
        return 0.5
    
    return 0.5


def _get_scoring_weights(recommendation_type: RecommendationType) -> Dict[str, float]:
    """Get scoring weights for different recommendation types"""
    if recommendation_type == RecommendationType.BUDGET_OPTIMIZED:
        return {'location': 0.2, 'price': 0.5, 'features': 0.2, 'lifestyle': 0.1}
    elif recommendation_type == RecommendationType.LOCATION_BASED:
        return {'location': 0.6, 'price': 0.2, 'features': 0.1, 'lifestyle': 0.1}
    elif recommendation_type == RecommendationType.LIFESTYLE_MATCH:
        return {'location': 0.2, 'price': 0.2, 'features': 0.3, 'lifestyle': 0.3}
    else:  # Default balanced weights
        return {'location': 0.3, 'price': 0.3, 'features': 0.2, 'lifestyle': 0.2}


def _generate_recommendation_reasoning(
    property_item: Union[Listing, ListingSimple],
    user_preferences: UserPreferences,
    recommendation_type: RecommendationType,
    location_score: float,
    price_score: float,
    features_score: float,
    lifestyle_score: float
) -> str:
    """Generate reasoning for recommendation"""
    reasons = []
    
    if location_score > 0.7:
        city = getattr(property_item.address, 'city', 'this area') if property_item.address else 'this area'
        reasons.append(f"Located in {city}, which matches your preferred areas")
    
    if price_score > 0.8:
        reasons.append("Priced within your budget range")
    
    if features_score > 0.7:
        reasons.append("Has the features you're looking for")
    
    if lifestyle_score > 0.7:
        reasons.append("Suits your lifestyle preferences")
    
    if not reasons:
        reasons.append("Matches several of your search criteria")
    
    return ". ".join(reasons) + "."


def _identify_matching_criteria(property_item: Union[Listing, ListingSimple], user_preferences: UserPreferences) -> List[str]:
    """Identify specific criteria that match"""
    matches = []
    
    # Check property type
    if user_preferences.property_types:
        property_type = None
        if hasattr(property_item, 'details') and property_item.details and hasattr(property_item.details, 'property_type'):
            property_type = property_item.details.property_type
        elif hasattr(property_item, 'type'):
            property_type = property_item.type
        
        if property_type and property_type.lower() in [pt.lower() for pt in user_preferences.property_types]:
            matches.append(f"Property type: {property_type}")
    
    # Check bedrooms
    if user_preferences.min_bedrooms:
        property_bedrooms = None
        if hasattr(property_item, 'details') and property_item.details:
            property_bedrooms = getattr(property_item.details, 'num_bedrooms', None)
        elif hasattr(property_item, 'bedrooms'):
            property_bedrooms = getattr(property_item, 'bedrooms', None)
        
        if property_bedrooms and property_bedrooms >= user_preferences.min_bedrooms:
            matches.append(f"Bedrooms: {property_bedrooms}")
    
    # Check location
    if user_preferences.location.preferred_cities and hasattr(property_item, 'address') and property_item.address:
        city = getattr(property_item.address, 'city', '').lower()
        if city in [c.lower() for c in user_preferences.location.preferred_cities]:
            matches.append(f"Location: {property_item.address.city}")
    
    return matches


def _identify_potential_concerns(property_item: Union[Listing, ListingSimple], user_preferences: UserPreferences) -> List[str]:
    """Identify potential concerns or mismatches"""
    concerns = []
    
    # Check price concerns
    price_str = getattr(property_item, 'list_price', None)
    if price_str and user_preferences.budget.max_price:
        try:
            price = Decimal(str(price_str))
            if price > user_preferences.budget.max_price:
                overage = float((price - user_preferences.budget.max_price) / user_preferences.budget.max_price * 100)
                concerns.append(f"Price is {overage:.0f}% above your maximum budget")
        except (ValueError, TypeError):
            pass
    
    # Check bedroom concerns
    if user_preferences.min_bedrooms:
        property_bedrooms = None
        if hasattr(property_item, 'details') and property_item.details:
            property_bedrooms = getattr(property_item.details, 'num_bedrooms', None)
        elif hasattr(property_item, 'bedrooms'):
            property_bedrooms = getattr(property_item, 'bedrooms', None)
        
        if property_bedrooms and property_bedrooms < user_preferences.min_bedrooms:
            concerns.append(f"Has fewer bedrooms than preferred ({property_bedrooms} vs {user_preferences.min_bedrooms})")
    
    return concerns


def _diversify_recommendations(
    recommendations: List[PropertyRecommendation],
    max_results: int
) -> List[PropertyRecommendation]:
    """Diversify recommendations by property type and price range"""
    if len(recommendations) <= max_results:
        return recommendations
    
    # Group by property type
    by_type = {}
    for rec in recommendations:
        prop_type = rec.property.property_type or 'unknown'
        if prop_type not in by_type:
            by_type[prop_type] = []
        by_type[prop_type].append(rec)
    
    # Select diverse recommendations
    diversified = []
    type_keys = list(by_type.keys())
    type_index = 0
    
    while len(diversified) < max_results and any(by_type.values()):
        current_type = type_keys[type_index % len(type_keys)]
        
        if by_type[current_type]:
            diversified.append(by_type[current_type].pop(0))
        
        type_index += 1
    
    return diversified


def _create_property_summary(property_item: Union[Listing, ListingSimple]) -> str:
    """Create a summary of property for AI explanation"""
    summary_parts = []
    
    if hasattr(property_item, 'property_type') and property_item.property_type:
        summary_parts.append(f"Type: {property_item.property_type}")
    
    if hasattr(property_item, 'bedrooms') and property_item.bedrooms:
        summary_parts.append(f"Bedrooms: {property_item.bedrooms}")
    
    if hasattr(property_item, 'bathrooms') and property_item.bathrooms:
        summary_parts.append(f"Bathrooms: {property_item.bathrooms}")
    
    if hasattr(property_item, 'listing_price') and property_item.listing_price:
        summary_parts.append(f"Price: ${property_item.listing_price:,}")
    
    if hasattr(property_item, 'address') and property_item.address:
        city = getattr(property_item.address, 'city', '')
        if city:
            summary_parts.append(f"Location: {city}")
    
    return ", ".join(summary_parts)


def _create_preferences_summary(user_preferences: UserPreferences) -> str:
    """Create a summary of user preferences for AI explanation"""
    summary_parts = []
    
    if user_preferences.property_types:
        summary_parts.append(f"Preferred types: {', '.join(user_preferences.property_types)}")
    
    if user_preferences.min_bedrooms:
        summary_parts.append(f"Min bedrooms: {user_preferences.min_bedrooms}")
    
    if user_preferences.budget.max_price:
        summary_parts.append(f"Max budget: ${user_preferences.budget.max_price:,}")
    
    if user_preferences.location.preferred_cities:
        summary_parts.append(f"Preferred locations: {', '.join(user_preferences.location.preferred_cities[:3])}")
    
    if user_preferences.lifestyle:
        summary_parts.append(f"Lifestyle: {user_preferences.lifestyle.value}")
    
    return ", ".join(summary_parts)
