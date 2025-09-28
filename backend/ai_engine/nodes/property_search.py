"""
Property search node for the SmartHome AI Engine LangGraph workflow.

This module provides simple node functions for executing property searches
using the existing LangChain tools following Kaggle best practices.

Author: Nariman Jafari
Date: September 14, 2025
"""

import logging
import re
from typing import Dict, List, Optional, Any, Set

from graphs.state import (
    ConversationState,
    add_processing_step,
    add_workflow_node,
    set_error,
)
from tools import (
    search_properties,
    get_property_details,
    search_properties_by_location,
    get_property_market_summary,
    calculate_affordability,
)

# Configure logging
logger = logging.getLogger(__name__)


DATASET_PROPERTY_TYPES: List[str] = [
    "Detached",
    "Semi-Detached",
    "Townhouse",
    "Condo Apt",
    "Condo Townhouse",
]
"""Ordered list of canonical property types available in the dataset."""


def _sanitize_property_alias(value: str) -> str:
    """Normalize property type aliases for lookups."""
    normalized = value.lower()
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


_PROPERTY_TYPE_ALIAS_CONFIG: Dict[str, List[str]] = {
    "Detached": [
        "detached",
        "detached home",
        "detached house",
        "detached property",
        "detached homes",
        "detached houses",
        "single family",
        "single family home",
        "single family house",
        "single-family",
        "single-family home",
        "single-family house",
        "single family homes",
        "single family houses",
        "standalone house",
        "stand alone house",
        "freehold",
        "house",
    ],
    "Semi-Detached": [
        "semi detached",
        "semi-detached",
        "semi detached house",
        "semi detached home",
        "semi detached houses",
        "semi detached homes",
        "semi",
        "half duplex",
        "duplex",
        "linked house",
        "linked home",
        "house",
    ],
    "Townhouse": [
        "townhouse",
        "townhouses",
        "town home",
        "townhome",
        "townhomes",
        "town house",
        "town houses",
        "row house",
        "rowhouse",
        "row home",
        "rowhome",
        "freehold townhouse",
        "end unit townhouse",
    ],
    "Condo Apt": [
        "condo apt",
        "condo apartment",
        "apartment",
        "apartments",
        "apartment condo",
        "condo",
        "condos",
        "condominium",
        "loft",
        "flat",
        "high-rise",
        "highrise",
    ],
    "Condo Townhouse": [
        "condo townhouse",
        "condo townhome",
        "condo townhouses",
        "condo townhomes",
        "stacked townhouse",
        "stacked townhome",
        "stacked town house",
        "stacked town home",
        "stacked condo",
        "urban townhouse",
    ],
}


_PROPERTY_TYPE_ALIAS_MAP: Dict[str, Set[str]] = {}
for canonical, aliases in _PROPERTY_TYPE_ALIAS_CONFIG.items():
    for alias in aliases:
        normalized_alias = _sanitize_property_alias(alias)
        if not normalized_alias:
            continue
        _PROPERTY_TYPE_ALIAS_MAP.setdefault(normalized_alias, set()).add(canonical)


_CANONICAL_NORMALIZED_MAP: Dict[str, str] = {
    _sanitize_property_alias(canonical): canonical
    for canonical in DATASET_PROPERTY_TYPES
}


def _split_property_type_terms(raw_value: Any) -> List[str]:
    """Split raw property type input into comparable terms."""
    if raw_value is None:
        return []
    if isinstance(raw_value, str):
        parts = re.split(r",|/|\band\b|\|", raw_value, flags=re.IGNORECASE)
        cleaned = [part.strip() for part in parts if part and part.strip()]
        return cleaned if cleaned else [raw_value.strip()]
    if isinstance(raw_value, (list, tuple, set)):
        terms: List[str] = []
        for item in raw_value:
            terms.extend(_split_property_type_terms(item))
        return terms
    return [str(raw_value)]


def _normalize_property_types(raw_value: Any) -> List[str]:
    """Map free-form property types to dataset canonical types."""
    normalized_matches: Set[str] = set()
    for term in _split_property_type_terms(raw_value):
        sanitized = _sanitize_property_alias(term)
        if not sanitized:
            continue

        # Direct canonical match (e.g., "Condo Apt")
        canonical = _CANONICAL_NORMALIZED_MAP.get(sanitized)
        if canonical:
            normalized_matches.add(canonical)

        # Alias-based match
        alias_matches = _PROPERTY_TYPE_ALIAS_MAP.get(sanitized)
        if alias_matches:
            normalized_matches.update(alias_matches)
            continue

        # Partial alias containment fallback (handles phrases like "detached home")
        for alias, canonical_set in _PROPERTY_TYPE_ALIAS_MAP.items():
            if alias in sanitized:
                normalized_matches.update(canonical_set)

    return [ptype for ptype in DATASET_PROPERTY_TYPES if ptype in normalized_matches]


def _parse_property_text_response(text_response: str) -> List[Dict[str, Any]]:
    """
    Parse the formatted text response from property tools into structured data.
    
    This fixes the architectural issue where tools return markdown text
    but the workflow expects JSON data.
    """
    try:
        properties = []
        
        # Check if no properties found (match standalone zero results only)
        if (
            "No properties found" in text_response
            or re.search(r"\b0 results\b", text_response, re.IGNORECASE)
        ):
            return []
        
        # Extract individual property blocks
        # Look for pattern: **1.** 🏠 **PropertyType** - MLS #...
        property_blocks = re.findall(
            r'\*\*(\d+)\.\*\*\s*(.*?)(?=\*\*\d+\.\*\*|\Z)',
            text_response,
            re.DOTALL
        )
        
        for property_num, property_text in property_blocks:
            try:
                property_data = _extract_property_data(property_text)
                if property_data:
                    properties.append(property_data)
            except Exception as e:
                logger.warning(f"Error parsing property {property_num}: {e}")
                continue
        
        logger.info(f"Parsed {len(properties)} properties from text response")
        return properties
        
    except Exception as e:
        logger.error(f"Error parsing property text response: {e}")
        return []


def _extract_property_data(property_text: str) -> Optional[Dict[str, Any]]:
    """Extract structured data from individual property text block."""
    try:
        property_data = {}
        
        # Extract MLS number
        mls_match = re.search(r'MLS #([A-Z0-9-]+)', property_text)
        if mls_match:
            property_data['mls_number'] = mls_match.group(1)
        
        # Extract price
        price_match = re.search(r'\$([0-9,]+)', property_text)
        if price_match:
            price_str = price_match.group(1).replace(',', '')
            property_data['list_price'] = float(price_str)
        
        # Extract property type
        type_match = re.search(r'🏠 \*\*([^*]+)\*\*', property_text)
        if type_match:
            property_data['property_type'] = type_match.group(1)
        
        # Extract location
        location_match = re.search(r'📍 \*\*Location:\*\* ([^\n]+)', property_text)
        if location_match:
            location = location_match.group(1)
            property_data['address'] = {'full_address': location}
        
        # Extract details (bedrooms, bathrooms, sqft)
        details_match = re.search(r'🏡 \*\*Details:\*\* ([^\n]+)', property_text)
        if details_match:
            details_text = details_match.group(1)
            property_data['details'] = _parse_property_details(details_text)
        
        # Only return if we have essential data
        if property_data.get('mls_number') and property_data.get('list_price'):
            return property_data
        else:
            return None
            
    except Exception as e:
        logger.warning(f"Error extracting property data: {e}")
        return None


def _parse_property_details(details_text: str) -> Dict[str, Any]:
    """Parse property details from text like '3 bed | 2 bath | 1500 sqft'."""
    details = {}
    
    # Extract bedrooms
    bed_match = re.search(r'(\d+)\s*bed', details_text)
    if bed_match:
        details['num_bedrooms'] = int(bed_match.group(1))
    
    # Extract bathrooms
    bath_match = re.search(r'(\d+(?:\.\d+)?)\s*bath', details_text)
    if bath_match:
        details['num_bathrooms'] = float(bath_match.group(1))
    
    # Extract square footage
    sqft_match = re.search(r'(\d+)\s*sqft', details_text)
    if sqft_match:
        details['sqft'] = int(sqft_match.group(1))
    
    return details


async def search_properties_node(state: ConversationState) -> ConversationState:
    """
    Execute property search based on parsed intent and parameters.

    This is a simple node function that takes parsed search parameters
    and executes the appropriate property search using our tools.

    Args:
        state: Current conversation state with intent and search_params

    Returns:
        Updated state with properties populated
    """
    try:
        intent = state.get("intent")
        search_params = state.get("search_params", {})

        logger.info(
            f"Executing property search - Intent: {intent}, Params: {search_params}"
        )

        if not intent:
            state["error"] = "No intent found for property search"
            state["processing_steps"].append("❌ Property search failed - no intent")
            return state

        properties = []

        # Route to appropriate search function based on intent
        if (
            intent == "search"
            or intent == "find"
            or intent == "show"
            or intent == "list"
        ):
            properties = await _execute_property_search(search_params)

        elif intent == "details":
            property_detail = await _execute_property_details(search_params)
            if property_detail:
                properties = [property_detail]

        elif intent == "market":
            market_summary = await _execute_market_summary(search_params)
            if market_summary:
                # Store market data in context instead of properties
                context = state.get("context", {})
                context["market_summary"] = market_summary
                state["context"] = context

        elif intent == "affordability":
            affordability_result = await _execute_affordability_check(search_params)
            if affordability_result:
                # Store affordability data in context
                context = state.get("context", {})
                context["affordability"] = affordability_result
                state["context"] = context

        else:
            logger.warning(f"Unknown intent for property search: {intent}")
            state["processing_steps"].append(f"⚠️ Unknown search intent: {intent}")

        # Store results
        state["properties"] = properties

        # Log success
        result_count = len(properties) if properties else 0
        state["processing_steps"].append(
            f"✅ Property search completed - Found {result_count} results"
        )
        logger.info(
            f"Property search completed - Intent: {intent}, Results: {result_count}"
        )

        return state

    except Exception as e:
        error_msg = f"Error in property search: {str(e)}"
        logger.error(error_msg, exc_info=True)
        state["error"] = error_msg
        state["processing_steps"].append("❌ Property search failed")
        return state


async def _execute_property_search(
    search_params: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Execute general property search using search_properties tool."""

    try:
        # Map our search params to tool parameters
        tool_params = {}

        # Normalize property type filters to match dataset values
        property_type_input = (
            search_params.get("property_types")
            or search_params.get("property_type")
        )
        normalized_property_types = _normalize_property_types(property_type_input)

        if property_type_input:
            logger.info(
                "Resolved property type filters | raw=%s normalized=%s",
                property_type_input,
                normalized_property_types,
            )

        # Basic search parameters
        if search_params.get("city"):
            tool_params["city"] = search_params["city"]
        if search_params.get("state"):
            tool_params["state"] = search_params["state"]
        if search_params.get("min_price"):
            tool_params["min_price"] = float(search_params["min_price"])
        if search_params.get("max_price"):
            tool_params["max_price"] = float(search_params["max_price"])
        if search_params.get("min_bedrooms"):
            tool_params["min_bedrooms"] = int(search_params["min_bedrooms"])
        if search_params.get("max_bedrooms"):
            tool_params["max_bedrooms"] = int(search_params["max_bedrooms"])
        if search_params.get("min_bathrooms"):
            tool_params["min_bathrooms"] = float(search_params["min_bathrooms"])
        if search_params.get("max_bathrooms"):
            tool_params["max_bathrooms"] = float(search_params["max_bathrooms"])
        if normalized_property_types:
            tool_params["property_types"] = normalized_property_types
            search_params["property_types"] = normalized_property_types
            if len(normalized_property_types) == 1:
                single_type = normalized_property_types[0]
                tool_params.setdefault("property_type", single_type)
                search_params["property_type"] = single_type
        elif search_params.get("property_type"):
            tool_params["property_type"] = search_params["property_type"]
        if search_params.get("min_sqft"):
            tool_params["min_sqft"] = int(search_params["min_sqft"])
        if search_params.get("max_sqft"):
            tool_params["max_sqft"] = int(search_params["max_sqft"])
        if search_params.get("neighborhood"):
            tool_params["neighborhood"] = search_params["neighborhood"]
        if search_params.get("zip_code"):
            tool_params["zip_code"] = search_params["zip_code"]
        if search_params.get("has_pool") is not None:
            tool_params["has_pool"] = bool(search_params["has_pool"])

        logger.info(f"Calling search_properties with params: {tool_params}")

        # Execute the search
        result = await search_properties.ainvoke(tool_params)

        # Parse the result - NEW: Handle text responses from tools
        if isinstance(result, str):
            # First try JSON parsing for backward compatibility
            import json
            try:
                parsed_result = json.loads(result)
                if isinstance(parsed_result, dict) and "properties" in parsed_result:
                    return parsed_result["properties"]
                elif isinstance(parsed_result, list):
                    return parsed_result
                else:
                    logger.warning(f"Unexpected JSON result format: {type(parsed_result)}")
                    return []
            except json.JSONDecodeError:
                # NEW: Parse formatted text response from tools
                logger.info("Tool returned formatted text, parsing as text response")
                return _parse_property_text_response(result)
        elif isinstance(result, list):
            return result
        elif isinstance(result, dict):
            return result.get("properties", [])
        else:
            logger.warning(f"Unexpected result type: {type(result)}")
            return []

    except Exception as e:
        logger.error(f"Error in property search execution: {str(e)}")
        return []


async def _execute_property_details(
    search_params: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Execute property details lookup using get_property_details tool."""

    try:
        property_id = search_params.get("property_id")
        if not property_id:
            logger.warning("No property_id provided for details lookup")
            return None

        logger.info(f"Getting property details for ID: {property_id}")

        # Execute the details lookup
        result = await get_property_details.ainvoke({"property_id": property_id})

        # Parse the result
        if isinstance(result, str):
            import json

            try:
                parsed_result = json.loads(result)
                return parsed_result
            except json.JSONDecodeError:
                logger.warning("Property details result was not valid JSON")
                return None
        elif isinstance(result, dict):
            return result
        else:
            logger.warning(f"Unexpected details result type: {type(result)}")
            return None

    except Exception as e:
        logger.error(f"Error in property details execution: {str(e)}")
        return None


async def _execute_market_summary(
    search_params: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Execute market summary using get_property_market_summary tool."""

    try:
        # Extract location parameters for market summary
        tool_params = {}
        if search_params.get("city"):
            tool_params["city"] = search_params["city"]
        if search_params.get("state"):
            tool_params["state"] = search_params["state"]
        if search_params.get("zip_code"):
            tool_params["zip_code"] = search_params["zip_code"]

        logger.info(f"Getting market summary with params: {tool_params}")

        # Execute the market summary
        result = await get_property_market_summary.ainvoke(tool_params)

        # Parse the result
        if isinstance(result, str):
            import json

            try:
                parsed_result = json.loads(result)
                return parsed_result
            except json.JSONDecodeError:
                logger.warning("Market summary result was not valid JSON")
                return None
        elif isinstance(result, dict):
            return result
        else:
            logger.warning(f"Unexpected market summary result type: {type(result)}")
            return None

    except Exception as e:
        logger.error(f"Error in market summary execution: {str(e)}")
        return None


async def _execute_affordability_check(
    search_params: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Execute affordability calculation using calculate_affordability tool."""

    try:
        # Extract affordability parameters
        tool_params = {}

        if search_params.get("annual_income"):
            tool_params["annual_income"] = float(search_params["annual_income"])
        else:
            logger.warning("No annual_income provided for affordability check")
            return None

        if search_params.get("property_price"):
            tool_params["property_price"] = float(search_params["property_price"])
        elif search_params.get("max_price"):
            tool_params["property_price"] = float(search_params["max_price"])
        else:
            # Use a default property price for calculation
            tool_params["property_price"] = 300000.0

        if search_params.get("down_payment"):
            tool_params["down_payment"] = float(search_params["down_payment"])

        if search_params.get("interest_rate"):
            tool_params["interest_rate"] = float(search_params["interest_rate"])

        if search_params.get("loan_term"):
            tool_params["loan_term"] = int(search_params["loan_term"])

        logger.info(f"Calculating affordability with params: {tool_params}")

        # Execute the affordability calculation
        result = await calculate_affordability.ainvoke(tool_params)

        # Parse the result
        if isinstance(result, str):
            import json

            try:
                parsed_result = json.loads(result)
                return parsed_result
            except json.JSONDecodeError:
                logger.warning("Affordability result was not valid JSON")
                return None
        elif isinstance(result, dict):
            return result
        else:
            logger.warning(f"Unexpected affordability result type: {type(result)}")
            return None

    except Exception as e:
        logger.error(f"Error in affordability calculation: {str(e)}")
        return None


async def location_based_search_node(state: ConversationState) -> ConversationState:
    """
    Execute location-based property search for complex geographic queries.

    This node is useful when users specify complex location criteria
    that require specialized location-based search.

    Args:
        state: Current conversation state with location parameters

    Returns:
        Updated state with location-based search results
    """
    try:
        search_params = state.get("search_params", {})

        # Check if this is a location-focused search
        if not any(
            key in search_params
            for key in ["city", "state", "zip_code", "neighborhood"]
        ):
            logger.info("No location parameters found, skipping location-based search")
            return state

        # Prepare location search parameters
        tool_params = {}
        if search_params.get("city"):
            tool_params["city"] = search_params["city"]
        if search_params.get("state"):
            tool_params["state"] = search_params["state"]
        if search_params.get("zip_code"):
            tool_params["zip_code"] = search_params["zip_code"]
        if search_params.get("radius_miles"):
            tool_params["radius_miles"] = float(search_params["radius_miles"])

        logger.info(f"Executing location-based search with params: {tool_params}")

        # Execute location-based search
        result = await search_properties_by_location.ainvoke(tool_params)

        # Parse and store results
        properties = []
        if isinstance(result, str):
            import json

            try:
                parsed_result = json.loads(result)
                if isinstance(parsed_result, dict) and "properties" in parsed_result:
                    properties = parsed_result["properties"]
                elif isinstance(parsed_result, list):
                    properties = parsed_result
            except json.JSONDecodeError:
                logger.warning("Location search result was not valid JSON")
        elif isinstance(result, list):
            properties = result
        elif isinstance(result, dict):
            properties = result.get("properties", [])

        # Merge with existing properties if any
        existing_properties = state.get("properties", [])
        if existing_properties:
            # Combine and deduplicate by ID
            all_properties = existing_properties + properties
            seen_ids = set()
            unique_properties = []
            for prop in all_properties:
                prop_id = prop.get("id") or prop.get("property_id")
                if prop_id and prop_id not in seen_ids:
                    seen_ids.add(prop_id)
                    unique_properties.append(prop)
                elif not prop_id:
                    unique_properties.append(prop)
            properties = unique_properties

        state["properties"] = properties

        result_count = len(properties)
        state["processing_steps"].append(
            f"✅ Location search completed - Found {result_count} results"
        )
        logger.info(f"Location-based search completed with {result_count} results")

        return state

    except Exception as e:
        error_msg = f"Error in location-based search: {str(e)}"
        logger.error(error_msg, exc_info=True)
        state["processing_steps"].append("⚠️ Location search encountered issues")
        return state


async def filter_and_sort_properties(state: ConversationState) -> ConversationState:
    """
    Filter and sort property search results based on user preferences.

    This node applies additional filtering and sorting logic that might
    not be handled by the basic search tools.

    Args:
        state: Current conversation state with properties

    Returns:
        Updated state with filtered and sorted properties
    """
    try:
        properties = state.get("properties", [])
        if not properties:
            logger.info("No properties to filter and sort")
            return state

        search_params = state.get("search_params", {})
        context = state.get("context", {})

        logger.info(f"Filtering and sorting {len(properties)} properties")

        # Apply additional filters
        filtered_properties = properties

        # Price filtering (if not already applied)
        if search_params.get("min_price") or search_params.get("max_price"):
            filtered_properties = _filter_by_price(
                filtered_properties,
                search_params.get("min_price"),
                search_params.get("max_price"),
            )

        # Feature filtering
        if search_params.get("has_pool"):
            filtered_properties = _filter_by_features(
                filtered_properties, {"has_pool": True}
            )

        # Apply sorting
        sort_criteria = _determine_sort_criteria(search_params, context)
        sorted_properties = _sort_properties(filtered_properties, sort_criteria)

        # Limit results to prevent overwhelming users
        max_results = 20
        if len(sorted_properties) > max_results:
            sorted_properties = sorted_properties[:max_results]
            context = state.get("context", {})
            context["results_truncated"] = True
            context["total_results"] = len(filtered_properties)
            state["context"] = context

        state["properties"] = sorted_properties

        final_count = len(sorted_properties)
        state["processing_steps"].append(
            f"✅ Properties filtered and sorted - {final_count} final results"
        )
        logger.info(
            f"Filtering completed - {final_count} properties after filtering and sorting"
        )

        return state

    except Exception as e:
        error_msg = f"Error in filtering and sorting: {str(e)}"
        logger.error(error_msg, exc_info=True)
        state["processing_steps"].append("⚠️ Property filtering encountered issues")
        return state


def _filter_by_price(
    properties: List[Dict[str, Any]],
    min_price: Optional[float],
    max_price: Optional[float],
) -> List[Dict[str, Any]]:
    """Filter properties by price range."""

    if not min_price and not max_price:
        return properties

    filtered = []
    for prop in properties:
        price = prop.get("price") or prop.get("list_price")
        if price is None:
            continue

        try:
            price = float(price)
            if min_price and price < min_price:
                continue
            if max_price and price > max_price:
                continue
            filtered.append(prop)
        except (ValueError, TypeError):
            continue

    return filtered


def _filter_by_features(
    properties: List[Dict[str, Any]], required_features: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Filter properties by required features."""

    filtered = []
    for prop in properties:
        meets_requirements = True

        for feature, required_value in required_features.items():
            prop_value = prop.get(feature) or prop.get("features", {}).get(feature)

            if required_value and not prop_value:
                meets_requirements = False
                break

        if meets_requirements:
            filtered.append(prop)

    return filtered


def _determine_sort_criteria(
    search_params: Dict[str, Any], context: Dict[str, Any]
) -> str:
    """Determine the best sorting criteria for the results."""

    # Check for explicit sort preferences in search params
    if search_params.get("sort_by"):
        return search_params["sort_by"]

    # Determine based on search context
    if search_params.get("max_price") or context.get("urgency") == "high":
        return "price_asc"  # Budget-conscious users prefer lower prices first
    elif search_params.get("min_price"):
        return "price_desc"  # Higher budget users might want premium options first
    else:
        return "relevance"  # Default to relevance-based sorting


def _sort_properties(
    properties: List[Dict[str, Any]], sort_criteria: str
) -> List[Dict[str, Any]]:
    """Sort properties based on the specified criteria."""

    try:
        if sort_criteria == "price_asc":
            return sorted(
                properties,
                key=lambda x: float(x.get("price", 0) or x.get("list_price", 0) or 0),
            )
        elif sort_criteria == "price_desc":
            return sorted(
                properties,
                key=lambda x: float(x.get("price", 0) or x.get("list_price", 0) or 0),
                reverse=True,
            )
        elif sort_criteria == "bedrooms_desc":
            return sorted(
                properties, key=lambda x: int(x.get("bedrooms", 0) or 0), reverse=True
            )
        elif sort_criteria == "sqft_desc":
            return sorted(
                properties,
                key=lambda x: int(x.get("sqft", 0) or x.get("square_feet", 0) or 0),
                reverse=True,
            )
        else:
            # Default to original order (relevance)
            return properties
    except Exception as e:
        logger.warning(f"Error sorting properties: {str(e)}")
        return properties
