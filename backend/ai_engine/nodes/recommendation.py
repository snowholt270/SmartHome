"""
Recommendation node for the SmartHome AI Engine LangGraph workflow.

This module provides simple node functions for generating personalized property
recommendations using the existing AI-powered tools following Kaggle best practices.

Author: Nariman Jafari
Date: September 14, 2025
"""

import logging
from typing import Dict, List, Optional, Any

from graphs.state import (
    ConversationState,
    add_processing_step,
    add_workflow_node,
    set_error,
)
from tools import (
    generate_recommendations,
    analyze_user_behavior,
    calculate_property_score,
    fetch_user_preferences,
    get_user_profile,
)

# Configure logging
logger = logging.getLogger(__name__)


async def generate_recommendations_node(state: ConversationState) -> ConversationState:
    """
    Generate personalized property recommendations based on user preferences and search results.

    This is a simple node function that takes search results and user data
    to create personalized recommendations using our AI-powered tools.

    Args:
        state: Current conversation state with properties and user data

    Returns:
        Updated state with recommendations populated
    """
    try:
        properties = state.get("properties", [])
        user_id = state.get("user_id")
        search_params = state.get("search_params", {})

        logger.info(f"Generating recommendations for {len(properties)} properties")

        if not properties:
            logger.info("No properties available for recommendations")
            state["recommendations"] = []
            state["processing_steps"].append(
                "ℹ️ No properties available for recommendations"
            )
            return state

        # Get user preferences and profile data
        user_preferences = await _get_user_preferences(user_id)
        user_profile = await _get_user_profile_data(user_id)

        # Analyze user behavior if we have a user ID
        behavior_analysis = {}
        if user_id:
            behavior_analysis = await _analyze_user_behavior(user_id)

        # Generate recommendations using our AI tool
        recommendations = await _generate_ai_recommendations(
            properties, user_preferences, search_params, behavior_analysis
        )

        # Score and rank each property
        scored_recommendations = await _score_and_rank_properties(
            recommendations, user_preferences, user_profile, behavior_analysis
        )

        # Enhance recommendations with explanations
        enhanced_recommendations = await _enhance_recommendations_with_explanations(
            scored_recommendations, user_preferences, search_params
        )

        # Store results
        state["recommendations"] = enhanced_recommendations

        # Log success
        rec_count = len(enhanced_recommendations)
        state["processing_steps"].append(
            f"✅ Generated {rec_count} personalized recommendations"
        )
        logger.info(f"Generated {rec_count} recommendations successfully")

        return state

    except Exception as e:
        error_msg = f"Error generating recommendations: {str(e)}"
        logger.error(error_msg, exc_info=True)
        state["error"] = error_msg
        state["processing_steps"].append("❌ Recommendation generation failed")
        return state


async def _get_user_preferences(user_id: Optional[str]) -> Dict[str, Any]:
    """Fetch user preferences using the database tool."""

    if not user_id:
        return {}

    try:
        logger.info(f"Fetching preferences for user: {user_id}")
        result = await fetch_user_preferences.ainvoke({"user_id": user_id})

        if isinstance(result, str):
            import json

            try:
                return json.loads(result)
            except json.JSONDecodeError:
                logger.warning("User preferences result was not valid JSON")
                return {}
        elif isinstance(result, dict):
            return result
        else:
            return {}

    except Exception as e:
        logger.error(f"Error fetching user preferences: {str(e)}")
        return {}


async def _get_user_profile_data(user_id: Optional[str]) -> Dict[str, Any]:
    """Fetch user profile data using the database tool."""

    if not user_id:
        return {}

    try:
        logger.info(f"Fetching profile for user: {user_id}")
        result = await get_user_profile.ainvoke({"user_id": user_id})

        if isinstance(result, str):
            import json

            try:
                return json.loads(result)
            except json.JSONDecodeError:
                logger.warning("User profile result was not valid JSON")
                return {}
        elif isinstance(result, dict):
            return result
        else:
            return {}

    except Exception as e:
        logger.error(f"Error fetching user profile: {str(e)}")
        return {}


async def _analyze_user_behavior(user_id: str) -> Dict[str, Any]:
    """Analyze user behavior patterns using the recommendation tool."""

    try:
        logger.info(f"Analyzing behavior for user: {user_id}")
        result = await analyze_user_behavior.ainvoke({"user_id": user_id})

        if isinstance(result, str):
            import json

            try:
                return json.loads(result)
            except json.JSONDecodeError:
                logger.warning("User behavior analysis result was not valid JSON")
                return {}
        elif isinstance(result, dict):
            return result
        else:
            return {}

    except Exception as e:
        logger.error(f"Error analyzing user behavior: {str(e)}")
        return {}


async def _generate_ai_recommendations(
    properties: List[Dict[str, Any]],
    user_preferences: Dict[str, Any],
    search_params: Dict[str, Any],
    behavior_analysis: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Generate AI-powered recommendations using our recommendation tool."""

    try:
        # Prepare recommendation parameters
        tool_params = {
            "properties": properties,
            "user_preferences": user_preferences,
            "search_criteria": search_params,
            "max_recommendations": 10,
        }

        # Add behavior insights if available
        if behavior_analysis:
            tool_params["behavior_analysis"] = behavior_analysis

        logger.info(f"Generating AI recommendations with {len(properties)} properties")

        # Execute the recommendation generation
        result = await generate_recommendations.ainvoke(tool_params)

        # Parse the result
        if isinstance(result, str):
            import json

            try:
                parsed_result = json.loads(result)
                if (
                    isinstance(parsed_result, dict)
                    and "recommendations" in parsed_result
                ):
                    return parsed_result["recommendations"]
                elif isinstance(parsed_result, list):
                    return parsed_result
                else:
                    logger.warning(
                        f"Unexpected recommendation result format: {type(parsed_result)}"
                    )
                    return properties  # Fall back to original properties
            except json.JSONDecodeError:
                logger.warning("Recommendation result was not valid JSON")
                return properties
        elif isinstance(result, list):
            return result
        elif isinstance(result, dict):
            return result.get("recommendations", properties)
        else:
            logger.warning(f"Unexpected recommendation result type: {type(result)}")
            return properties

    except Exception as e:
        logger.error(f"Error in AI recommendation generation: {str(e)}")
        return properties  # Fall back to original properties


async def _score_and_rank_properties(
    recommendations: List[Dict[str, Any]],
    user_preferences: Dict[str, Any],
    user_profile: Dict[str, Any],
    behavior_analysis: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Score and rank properties using the property scoring tool."""

    try:
        scored_recommendations = []

        for property_data in recommendations:
            try:
                # Calculate property score
                score_params = {
                    "property": property_data,
                    "user_preferences": user_preferences,
                    "user_profile": user_profile,
                }

                if behavior_analysis:
                    score_params["behavior_patterns"] = behavior_analysis

                score_result = await calculate_property_score.ainvoke(score_params)

                # Parse score result
                property_score = 0.0
                score_details = {}

                if isinstance(score_result, str):
                    import json

                    try:
                        parsed_score = json.loads(score_result)
                        if isinstance(parsed_score, dict):
                            property_score = parsed_score.get("total_score", 0.0)
                            score_details = parsed_score.get("score_breakdown", {})
                        elif isinstance(parsed_score, (int, float)):
                            property_score = float(parsed_score)
                    except json.JSONDecodeError:
                        logger.warning("Property score result was not valid JSON")
                elif isinstance(score_result, dict):
                    property_score = score_result.get("total_score", 0.0)
                    score_details = score_result.get("score_breakdown", {})
                elif isinstance(score_result, (int, float)):
                    property_score = float(score_result)

                # Add score to property data
                property_copy = property_data.copy()
                property_copy["recommendation_score"] = property_score
                property_copy["score_details"] = score_details

                scored_recommendations.append(property_copy)

            except Exception as e:
                logger.warning(
                    f"Error scoring property {property_data.get('id', 'unknown')}: {str(e)}"
                )
                # Add property without score
                property_copy = property_data.copy()
                property_copy["recommendation_score"] = 0.0
                scored_recommendations.append(property_copy)

        # Sort by recommendation score (highest first)
        scored_recommendations.sort(
            key=lambda x: x.get("recommendation_score", 0.0), reverse=True
        )

        logger.info(f"Scored and ranked {len(scored_recommendations)} properties")
        return scored_recommendations

    except Exception as e:
        logger.error(f"Error in property scoring: {str(e)}")
        return recommendations  # Fall back to unscored recommendations


async def _enhance_recommendations_with_explanations(
    scored_recommendations: List[Dict[str, Any]],
    user_preferences: Dict[str, Any],
    search_params: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Enhance recommendations with explanations of why they were recommended."""

    try:
        enhanced_recommendations = []

        for i, property_data in enumerate(scored_recommendations):
            property_copy = property_data.copy()

            # Generate explanation based on score details and user preferences
            explanation = _generate_recommendation_explanation(
                property_data, user_preferences, search_params, i + 1
            )

            property_copy["recommendation_explanation"] = explanation
            property_copy["recommendation_rank"] = i + 1

            # Add match highlights
            highlights = _generate_match_highlights(
                property_data, user_preferences, search_params
            )
            property_copy["match_highlights"] = highlights

            enhanced_recommendations.append(property_copy)

        logger.info(
            f"Enhanced {len(enhanced_recommendations)} recommendations with explanations"
        )
        return enhanced_recommendations

    except Exception as e:
        logger.error(f"Error enhancing recommendations: {str(e)}")
        return scored_recommendations


def _generate_recommendation_explanation(
    property_data: Dict[str, Any],
    user_preferences: Dict[str, Any],
    search_params: Dict[str, Any],
    rank: int,
) -> str:
    """Generate a human-readable explanation for why this property was recommended."""

    try:
        explanations = []
        score = property_data.get("recommendation_score", 0.0)
        score_details = property_data.get("score_details", {})

        # Overall ranking explanation
        if rank == 1:
            explanations.append("🏆 **Top recommendation** based on your preferences")
        elif rank <= 3:
            explanations.append(
                f"🎯 **#{rank} recommendation** - excellent match for your needs"
            )
        else:
            explanations.append(
                f"📍 **#{rank} recommendation** - good match for your criteria"
            )

        # Price explanation
        property_price = property_data.get("price") or property_data.get("list_price")
        if property_price and search_params.get("max_price"):
            if property_price <= search_params["max_price"] * 0.9:
                explanations.append("💰 Well within your budget range")
            elif property_price <= search_params["max_price"]:
                explanations.append("💵 At the top of your budget range")

        # Location explanation
        if score_details.get("location_score", 0) > 0.8:
            explanations.append("📍 Excellent location match for your preferences")
        elif score_details.get("location_score", 0) > 0.6:
            explanations.append("🗺️ Good location alignment with your criteria")

        # Features explanation
        bedrooms = property_data.get("bedrooms")
        if bedrooms and search_params.get("min_bedrooms"):
            if bedrooms >= search_params["min_bedrooms"]:
                explanations.append(f"🛏️ Has {bedrooms} bedrooms as requested")

        # Property type explanation
        prop_type = property_data.get("property_type") or property_data.get("type")
        if prop_type and search_params.get("property_type"):
            if prop_type.lower() == search_params["property_type"].lower():
                explanations.append(f"🏠 {prop_type} property type as preferred")

        # Special features
        if property_data.get("has_pool") and search_params.get("has_pool"):
            explanations.append("🏊 Features swimming pool as requested")

        # Behavior-based explanation
        if score_details.get("behavior_score", 0) > 0.7:
            explanations.append("📊 Matches your browsing patterns and interests")

        # Score-based explanation
        if score >= 0.9:
            explanations.append("⭐ Exceptional match - highly recommended!")
        elif score >= 0.8:
            explanations.append("🌟 Very strong match for your needs")
        elif score >= 0.7:
            explanations.append("✨ Good match with your preferences")

        return (
            " • ".join(explanations)
            if explanations
            else "Recommended based on your search criteria"
        )

    except Exception as e:
        logger.warning(f"Error generating explanation: {str(e)}")
        return "Recommended based on your search criteria"


def _generate_match_highlights(
    property_data: Dict[str, Any],
    user_preferences: Dict[str, Any],
    search_params: Dict[str, Any],
) -> List[str]:
    """Generate list of key matching features to highlight."""

    try:
        highlights = []

        # Price highlight
        property_price = property_data.get("price") or property_data.get("list_price")
        if property_price:
            highlights.append(f"${property_price:,}")

        # Bedrooms/Bathrooms highlight
        bedrooms = property_data.get("bedrooms")
        bathrooms = property_data.get("bathrooms")
        if bedrooms or bathrooms:
            bed_bath = []
            if bedrooms:
                bed_bath.append(f"{bedrooms} bed")
            if bathrooms:
                bed_bath.append(f"{bathrooms} bath")
            highlights.append(" / ".join(bed_bath))

        # Square footage highlight
        sqft = property_data.get("sqft") or property_data.get("square_feet")
        if sqft:
            highlights.append(f"{sqft:,} sqft")

        # Property type highlight
        prop_type = property_data.get("property_type") or property_data.get("type")
        if prop_type:
            highlights.append(prop_type)

        # Location highlight
        location_parts = []
        if property_data.get("neighborhood"):
            location_parts.append(property_data["neighborhood"])
        if property_data.get("city"):
            location_parts.append(property_data["city"])
        if location_parts:
            highlights.append(" • ".join(location_parts))

        # Special features
        features = []
        if property_data.get("has_pool"):
            features.append("Pool")
        if property_data.get("has_garage"):
            features.append("Garage")
        if property_data.get("has_garden"):
            features.append("Garden")
        if features:
            highlights.append(" • ".join(features))

        return highlights[:5]  # Limit to top 5 highlights

    except Exception as e:
        logger.warning(f"Error generating highlights: {str(e)}")
        return []


async def personalized_ranking_node(state: ConversationState) -> ConversationState:
    """
    Apply personalized ranking to recommendations based on advanced user modeling.

    This node performs additional ranking refinements using machine learning
    techniques or advanced heuristics for better personalization.

    Args:
        state: Current conversation state with recommendations

    Returns:
        Updated state with re-ranked recommendations
    """
    try:
        recommendations = state.get("recommendations", [])
        if not recommendations:
            logger.info("No recommendations to re-rank")
            return state

        user_id = state.get("user_id")
        search_params = state.get("search_params", {})
        context = state.get("context", {})

        logger.info(
            f"Applying personalized ranking to {len(recommendations)} recommendations"
        )

        # Apply additional ranking factors
        re_ranked = await _apply_advanced_ranking(
            recommendations, user_id, search_params, context
        )

        # Apply diversity ensuring we don't show too similar properties
        diversified = _ensure_recommendation_diversity(re_ranked)

        # Apply contextual adjustments (time of day, urgency, etc.)
        contextualized = _apply_contextual_adjustments(diversified, context)

        state["recommendations"] = contextualized

        state["processing_steps"].append(
            f"✅ Applied personalized ranking to recommendations"
        )
        logger.info("Personalized ranking completed successfully")

        return state

    except Exception as e:
        error_msg = f"Error in personalized ranking: {str(e)}"
        logger.error(error_msg, exc_info=True)
        state["processing_steps"].append("⚠️ Personalized ranking encountered issues")
        return state


async def _apply_advanced_ranking(
    recommendations: List[Dict[str, Any]],
    user_id: Optional[str],
    search_params: Dict[str, Any],
    context: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Apply advanced ranking algorithms to recommendations."""

    try:
        # Apply urgency-based ranking
        if context.get("urgency") == "urgent":
            # Boost recently listed properties for urgent searches
            for rec in recommendations:
                if rec.get("days_on_market", 0) <= 7:
                    current_score = rec.get("recommendation_score", 0.0)
                    rec["recommendation_score"] = min(1.0, current_score + 0.1)

        # Apply time-based ranking (favor recently updated)
        current_time_penalty = 0.0
        for rec in recommendations:
            days_on_market = rec.get("days_on_market", 0)
            if days_on_market > 30:
                current_score = rec.get("recommendation_score", 0.0)
                penalty = min(0.1, (days_on_market - 30) * 0.001)
                rec["recommendation_score"] = max(0.0, current_score - penalty)

        # Apply location preference weighting
        if search_params.get("city"):
            preferred_city = search_params["city"].lower()
            for rec in recommendations:
                rec_city = rec.get("city", "").lower()
                if rec_city == preferred_city:
                    current_score = rec.get("recommendation_score", 0.0)
                    rec["recommendation_score"] = min(1.0, current_score + 0.05)

        # Re-sort by updated scores
        recommendations.sort(
            key=lambda x: x.get("recommendation_score", 0.0), reverse=True
        )

        return recommendations

    except Exception as e:
        logger.error(f"Error in advanced ranking: {str(e)}")
        return recommendations


def _ensure_recommendation_diversity(
    recommendations: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Ensure diversity in recommendations to avoid showing too similar properties."""

    try:
        if len(recommendations) <= 3:
            return recommendations  # Too few to need diversity

        diversified = []
        seen_combinations = set()

        for rec in recommendations:
            # Create a diversity key based on key characteristics
            price_bracket = _get_price_bracket(
                rec.get("price") or rec.get("list_price", 0)
            )
            bedrooms = rec.get("bedrooms", 0)
            prop_type = rec.get("property_type", "").lower()
            neighborhood = rec.get("neighborhood", "").lower()

            diversity_key = f"{price_bracket}_{bedrooms}_{prop_type}_{neighborhood}"

            # Allow some duplication but limit it
            count = sum(1 for key in seen_combinations if key == diversity_key)
            if count < 2:  # Allow max 2 similar properties
                diversified.append(rec)
                seen_combinations.add(diversity_key)
            elif len(diversified) < 5:  # Always keep top 5 regardless
                diversified.append(rec)
                seen_combinations.add(diversity_key)

        logger.info(
            f"Applied diversity filtering: {len(recommendations)} -> {len(diversified)}"
        )
        return diversified

    except Exception as e:
        logger.error(f"Error in diversity filtering: {str(e)}")
        return recommendations


def _get_price_bracket(price: float) -> str:
    """Get price bracket for diversity grouping."""

    if price <= 200000:
        return "budget"
    elif price <= 400000:
        return "mid"
    elif price <= 600000:
        return "high"
    else:
        return "luxury"


def _apply_contextual_adjustments(
    recommendations: List[Dict[str, Any]], context: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Apply contextual adjustments based on conversation context."""

    try:
        # Apply politeness-based adjustments
        if context.get("politeness") == "very_polite":
            # Add more detailed explanations for polite users
            for rec in recommendations:
                current_explanation = rec.get("recommendation_explanation", "")
                if current_explanation and not current_explanation.startswith(
                    "Thank you"
                ):
                    rec["recommendation_explanation"] = (
                        f"Thank you for your patience! {current_explanation}"
                    )

        # Apply session-based adjustments
        if context.get("has_session"):
            # Add continuity messaging for returning users
            for i, rec in enumerate(recommendations[:3]):  # Top 3 only
                current_explanation = rec.get("recommendation_explanation", "")
                if i == 0:
                    rec["recommendation_explanation"] = (
                        f"Based on our conversation: {current_explanation}"
                    )

        return recommendations

    except Exception as e:
        logger.error(f"Error in contextual adjustments: {str(e)}")
        return recommendations
