"""
Search-related tools and functions for PropertySearchAgent
Provides LangGraph-compatible tools that wrap existing PropertyAPIService
"""

import re
from typing import Dict, Any, Optional, List, Union
from decimal import Decimal, InvalidOperation
import structlog
from langchain_core.tools import tool

from src.services.api_client import PropertyAPIService, APIServiceError
from src.models.property import SearchFilters, APIResponse, Listing, ListingSimple
from src.agents.schemas.search_schemas import (
    SearchRequest, SearchResponse, SearchValidationResult, 
    ParsedSearchCriteria, FormattedSearchResult, SearchType, SearchIntent
)

logger = structlog.get_logger(__name__)


class SearchToolsError(Exception):
    """Base exception for search tools errors"""
    pass


async def search_properties_tool(
    api_service: PropertyAPIService,
    search_request: SearchRequest
) -> SearchResponse:
    """
    LangGraph tool for searching properties using PropertyAPIService
    
    Args:
        api_service: PropertyAPIService instance
        search_request: Structured search request
        
    Returns:
        SearchResponse with results and formatted message
    """
    try:
        logger.info("Executing property search", query=search_request.query)
        
        # Use provided filters or create empty ones
        filters = search_request.filters or SearchFilters()
        
        # Override pagination and detail level
        filters.page = search_request.page
        filters.page_size = search_request.page_size
        filters.detail = search_request.detail_level
        
        # Execute search
        api_response = await api_service.search_properties(filters)
        
        # Create search summary
        search_summary = _create_search_summary(filters, search_request.query)
        
        # Format results message
        formatted_message = _format_search_results(api_response, search_summary)
        
        # Create pagination info
        page_info = _create_pagination_info(api_response, search_request.page, search_request.page_size)
        
        return SearchResponse(
            success=True,
            results=api_response,
            formatted_message=formatted_message,
            search_summary=search_summary,
            total_found=api_response.count or 0,
            page_info=page_info
        )
        
    except APIServiceError as e:
        logger.error("API service error during search", error=str(e))
        return SearchResponse(
            success=False,
            formatted_message=f"Sorry, I encountered an error while searching: {str(e)}",
            search_summary=f"Search for: {search_request.query}",
            error_message=str(e),
            suggestions=["Please try again with different search terms", "Check your internet connection"]
        )
    except Exception as e:
        logger.error("Unexpected error during search", error=str(e))
        return SearchResponse(
            success=False,
            formatted_message="Sorry, I encountered an unexpected error during the search.",
            search_summary=f"Search for: {search_request.query}",
            error_message=str(e),
            suggestions=["Please try again", "Contact support if the issue persists"]
        )


async def validate_search_filters_tool(filters: SearchFilters) -> SearchValidationResult:
    """
    LangGraph tool for validating search filters
    
    Args:
        filters: SearchFilters to validate
        
    Returns:
        SearchValidationResult with validation status and suggestions
    """
    errors = []
    warnings = []
    suggestions = []
    
    try:
        # Validate price range
        if filters.min_price and filters.max_price:
            if filters.min_price >= filters.max_price:
                errors.append("Minimum price must be less than maximum price")
            elif filters.max_price - filters.min_price < 1000:
                warnings.append("Price range is very narrow, you might get limited results")
        
        # Validate unrealistic price ranges
        if filters.min_price and filters.min_price > 10000000:  # $10M
            warnings.append("Minimum price is very high, you might get limited results")
        if filters.max_price and filters.max_price < 50000:  # $50K
            warnings.append("Maximum price is very low, you might get limited results")
        
        # Validate bedroom/bathroom counts
        if filters.min_bedrooms and filters.max_bedrooms:
            if filters.min_bedrooms > filters.max_bedrooms:
                errors.append("Minimum bedrooms must be less than or equal to maximum bedrooms")
        
        if filters.min_bathrooms and filters.max_bathrooms:
            if filters.min_bathrooms > filters.max_bathrooms:
                errors.append("Minimum bathrooms must be less than or equal to maximum bathrooms")
        
        # Validate unrealistic room counts
        if filters.min_bedrooms and filters.min_bedrooms > 10:
            warnings.append("Very high minimum bedroom count might limit results")
        if filters.min_bathrooms and filters.min_bathrooms > 8:
            warnings.append("Very high minimum bathroom count might limit results")
        
        # Validate square footage
        if filters.min_sqft and filters.max_sqft:
            if filters.min_sqft >= filters.max_sqft:
                errors.append("Minimum square footage must be less than maximum")
        
        if filters.min_sqft and filters.min_sqft > 10000:
            warnings.append("Very large minimum square footage might limit results")
        
        # Validate pagination
        if filters.page and filters.page < 1:
            errors.append("Page number must be 1 or greater")
        
        if filters.page_size and not 1 <= filters.page_size <= 50:
            errors.append("Page size must be between 1 and 50")
        
        # Generate suggestions based on common issues
        if not any([filters.city, filters.state, filters.min_price, filters.max_price, 
                   filters.min_bedrooms, filters.property_type]):
            suggestions.append("Consider adding location or price filters to narrow your search")
        
        if filters.city and not filters.state:
            suggestions.append("Adding a state filter might help get more accurate results")
        
        # Create validated filters (fix any fixable issues)
        validated_filters = SearchFilters(
            min_price=filters.min_price,
            max_price=filters.max_price,
            min_bedrooms=filters.min_bedrooms,
            max_bedrooms=filters.max_bedrooms,
            min_bathrooms=filters.min_bathrooms,
            max_bathrooms=filters.max_bathrooms,
            city=filters.city,
            state=filters.state,
            property_type=filters.property_type,
            property_class=filters.property_class,
            status=filters.status or "Active",  # Default to active listings
            min_sqft=filters.min_sqft,
            max_sqft=filters.max_sqft,
            page=max(1, filters.page or 1),  # Ensure page >= 1
            page_size=min(50, max(1, filters.page_size or 10)),  # Ensure valid page size
            detail=filters.detail or "simple"
        )
        
        return SearchValidationResult(
            is_valid=len(errors) == 0,
            validated_filters=validated_filters if len(errors) == 0 else None,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions
        )
        
    except Exception as e:
        logger.error("Error validating search filters", error=str(e))
        return SearchValidationResult(
            is_valid=False,
            errors=[f"Validation error: {str(e)}"],
            suggestions=["Please check your search parameters and try again"]
        )


def format_search_results_tool(
    api_response: APIResponse, 
    max_results: int = 5,
    include_details: bool = True
) -> List[FormattedSearchResult]:
    """
    LangGraph tool for formatting search results for display
    
    Args:
        api_response: API response with property listings
        max_results: Maximum number of results to format
        include_details: Whether to include detailed information
        
    Returns:
        List of formatted search results
    """
    try:
        formatted_results = []
        
        # Limit results to max_results
        results_to_format = api_response.results[:max_results] if api_response.results else []
        
        for listing in results_to_format:
            try:
                formatted_result = FormattedSearchResult.from_listing(listing)
                formatted_results.append(formatted_result)
            except Exception as e:
                logger.warning("Failed to format listing", listing_id=getattr(listing, 'id', None), error=str(e))
                continue
        
        return formatted_results
        
    except Exception as e:
        logger.error("Error formatting search results", error=str(e))
        return []


def parse_natural_language_query_tool(query: str) -> ParsedSearchCriteria:
    """
    LangGraph tool for parsing natural language search queries
    
    Args:
        query: Natural language search query
        
    Returns:
        ParsedSearchCriteria with extracted parameters
    """
    try:
        query_lower = query.lower()
        criteria = ParsedSearchCriteria()
        
        # Extract price information
        price_patterns = [
            r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:k|thousand)',  # $500k, $1.5k
            r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',  # $500,000
            r'(\d{1,3}(?:,\d{3})*)\s*(?:k|thousand)',  # 500k, 1.5k
            r'under\s*\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:k|thousand)?',  # under $500k
            r'below\s*\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:k|thousand)?',  # below $500k
            r'over\s*\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:k|thousand)?',   # over $500k
            r'above\s*\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:k|thousand)?',  # above $500k
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, query_lower)
            for match in matches:
                try:
                    # Clean up the match (remove commas)
                    price_str = match.replace(',', '')
                    price = Decimal(price_str)
                    
                    # Handle k/thousand suffix
                    if 'k' in query_lower or 'thousand' in query_lower:
                        price = price * 1000
                    
                    # Determine if it's min or max price based on context
                    if 'under' in query_lower or 'below' in query_lower:
                        criteria.max_price = price
                    elif 'over' in query_lower or 'above' in query_lower:
                        criteria.min_price = price
                    else:
                        # Default to max price for single price mentions
                        criteria.max_price = price
                        
                except (InvalidOperation, ValueError):
                    continue
        
        # Extract bedroom information
        bedroom_patterns = [
            r'(\d+)\s*(?:bedroom|bed|br)',
            r'(\d+)\s*bed',
            r'(\d+)br',
        ]
        
        for pattern in bedroom_patterns:
            matches = re.findall(pattern, query_lower)
            for match in matches:
                try:
                    bedrooms = int(match)
                    criteria.min_bedrooms = bedrooms
                    # Also set max bedrooms to be flexible
                    criteria.max_bedrooms = bedrooms + 1
                except ValueError:
                    continue
        
        # Extract bathroom information
        bathroom_patterns = [
            r'(\d+(?:\.\d+)?)\s*(?:bathroom|bath|ba)',
            r'(\d+(?:\.\d+)?)\s*bath',
            r'(\d+(?:\.\d+)?)ba',
        ]
        
        for pattern in bathroom_patterns:
            matches = re.findall(pattern, query_lower)
            for match in matches:
                try:
                    bathrooms = float(match)
                    criteria.min_bathrooms = int(bathrooms)
                except ValueError:
                    continue
        
        # Extract city/location information
        # Look for "in [city]" patterns
        city_patterns = [
            r'in\s+([a-zA-Z\s]+?)(?:\s+(?:city|town|area))?(?:\s*,|$|\s+(?:under|over|with|and))',
            r'([a-zA-Z\s]+?)\s+(?:city|town|area)',
        ]
        
        for pattern in city_patterns:
            matches = re.findall(pattern, query_lower)
            for match in matches:
                city = match.strip()
                # Filter out common non-city words
                if city and len(city) > 2 and city not in ['the', 'and', 'or', 'with', 'for']:
                    criteria.city = city.title()
                    break
        
        # Extract property type
        property_type_patterns = [
            r'(house|home|condo|apartment|townhouse|duplex|villa|mansion)',
            r'(single family|multi family)',
        ]
        
        for pattern in property_type_patterns:
            matches = re.findall(pattern, query_lower)
            for match in matches:
                criteria.property_type = match.title()
                break
        
        # Extract square footage
        sqft_patterns = [
            r'(\d{1,4}(?:,\d{3})*)\s*(?:sq\.?\s*ft\.?|square\s*feet?|sqft)',
            r'(\d{1,4}(?:,\d{3})*)\s*sf',
        ]
        
        for pattern in sqft_patterns:
            matches = re.findall(pattern, query_lower)
            for match in matches:
                try:
                    sqft = int(match.replace(',', ''))
                    criteria.min_sqft = sqft
                except ValueError:
                    continue
        
        # Extract keywords for general search
        keywords = []
        keyword_patterns = [
            r'(pool|swimming\s*pool)',
            r'(garage|parking)',
            r'(garden|yard)',
            r'(fireplace)',
            r'(basement)',
            r'(new|modern|updated)',
            r'(waterfront|water\s*front)',
        ]
        
        for pattern in keyword_patterns:
            if re.search(pattern, query_lower):
                keywords.append(re.search(pattern, query_lower).group(1))
        
        criteria.keywords = keywords
        
        return criteria
        
    except Exception as e:
        logger.error("Error parsing natural language query", query=query, error=str(e))
        # Return empty criteria on error
        return ParsedSearchCriteria()


def classify_search_intent_tool(query: str) -> SearchIntent:
    """
    LangGraph tool for classifying search intent from user message
    
    Args:
        query: User's search query
        
    Returns:
        SearchIntent with classified type and confidence
    """
    try:
        query_lower = query.lower()
        
        # Price-focused search
        if any(word in query_lower for word in ['price', '$', 'under', 'over', 'budget', 'cost', 'cheap', 'expensive']):
            return SearchIntent(
                search_type=SearchType.PRICE_RANGE,
                confidence=0.8,
                extracted_filters={"focus": "price"},
                original_message=query
            )
        
        # Location-focused search
        if any(word in query_lower for word in ['in ', 'near', 'area', 'city', 'neighborhood', 'district']):
            return SearchIntent(
                search_type=SearchType.LOCATION_BASED,
                confidence=0.8,
                extracted_filters={"focus": "location"},
                original_message=query
            )
        
        # Bedroom-focused search
        if any(word in query_lower for word in ['bedroom', 'bed', 'br', ' bed ']):
            return SearchIntent(
                search_type=SearchType.BEDROOMS,
                confidence=0.9,
                extracted_filters={"focus": "bedrooms"},
                original_message=query
            )
        
        # Property type focused
        if any(word in query_lower for word in ['house', 'condo', 'apartment', 'townhouse', 'home', 'property']):
            return SearchIntent(
                search_type=SearchType.PROPERTY_TYPE,
                confidence=0.7,
                extracted_filters={"focus": "property_type"},
                original_message=query
            )
        
        # Check if it's a combined search (multiple criteria)
        criteria_count = 0
        if any(word in query_lower for word in ['$', 'price', 'under', 'over']):
            criteria_count += 1
        if any(word in query_lower for word in ['in ', 'near', 'area']):
            criteria_count += 1
        if any(word in query_lower for word in ['bedroom', 'bed', 'br']):
            criteria_count += 1
        if any(word in query_lower for word in ['bathroom', 'bath', 'ba']):
            criteria_count += 1
        
        if criteria_count >= 2:
            return SearchIntent(
                search_type=SearchType.COMBINED,
                confidence=0.9,
                extracted_filters={"focus": "multiple"},
                original_message=query
            )
        
        # Default to general search
        return SearchIntent(
            search_type=SearchType.GENERAL,
            confidence=0.6,
            extracted_filters={"focus": "general"},
            original_message=query
        )
        
    except Exception as e:
        logger.error("Error classifying search intent", query=query, error=str(e))
        return SearchIntent(
            search_type=SearchType.GENERAL,
            confidence=0.5,
            extracted_filters={},
            original_message=query
        )


def _create_search_summary(filters: SearchFilters, original_query: str) -> str:
    """Create a human-readable search summary"""
    summary_parts = []
    
    if filters.min_price or filters.max_price:
        if filters.min_price and filters.max_price:
            summary_parts.append(f"Price: ${filters.min_price:,.0f} - ${filters.max_price:,.0f}")
        elif filters.min_price:
            summary_parts.append(f"Price: ${filters.min_price:,.0f}+")
        elif filters.max_price:
            summary_parts.append(f"Price: Under ${filters.max_price:,.0f}")
    
    if filters.min_bedrooms or filters.max_bedrooms:
        if filters.min_bedrooms and filters.max_bedrooms:
            summary_parts.append(f"Bedrooms: {filters.min_bedrooms}-{filters.max_bedrooms}")
        elif filters.min_bedrooms:
            summary_parts.append(f"Bedrooms: {filters.min_bedrooms}+")
    
    if filters.min_bathrooms:
        summary_parts.append(f"Bathrooms: {filters.min_bathrooms}+")
    
    if filters.city:
        summary_parts.append(f"Location: {filters.city}")
    if filters.state and filters.state != filters.city:
        summary_parts.append(f"State: {filters.state}")
    
    if filters.property_type:
        summary_parts.append(f"Type: {filters.property_type}")
    
    if filters.min_sqft:
        summary_parts.append(f"Size: {filters.min_sqft:,}+ sqft")
    
    if summary_parts:
        return f"Search: {' • '.join(summary_parts)}"
    else:
        return f"General search: {original_query}"


def _format_search_results(api_response: APIResponse, search_summary: str) -> str:
    """Format search results into a user-friendly message"""
    if not api_response.results:
        return f"{search_summary}\n\nNo properties found matching your criteria. Try adjusting your search parameters."
    
    total = api_response.count or len(api_response.results)
    showing = len(api_response.results)
    
    message = f"{search_summary}\n\nFound {total} properties (showing {showing}):\n\n"
    
    for i, listing in enumerate(api_response.results[:5], 1):  # Show first 5
        try:
            if hasattr(listing, 'price_display'):
                price = listing.price_display
            else:
                price = "Price not available"
            
            if hasattr(listing, 'brief_description'):
                details = listing.brief_description
            elif hasattr(listing, 'type'):
                details = f"Type: {listing.type}"
            else:
                details = "Details available"
            
            message += f"{i}. {price} - {details}\n"
            
        except Exception as e:
            logger.warning("Failed to format listing in message", error=str(e))
            message += f"{i}. Property details available\n"
    
    if total > 5:
        message += f"\n... and {total - 5} more properties"
    
    return message


def _create_pagination_info(api_response: APIResponse, current_page: int, page_size: int) -> Dict[str, Any]:
    """Create pagination information"""
    total = api_response.count or 0
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1
    
    return {
        "current_page": current_page,
        "page_size": page_size,
        "total_results": total,
        "total_pages": total_pages,
        "has_next": api_response.next is not None,
        "has_previous": api_response.previous is not None,
        "next_url": api_response.next,
        "previous_url": api_response.previous
    }
