"""
Property search and analysis tools for the SmartHome AI Engine.

This module provides LangChain tools for property searching, filtering, and analysis
using the Django backend API. Following Kaggle best practices with @tool decorator.

Author: Nariman Jafari
Date: September 14, 2025
"""

import json
import logging
from decimal import Decimal
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from urllib.parse import parse_qsl, urlparse

import httpx
from langchain_core.tools import tool
from pydantic import BaseModel, Field

from config.settings import get_settings

# Configure logging
logger = logging.getLogger(__name__)

# Get settings instance
settings = get_settings()


class PropertySearchParams(BaseModel):
    """Parameters for property search"""

    city: Optional[str] = Field(None, description="City name to search in")
    state: Optional[str] = Field(None, description="State/province to search in")
    min_price: Optional[float] = Field(None, description="Minimum price in dollars")
    max_price: Optional[float] = Field(None, description="Maximum price in dollars")
    min_bedrooms: Optional[int] = Field(None, description="Minimum number of bedrooms")
    max_bedrooms: Optional[int] = Field(None, description="Maximum number of bedrooms")
    min_bathrooms: Optional[int] = Field(
        None, description="Minimum number of bathrooms"
    )
    max_bathrooms: Optional[int] = Field(
        None, description="Maximum number of bathrooms"
    )
    property_type: Optional[str] = Field(
        None, description="Type of property (House, Condo, Apartment, etc.)"
    )
    property_types: Optional[List[str]] = Field(
        None,
        description="List of canonical property types to include using property_type__in filter",
    )
    min_sqft: Optional[int] = Field(None, description="Minimum square footage")
    max_sqft: Optional[int] = Field(None, description="Maximum square footage")
    neighborhood: Optional[str] = Field(None, description="Neighborhood name")
    zip_code: Optional[str] = Field(None, description="ZIP code or postal code")
    has_pool: Optional[bool] = Field(None, description="Must have swimming pool")
    has_garage: Optional[bool] = Field(None, description="Must have garage")
    latitude: Optional[float] = Field(
        None, description="Latitude for location-based search"
    )
    longitude: Optional[float] = Field(
        None, description="Longitude for location-based search"
    )
    radius_km: Optional[float] = Field(
        5.0, description="Search radius in kilometers (default 5km)"
    )


class AffordabilityParams(BaseModel):
    """Parameters for affordability calculation"""

    annual_income: float = Field(..., description="Annual gross income in dollars")
    property_price: float = Field(..., description="Property price in dollars")
    down_payment_percent: Optional[float] = Field(
        20.0, description="Down payment percentage (default 20%)"
    )
    interest_rate: Optional[float] = Field(
        6.5, description="Mortgage interest rate percentage (default 6.5%)"
    )
    loan_term_years: Optional[int] = Field(
        30, description="Loan term in years (default 30)"
    )
    monthly_debts: Optional[float] = Field(
        0.0, description="Monthly debt payments in dollars"
    )
    property_tax_rate: Optional[float] = Field(
        1.2, description="Annual property tax rate percentage (default 1.2%)"
    )
    insurance_rate: Optional[float] = Field(
        0.5, description="Annual insurance rate percentage (default 0.5%)"
    )


class PropertyLocationParams(BaseModel):
    """Parameters for location-based property search"""

    latitude: float = Field(..., description="Latitude coordinate")
    longitude: float = Field(..., description="Longitude coordinate")
    radius_km: Optional[float] = Field(
        10.0, description="Search radius in kilometers (default 10km)"
    )
    min_price: Optional[float] = Field(None, description="Minimum price filter")
    max_price: Optional[float] = Field(None, description="Maximum price filter")
    property_type: Optional[str] = Field(None, description="Property type filter")


async def _make_api_request(
    endpoint: str, params: Optional[Dict[str, Any]] = None, timeout: int = 30
) -> Dict[str, Any]:
    """
    Make an async HTTP request to the Django backend API.

    Args:
        endpoint: API endpoint path
        params: Query parameters
        timeout: Request timeout in seconds

    Returns:
        JSON response data

    Raises:
        Exception: If request fails or returns error
    """
    try:
        url = f"{settings.django_base_url}/listing{endpoint}"

        # Prepare headers with authentication
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "SmartHome-AI-Engine/1.0"
        }
        
        # Add internal API authentication if available
        if hasattr(settings, 'django_internal_api_key') and settings.django_internal_api_key:
            headers["Authorization"] = f"Token {settings.django_internal_api_key}"

        # Log the request for debugging
        logger.info(f"Making API request to: {url}")
        if params:
            logger.debug(f"Request parameters: {params}")

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()

            data = response.json()
            logger.info(
                f"API request successful, returned {len(data.get('results', []))} results"
            )
            return data

    except httpx.HTTPStatusError as e:
        error_msg = f"API request failed with status {e.response.status_code}: {e.response.text}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except httpx.RequestError as e:
        error_msg = f"Network error during API request: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error during API request: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)


def _parse_pagination_request(next_url: str) -> Optional[Tuple[str, Dict[str, Any]]]:
    """Extract endpoint and parameters from a paginated response URL."""
    if not next_url:
        return None

    parsed = urlparse(next_url)
    if not parsed.path:
        return None

    endpoint = parsed.path
    if endpoint.startswith("/listing"):
        endpoint = endpoint[len("/listing") :]
        if not endpoint.startswith("/"):
            endpoint = f"/{endpoint}"

    params = dict(parse_qsl(parsed.query))
    return endpoint or None, params


def _format_property_summary(property_data: Dict[str, Any]) -> str:
    """
    Format property data into a human-readable summary.

    Args:
        property_data: Property data from API

    Returns:
        Formatted property summary string
    """
    try:
        # Extract key information with safe defaults
        mls = property_data.get("mls_number", "N/A")
        price = property_data.get("list_price")
        if price:
            try:
                # Convert string price to float for formatting
                price_float = float(price) if isinstance(price, str) else price
                price_str = f"${price_float:,.0f}"
            except (ValueError, TypeError):
                price_str = f"${price}"
        else:
            price_str = "Price not available"

        # Address information
        address_data = property_data.get("address", {})
        street = f"{address_data.get('street_number', '')} {address_data.get('street_name', '')}".strip()
        city = address_data.get("city", "")
        state = address_data.get("state", "")
        address_str = f"{street}, {city}, {state}".strip(", ")

        # Property details
        details = property_data.get("details", {})
        bedrooms = details.get("num_bedrooms")
        bathrooms = details.get("num_bathrooms_half") or details.get("num_bathrooms")
        sqft = details.get("sqft")
        property_type = details.get("property_type", "Property")

        # Build summary
        summary_parts = [
            f"🏠 **{property_type}** - MLS #{mls}",
            f"💰 **Price:** {price_str}",
            f"📍 **Location:** {address_str}" if address_str else None,
        ]

        # Add property details if available
        details_parts = []
        if bedrooms is not None:
            details_parts.append(f"{bedrooms} bed")
        if bathrooms is not None:
            details_parts.append(f"{bathrooms} bath")
        if sqft:
            try:
                # Handle sqft as string if necessary
                sqft_str = f"{int(sqft)} sqft" if isinstance(sqft, str) and sqft.isdigit() else f"{sqft} sqft"
                details_parts.append(sqft_str)
            except (ValueError, TypeError):
                details_parts.append(f"{sqft} sqft")

        if details_parts:
            summary_parts.append(f"🏡 **Details:** {' | '.join(details_parts)}")

        # Add description if available
        description = details.get("description")
        if description and len(description) > 50:
            desc_preview = (
                description[:100] + "..." if len(description) > 100 else description
            )
            summary_parts.append(f"📝 **Description:** {desc_preview}")

        return "\n".join(filter(None, summary_parts))

    except Exception as e:
        logger.error(f"Error formatting property summary: {e}")
        return f"Property MLS #{property_data.get('mls_number', 'Unknown')} - Error formatting details"


@tool
async def search_properties(
    city: Optional[str] = None,
    state: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_bedrooms: Optional[int] = None,
    max_bedrooms: Optional[int] = None,
    min_bathrooms: Optional[int] = None,
    max_bathrooms: Optional[int] = None,
    property_type: Optional[str] = None,
    property_types: Optional[List[str]] = None,
    min_sqft: Optional[int] = None,
    max_sqft: Optional[int] = None,
    neighborhood: Optional[str] = None,
    zip_code: Optional[str] = None,
    has_pool: Optional[bool] = None,
    has_garage: Optional[bool] = None,
    page_size: Optional[int] = 10,
) -> str:
    """
    Search for properties based on various criteria.

    This tool searches the property database using multiple filter criteria.
    Returns a formatted list of matching properties with key details.

    Args:
        city: City name to search in
        state: State/province to search in
        min_price: Minimum price in dollars
        max_price: Maximum price in dollars
        min_bedrooms: Minimum number of bedrooms
        max_bedrooms: Maximum number of bedrooms
        min_bathrooms: Minimum number of bathrooms
        max_bathrooms: Maximum number of bathrooms
    property_type: Type of property (House, Condo, Apartment, etc.)
    property_types: List of canonical property types to search (uses property_type__in)
        min_sqft: Minimum square footage
        max_sqft: Maximum square footage
        neighborhood: Neighborhood name
        zip_code: ZIP code or postal code
        has_pool: Must have swimming pool
        has_garage: Must have garage
        page_size: Number of results to return (default 10, max 50)

    Returns:
        Formatted string with property search results
    """
    try:
        logger.info(
            "Searching properties | city=%s state=%s price_range=%s-%s property_filters=%s",
            city,
            state,
            min_price,
            max_price,
            property_types or property_type,
        )

        # Build query parameters
        params = {}
        if city:
            params["city"] = city
        if state:
            params["state"] = state
        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price
        if min_bedrooms is not None:
            params["min_bedrooms"] = min_bedrooms
        if max_bedrooms is not None:
            params["max_bedrooms"] = max_bedrooms
        if min_bathrooms is not None:
            params["min_bathrooms"] = min_bathrooms
        if max_bathrooms is not None:
            params["max_bathrooms"] = max_bathrooms
        if property_types:
            unique_types: List[str] = []
            for ptype in property_types:
                if ptype and ptype not in unique_types:
                    unique_types.append(ptype)
            if unique_types:
                params["property_type__in"] = ",".join(unique_types)
        elif property_type:
            params["property_type"] = property_type
        if min_sqft is not None:
            params["min_sqft"] = min_sqft
        if max_sqft is not None:
            params["max_sqft"] = max_sqft
        if neighborhood:
            params["neighborhood"] = neighborhood
        if zip_code:
            params["zip_code_prefix"] = zip_code
        if has_pool is not None:
            params["has_pool"] = str(has_pool).lower()
        if has_garage is not None:
            params["has_garage"] = str(has_garage).lower()

        # Limit page size for performance
        params["page_size"] = min(page_size or 10, 50)

        # Make initial API request
        data = await _make_api_request("/listings/", params)

        # Extract results and follow pagination if available
        properties = list(data.get("results", []))
        total_count = data.get("count", len(properties))
        next_url = data.get("next")
        visited_urls: Set[str] = set()

        while next_url and len(properties) < total_count:
            if next_url in visited_urls:
                logger.warning("Detected repeated pagination URL: %s", next_url)
                break

            visited_urls.add(next_url)
            pagination_request = _parse_pagination_request(next_url)
            if not pagination_request:
                logger.warning("Unable to parse pagination URL: %s", next_url)
                break

            next_endpoint, next_params = pagination_request
            if not next_endpoint:
                logger.warning("Pagination URL missing endpoint: %s", next_url)
                break

            next_data = await _make_api_request(next_endpoint, next_params)
            next_properties = next_data.get("results", [])
            properties.extend(next_properties)

            logger.debug(
                "Pagination fetched %s additional properties (total=%s)",
                len(next_properties),
                len(properties),
            )

            next_url = next_data.get("next")

            if not next_properties:
                logger.info("No additional properties returned from pagination call")
                break

        pages_retrieved = 1 + len(visited_urls)
        if total_count:
            properties = properties[: total_count]
        else:
            total_count = len(properties)

        logger.info(
            "Property search retrieved %s of %s properties across %s page(s)",
            len(properties),
            total_count,
            pages_retrieved,
        )

        if not properties:
            return "🔍 No properties found matching your criteria. Try adjusting your search filters."

        # Format results
        result_parts = [
            f"🏠 **Property Search Results** ({len(properties)} of {total_count} total)",
            f"📊 **Search Criteria:** {', '.join(f'{k}={v}' for k, v in params.items() if k != 'page_size')}",
            "",
            "**Matching Properties:**",
        ]

        for i, property_data in enumerate(properties, 1):
            try:
                property_summary = _format_property_summary(property_data)
                result_parts.append(f"\n**{i}.** {property_summary}")
            except Exception as e:
                logger.error(f"Error formatting property {i}: {e}")
                mls = property_data.get('mls_number', 'Unknown')
                price = property_data.get('list_price', 'Unknown')
                result_parts.append(f"\n**{i}.** Property MLS #{mls} - ${price} (formatting error)")

        if total_count > len(properties):
            result_parts.append(
                f"\n💡 **Note:** Showing first {len(properties)} results. {total_count - len(properties)} more properties available."
            )
        elif pages_retrieved > 1:
            result_parts.append(
                f"\n✅ **Showing all {total_count} matching properties collected across all pages.**"
            )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error searching properties: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Search Error:** {error_msg}"


@tool
async def get_property_details(property_id: str) -> str:
    """
    Get detailed information about a specific property.

    Args:
        property_id: Property ID or MLS number to lookup

    Returns:
        Detailed property information including all available data
    """
    try:
        logger.info(f"Getting details for property: {property_id}")

        # Make API request to get specific property
        data = await _make_api_request(f"/listings/{property_id}/")

        if not data:
            return (
                f"❌ **Property Not Found:** No property found with ID '{property_id}'"
            )

        # Format detailed property information
        result_parts = ["🏠 **Detailed Property Information**", ""]

        # Basic information
        mls = data.get("mls_number", "N/A")
        price = data.get("list_price")
        status = data.get("status", "Unknown")
        property_type = data.get("property_class", "Property")

        result_parts.extend(
            [
                f"**MLS Number:** {mls}",
                f"**Property Type:** {property_type}",
                f"**Status:** {status}",
            ]
        )
        
        # Handle price formatting (price comes as string from API)
        if price:
            try:
                price_float = float(price) if isinstance(price, str) else price
                result_parts.append(f"**List Price:** ${price_float:,.0f}")
            except (ValueError, TypeError):
                result_parts.append(f"**List Price:** ${price}")
        else:
            result_parts.append("**List Price:** Not available")

        # Sold information if available
        sold_price = data.get("sold_price")
        sold_date = data.get("sold_date")
        if sold_price:
            try:
                sold_price_float = float(sold_price) if isinstance(sold_price, str) else sold_price
                result_parts.append(f"**Sold Price:** ${sold_price_float:,.0f}")
            except (ValueError, TypeError):
                result_parts.append(f"**Sold Price:** ${sold_price}")
        if sold_date:
            result_parts.append(f"**Sold Date:** {sold_date}")

        result_parts.append("")

        # Address information
        address_data = data.get("address", {})
        if address_data:
            result_parts.append("📍 **Address Information:**")
            street_num = address_data.get("street_number", "")
            street_name = address_data.get("street_name", "")
            unit = address_data.get("unit_number", "")
            city = address_data.get("city", "")
            state = address_data.get("state", "")
            zip_code = address_data.get("zip_code", "")

            full_address = f"{street_num} {street_name}".strip()
            if unit:
                full_address += f", Unit {unit}"
            full_address += f", {city}, {state} {zip_code}".strip()

            result_parts.append(f"**Full Address:** {full_address}")

            if address_data.get("neighborhood"):
                result_parts.append(
                    f"**Neighborhood:** {address_data.get('neighborhood')}"
                )

            result_parts.append("")

        # Property details
        details = data.get("details", {})
        if details:
            result_parts.append("🏡 **Property Details:**")

            bedrooms = details.get("num_bedrooms")
            bathrooms = details.get("num_bathrooms_half") or details.get(
                "num_bathrooms"
            )
            sqft = details.get("sqft")
            year_built = details.get("year_built")
            style = details.get("style")

            if bedrooms is not None:
                result_parts.append(f"**Bedrooms:** {bedrooms}")
            if bathrooms is not None:
                result_parts.append(f"**Bathrooms:** {bathrooms}")
            if sqft:
                result_parts.append(f"**Square Footage:** {sqft} sqft")
            if year_built:
                result_parts.append(f"**Year Built:** {year_built}")
            if style:
                result_parts.append(f"**Style:** {style}")

            # Special features
            features = []
            if details.get("swimming_pool"):
                features.append("Swimming Pool")
            if details.get("garage"):
                features.append(f"Garage ({details.get('garage')})")
            if details.get("air_conditioning"):
                features.append("Air Conditioning")
            if details.get("heating"):
                features.append(f"Heating ({details.get('heating')})")

            if features:
                result_parts.append(f"**Features:** {', '.join(features)}")

            # Description
            description = details.get("description")
            if description:
                desc_preview = (
                    description[:300] + "..." if len(description) > 300 else description
                )
                result_parts.extend(["", "📝 **Description:**", desc_preview])

            result_parts.append("")

        # Lot information
        lot_data = data.get("lot", {})
        if lot_data:
            result_parts.append("🌳 **Lot Information:**")
            if lot_data.get("size"):
                result_parts.append(f"**Lot Size:** {lot_data.get('size')}")
            if lot_data.get("acres"):
                result_parts.append(f"**Acres:** {lot_data.get('acres')}")
            if lot_data.get("dimensions"):
                result_parts.append(f"**Dimensions:** {lot_data.get('dimensions')}")
            result_parts.append("")

        # Agent information
        agent_data = data.get("agents", {})
        if agent_data:
            result_parts.append("👤 **Agent Information:**")
            first_name = agent_data.get("first_name", "")
            last_name = agent_data.get("last_name", "")
            if first_name or last_name:
                result_parts.append(f"**Agent:** {first_name} {last_name}".strip())
            if agent_data.get("phone"):
                result_parts.append(f"**Phone:** {agent_data.get('phone')}")
            if agent_data.get("email"):
                result_parts.append(f"**Email:** {agent_data.get('email')}")

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error getting property details: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Error:** {error_msg}"


@tool
async def search_properties_by_location(
    latitude: float,
    longitude: float,
    radius_km: float = 10.0,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    property_type: Optional[str] = None,
    max_results: int = 10,
) -> str:
    """
    Search for properties near a specific location using coordinates.

    Args:
        latitude: Latitude coordinate for center of search
        longitude: Longitude coordinate for center of search
        radius_km: Search radius in kilometers (default 10km)
        min_price: Minimum price filter in dollars
        max_price: Maximum price filter in dollars
        property_type: Property type filter (House, Condo, etc.)
        max_results: Maximum number of results (default 10, max 50)

    Returns:
        Formatted string with nearby properties
    """
    try:
        logger.info(
            f"Searching properties near location: {latitude}, {longitude} within {radius_km}km"
        )

        # Build query parameters
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "radius_km": radius_km,
            "page_size": min(max_results, 50),
        }

        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price
        if property_type:
            params["property_type"] = property_type

        # Make API request to nearby search endpoint
        data = await _make_api_request("/listings/nearby_search/", params)

        # Extract results
        properties = data.get("results", [])
        total_count = data.get("count", len(properties))
        center = data.get("center", {})

        if not properties:
            return f"🔍 No properties found within {radius_km}km of coordinates ({latitude}, {longitude})"

        # Format results
        result_parts = [
            f"📍 **Properties Near Location** ({len(properties)} found)",
            f"🎯 **Search Center:** {center.get('latitude', latitude)}, {center.get('longitude', longitude)}",
            f"📏 **Search Radius:** {radius_km}km",
            "",
        ]

        if min_price or max_price or property_type:
            filters = []
            if min_price:
                filters.append(f"min_price=${min_price:,.0f}")
            if max_price:
                filters.append(f"max_price=${max_price:,.0f}")
            if property_type:
                filters.append(f"type={property_type}")
            result_parts.append(f"🔍 **Filters Applied:** {', '.join(filters)}")
            result_parts.append("")

        result_parts.append("**Nearby Properties:**")

        for i, property_data in enumerate(properties, 1):
            property_summary = _format_property_summary(property_data)

            # Add distance if available in the response
            # Note: The Django API doesn't currently return distance, but we can add it in the future
            result_parts.append(f"\n**{i}.** {property_summary}")

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error searching properties by location: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Location Search Error:** {error_msg}"


@tool
def calculate_affordability(
    annual_income: float,
    property_price: float,
    down_payment_percent: float = 20.0,
    interest_rate: float = 6.5,
    loan_term_years: int = 30,
    monthly_debts: float = 0.0,
    property_tax_rate: float = 1.2,
    insurance_rate: float = 0.5,
) -> str:
    """
    Calculate property affordability based on income and financial parameters.

    This tool performs comprehensive affordability analysis including:
    - Monthly mortgage payment calculation
    - Debt-to-income ratio analysis
    - Down payment requirements
    - Total monthly housing costs
    - Affordability recommendations

    Args:
        annual_income: Annual gross income in dollars
        property_price: Property price in dollars
        down_payment_percent: Down payment percentage (default 20%)
        interest_rate: Annual mortgage interest rate percentage (default 6.5%)
        loan_term_years: Mortgage loan term in years (default 30)
        monthly_debts: Existing monthly debt payments in dollars
        property_tax_rate: Annual property tax rate percentage (default 1.2%)
        insurance_rate: Annual home insurance rate percentage (default 0.5%)

    Returns:
        Detailed affordability analysis with recommendations
    """
    try:
        logger.info(
            f"Calculating affordability: income=${annual_income:,.0f}, price=${property_price:,.0f}"
        )

        # Input validation
        if annual_income <= 0:
            return "❌ **Error:** Annual income must be greater than zero"
        if property_price <= 0:
            return "❌ **Error:** Property price must be greater than zero"
        if down_payment_percent < 0 or down_payment_percent > 100:
            return "❌ **Error:** Down payment percentage must be between 0 and 100"
        if interest_rate < 0 or interest_rate > 30:
            return "❌ **Error:** Interest rate must be between 0 and 30%"
        if loan_term_years <= 0 or loan_term_years > 50:
            return "❌ **Error:** Loan term must be between 1 and 50 years"

        # Convert percentages to decimals
        down_payment_decimal = down_payment_percent / 100
        monthly_rate = (interest_rate / 100) / 12
        num_payments = loan_term_years * 12

        # Calculate key values
        down_payment_amount = property_price * down_payment_decimal
        loan_amount = property_price - down_payment_amount
        monthly_income = annual_income / 12

        # Calculate monthly mortgage payment (Principal + Interest)
        if monthly_rate > 0:
            monthly_pi = (
                loan_amount
                * (monthly_rate * (1 + monthly_rate) ** num_payments)
                / ((1 + monthly_rate) ** num_payments - 1)
            )
        else:
            monthly_pi = loan_amount / num_payments

        # Calculate monthly property tax and insurance
        monthly_property_tax = (property_price * property_tax_rate / 100) / 12
        monthly_insurance = (property_price * insurance_rate / 100) / 12

        # Total monthly housing payment (PITI)
        monthly_piti = monthly_pi + monthly_property_tax + monthly_insurance

        # Calculate debt-to-income ratios
        housing_ratio = (monthly_piti / monthly_income) * 100
        total_debt_ratio = ((monthly_piti + monthly_debts) / monthly_income) * 100

        # Determine affordability status
        affordable = housing_ratio <= 28 and total_debt_ratio <= 36

        # Generate affordability assessment
        if affordable:
            status = "✅ **AFFORDABLE**"
            status_emoji = "🟢"
        elif housing_ratio <= 33 and total_debt_ratio <= 43:
            status = "⚠️ **MARGINAL** (Higher risk)"
            status_emoji = "🟡"
        else:
            status = "❌ **NOT AFFORDABLE**"
            status_emoji = "🔴"

        # Build detailed analysis
        result_parts = [
            f"💰 **Property Affordability Analysis**",
            f"{status_emoji} **Status:** {status}",
            "",
            f"🏠 **Property Information:**",
            f"**Property Price:** ${property_price:,.0f}",
            f"**Down Payment:** ${down_payment_amount:,.0f} ({down_payment_percent}%)",
            f"**Loan Amount:** ${loan_amount:,.0f}",
            "",
            f"💵 **Monthly Payment Breakdown:**",
            f"**Principal & Interest:** ${monthly_pi:,.0f}",
            f"**Property Tax:** ${monthly_property_tax:,.0f}",
            f"**Home Insurance:** ${monthly_insurance:,.0f}",
            f"**Total Housing (PITI):** ${monthly_piti:,.0f}",
            "",
            f"📊 **Income Analysis:**",
            f"**Annual Income:** ${annual_income:,.0f}",
            f"**Monthly Income:** ${monthly_income:,.0f}",
            f"**Existing Monthly Debts:** ${monthly_debts:,.0f}",
            "",
            f"📈 **Debt-to-Income Ratios:**",
            f"**Housing Ratio:** {housing_ratio:.1f}% (Target: ≤28%)",
            f"**Total Debt Ratio:** {total_debt_ratio:.1f}% (Target: ≤36%)",
        ]

        # Add recommendations
        result_parts.extend(["", "💡 **Recommendations:**"])

        if affordable:
            result_parts.extend(
                [
                    "• This property appears to be within your budget",
                    "• Your debt-to-income ratios are within conventional guidelines",
                    "• Consider getting pre-approved for a mortgage",
                ]
            )
        elif housing_ratio <= 33 and total_debt_ratio <= 43:
            result_parts.extend(
                [
                    "• This property is marginally affordable but may limit financial flexibility",
                    "• Consider a larger down payment to reduce monthly payments",
                    "• Look for properties with lower prices or reduce existing debts",
                ]
            )
        else:
            recommendations = []

            if housing_ratio > 28:
                target_price = (
                    monthly_income * 0.28 - monthly_property_tax - monthly_insurance
                ) / monthly_pi * loan_amount + down_payment_amount
                recommendations.append(
                    f"• Consider properties under ${target_price:,.0f} for better affordability"
                )

            if down_payment_percent < 20:
                new_payment = calculate_affordability.__wrapped__(
                    annual_income,
                    property_price,
                    20.0,
                    interest_rate,
                    loan_term_years,
                    monthly_debts,
                    property_tax_rate,
                    insurance_rate,
                )
                recommendations.append(
                    "• Increase down payment to 20% to avoid PMI and reduce monthly payments"
                )

            if monthly_debts > 0:
                recommendations.append(
                    "• Pay down existing debts to improve debt-to-income ratio"
                )

            recommendations.append(
                "• Consider increasing income or choosing a less expensive property"
            )

            result_parts.extend(recommendations)

        # Add loan details
        total_interest = (monthly_pi * num_payments) - loan_amount
        total_cost = property_price + total_interest

        result_parts.extend(
            [
                "",
                f"📋 **Loan Summary:**",
                f"**Loan Term:** {loan_term_years} years",
                f"**Interest Rate:** {interest_rate}%",
                f"**Total Interest:** ${total_interest:,.0f}",
                f"**Total Cost:** ${total_cost:,.0f}",
            ]
        )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error calculating affordability: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Calculation Error:** {error_msg}"


@tool
async def get_property_market_summary(
    city: Optional[str] = None,
    state: Optional[str] = None,
    property_type: Optional[str] = None,
) -> str:
    """
    Get market summary statistics for a specific area or property type.

    Args:
        city: City name for market analysis
        state: State name for market analysis
        property_type: Property type to analyze (House, Condo, etc.)

    Returns:
        Market summary with statistics and trends
    """
    try:
        logger.info(
            f"Getting market summary for: city={city}, state={state}, type={property_type}"
        )

        # Build query parameters
        params = {}
        if city:
            params["city"] = city
        if state:
            params["state"] = state
        if property_type:
            params["property_type"] = property_type

        # Get market summary from filter endpoint
        data = await _make_api_request("/listings/filter_summary/", params)

        # Extract summary statistics
        total_listings = data.get("total_listings", 0)
        price_stats = data.get("price_stats", {})
        bedroom_stats = data.get("bedroom_stats", {})
        bathroom_stats = data.get("bathroom_stats", {})
        sqft_stats = data.get("sqft_stats", {})
        cities = data.get("cities", [])
        property_types = data.get("property_types", [])

        if total_listings == 0:
            return "📊 No properties found for the specified criteria."

        # Format market summary
        result_parts = [f"📊 **Real Estate Market Summary**", ""]

        # Add location context
        location_parts = []
        if city:
            location_parts.append(f"City: {city}")
        if state:
            location_parts.append(f"State: {state}")
        if property_type:
            location_parts.append(f"Type: {property_type}")

        if location_parts:
            result_parts.append(f"📍 **Market:** {', '.join(location_parts)}")
            result_parts.append("")

        result_parts.append(f"🏠 **Total Active Listings:** {total_listings:,}")
        result_parts.append("")

        # Price statistics
        if price_stats:
            result_parts.append("💰 **Price Statistics:**")
            min_price = price_stats.get("min_price")
            max_price = price_stats.get("max_price")
            avg_price = price_stats.get("avg_price")

            if min_price is not None:
                result_parts.append(f"**Minimum Price:** ${min_price:,.0f}")
            if max_price is not None:
                result_parts.append(f"**Maximum Price:** ${max_price:,.0f}")
            if avg_price is not None:
                result_parts.append(f"**Average Price:** ${avg_price:,.0f}")
            result_parts.append("")

        # Property size statistics
        if bedroom_stats:
            result_parts.append("🛏️ **Bedroom Statistics:**")
            min_bed = bedroom_stats.get("min_bedrooms")
            max_bed = bedroom_stats.get("max_bedrooms")
            avg_bed = bedroom_stats.get("avg_bedrooms")

            if min_bed is not None and max_bed is not None:
                result_parts.append(f"**Bedroom Range:** {min_bed} - {max_bed}")
            if avg_bed is not None:
                result_parts.append(f"**Average Bedrooms:** {avg_bed:.1f}")
            result_parts.append("")

        if sqft_stats:
            result_parts.append("📐 **Square Footage Statistics:**")
            min_sqft = sqft_stats.get("min_sqft")
            max_sqft = sqft_stats.get("max_sqft")
            avg_sqft = sqft_stats.get("avg_sqft")

            if min_sqft is not None and max_sqft is not None:
                result_parts.append(f"**Size Range:** {min_sqft:,} - {max_sqft:,} sqft")
            if avg_sqft is not None:
                result_parts.append(f"**Average Size:** {avg_sqft:,.0f} sqft")
            result_parts.append("")

        # Available property types
        if property_types and len(property_types) > 1:
            result_parts.append("🏘️ **Available Property Types:**")
            result_parts.append(f"{', '.join(filter(None, property_types))}")
            result_parts.append("")

        # Available cities (if searching by state)
        if len(cities) > 1 and len(cities) <= 10:
            result_parts.append("🌆 **Cities with Listings:**")
            result_parts.append(f"{', '.join(filter(None, cities))}")
        elif len(cities) > 10:
            result_parts.append(
                f"🌆 **Cities with Listings:** {len(cities)} cities available"
            )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error getting market summary: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Market Analysis Error:** {error_msg}"


# Export all tools for easy import
__all__ = [
    "search_properties",
    "get_property_details",
    "search_properties_by_location",
    "calculate_affordability",
    "get_property_market_summary",
    "PropertySearchParams",
    "AffordabilityParams",
    "PropertyLocationParams",
]
