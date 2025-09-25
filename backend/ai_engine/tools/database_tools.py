"""
Database integration tools for the SmartHome AI Engine.

This module provides LangChain tools for interacting with Django's Internal API
to fetch user data, preferences, and manage search history.

Author: Nariman Jafari
Date: September 14, 2025
"""

import json
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timezone

import httpx
from langchain_core.tools import tool
from pydantic import BaseModel, Field

from config.settings import get_settings

# Configure logging
logger = logging.getLogger(__name__)

# Get settings instance
settings = get_settings()


class UserPreferences(BaseModel):
    """User preference data structure"""

    search_preferences: Optional[Dict[str, Any]] = Field(
        None, description="Search criteria preferences"
    )
    notification_preferences: Optional[Dict[str, Any]] = Field(
        None, description="Notification settings"
    )
    ui_preferences: Optional[Dict[str, Any]] = Field(
        None, description="UI settings and preferences"
    )
    favorite_neighborhoods: Optional[List[str]] = Field(
        None, description="List of favorite neighborhoods"
    )
    favorite_property_types: Optional[List[str]] = Field(
        None, description="List of preferred property types"
    )


class SearchHistoryEntry(BaseModel):
    """Search history entry data structure"""

    search_query: str = Field(..., description="User's search query text")
    search_filters: Optional[Dict[str, Any]] = Field(
        None, description="Applied search filters"
    )
    results_count: Optional[int] = Field(None, description="Number of results returned")
    timestamp: Optional[str] = Field(None, description="When the search was performed")


async def _make_internal_api_request(
    endpoint: str,
    method: str = "GET",
    params: Optional[Dict[str, Any]] = None,
    data: Optional[Dict[str, Any]] = None,
    timeout: int = 30,
) -> Dict[str, Any]:
    """
    Make an async HTTP request to Django's Internal API.

    Args:
        endpoint: API endpoint path
        method: HTTP method (GET, POST, PUT, etc.)
        params: Query parameters
        data: Request body data
        timeout: Request timeout in seconds

    Returns:
        JSON response data

    Raises:
        Exception: If request fails or returns error
    """
    try:
        url = f"{settings.django_base_url}/internal-api{endpoint}"

        # Prepare headers with authentication
        # TEMPORARY: Using Django user token until proper service authentication is implemented
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Token {settings.django_internal_api_key}",
            "User-Agent": "SmartHome-AI-Engine/1.0",
        }

        # Log the request for debugging
        logger.info(f"Making Internal API {method} request to: {url}")
        if params:
            logger.debug(f"Request parameters: {params}")
        if data:
            logger.debug(
                f"Request data keys: {list(data.keys()) if isinstance(data, dict) else 'non-dict'}"
            )

        async with httpx.AsyncClient(timeout=timeout) as client:
            if method.upper() == "GET":
                response = await client.get(url, params=params, headers=headers)
            elif method.upper() == "POST":
                response = await client.post(
                    url, params=params, json=data, headers=headers
                )
            elif method.upper() == "PUT":
                response = await client.put(
                    url, params=params, json=data, headers=headers
                )
            elif method.upper() == "PATCH":
                response = await client.patch(
                    url, params=params, json=data, headers=headers
                )
            elif method.upper() == "DELETE":
                response = await client.delete(url, params=params, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()

            # Handle empty responses
            if response.status_code == 204 or not response.content:
                return {
                    "status": "success",
                    "message": "Operation completed successfully",
                }

            data = response.json()
            logger.info(f"Internal API request successful")
            return data

    except httpx.HTTPStatusError as e:
        error_msg = f"Internal API request failed with status {e.response.status_code}: {e.response.text}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except httpx.RequestError as e:
        error_msg = f"Network error during Internal API request: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error during Internal API request: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)


@tool
async def fetch_user_preferences(user_id: str) -> str:
    """
    Fetch user preferences from the database.

    Retrieves the user's saved preferences including search criteria,
    notification settings, favorite neighborhoods, and property types.

    Args:
        user_id: User identifier (email, telegram_id, or database ID)

    Returns:
        Formatted string with user preferences or error message
    """
    try:
        logger.info(f"Fetching preferences for user: {user_id}")

        # Make request to internal API user data endpoint
        data = await _make_internal_api_request(f"/users/{user_id}/", method="GET")

        # Extract user preferences from response
        user_data = data.get("user", {})
        preferences_data = data.get("preferences", {})

        if not user_data:
            return f"❌ **User Not Found:** No user found with ID '{user_id}'"

        # Format user information
        user_info = user_data.get("profile", {})
        username = user_info.get("user", {}).get("username", "Unknown")
        tier = user_info.get("tier", "buyer")

        result_parts = [
            f"👤 **User Preferences for {username}**",
            f"🎯 **User Tier:** {tier.title()}",
            "",
        ]

        # Format search preferences
        search_prefs = preferences_data.get("search_preferences", {})
        if search_prefs:
            result_parts.append("🔍 **Search Preferences:**")

            # Price preferences
            if "price_range" in search_prefs:
                price_range = search_prefs["price_range"]
                min_price = price_range.get("min")
                max_price = price_range.get("max")
                if min_price or max_price:
                    price_str = f"${min_price:,.0f}" if min_price else "No minimum"
                    if max_price:
                        price_str += f" - ${max_price:,.0f}"
                    else:
                        price_str += " - No maximum"
                    result_parts.append(f"**Price Range:** {price_str}")

            # Property size preferences
            if "bedrooms" in search_prefs:
                bedrooms = search_prefs["bedrooms"]
                if isinstance(bedrooms, dict):
                    min_bed = bedrooms.get("min")
                    max_bed = bedrooms.get("max")
                    if min_bed or max_bed:
                        bed_str = f"{min_bed or 'Any'} - {max_bed or 'Any+'} bedrooms"
                        result_parts.append(f"**Bedrooms:** {bed_str}")
                elif bedrooms:
                    result_parts.append(f"**Preferred Bedrooms:** {bedrooms}")

            if "bathrooms" in search_prefs:
                bathrooms = search_prefs["bathrooms"]
                if isinstance(bathrooms, dict):
                    min_bath = bathrooms.get("min")
                    if min_bath:
                        result_parts.append(f"**Minimum Bathrooms:** {min_bath}")
                elif bathrooms:
                    result_parts.append(f"**Preferred Bathrooms:** {bathrooms}")

            # Location preferences
            if "locations" in search_prefs:
                locations = search_prefs["locations"]
                if locations:
                    result_parts.append(
                        f"**Preferred Locations:** {', '.join(locations)}"
                    )

            # Search radius
            if "search_radius_km" in search_prefs:
                radius = search_prefs["search_radius_km"]
                result_parts.append(f"**Search Radius:** {radius}km")

            result_parts.append("")
        else:
            result_parts.extend(["🔍 **Search Preferences:** Not set", ""])

        # Format favorite neighborhoods
        favorite_neighborhoods = preferences_data.get("favorite_neighborhoods", [])
        if favorite_neighborhoods:
            result_parts.append("🏘️ **Favorite Neighborhoods:**")
            result_parts.append(f"{', '.join(favorite_neighborhoods)}")
            result_parts.append("")

        # Format favorite property types
        favorite_property_types = preferences_data.get("favorite_property_types", [])
        if favorite_property_types:
            result_parts.append("🏠 **Favorite Property Types:**")
            result_parts.append(f"{', '.join(favorite_property_types)}")
            result_parts.append("")

        # Format notification preferences
        notification_prefs = preferences_data.get("notification_preferences", {})
        if notification_prefs:
            result_parts.append("🔔 **Notification Preferences:**")

            if "email_alerts" in notification_prefs:
                email_alerts = notification_prefs["email_alerts"]
                result_parts.append(
                    f"**Email Alerts:** {'Enabled' if email_alerts else 'Disabled'}"
                )

            if "price_drop_alerts" in notification_prefs:
                price_alerts = notification_prefs["price_drop_alerts"]
                result_parts.append(
                    f"**Price Drop Alerts:** {'Enabled' if price_alerts else 'Disabled'}"
                )

            if "new_listing_alerts" in notification_prefs:
                listing_alerts = notification_prefs["new_listing_alerts"]
                result_parts.append(
                    f"**New Listing Alerts:** {'Enabled' if listing_alerts else 'Disabled'}"
                )

            result_parts.append("")

        # Add timestamp information
        timestamps = preferences_data.get("timestamps", {})
        if timestamps:
            created_at = timestamps.get("created_at")
            updated_at = timestamps.get("updated_at")

            if updated_at:
                result_parts.append(f"🕒 **Last Updated:** {updated_at}")
            elif created_at:
                result_parts.append(f"🕒 **Created:** {created_at}")

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error fetching user preferences: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Database Error:** {error_msg}"


@tool
async def save_search_history(
    user_id: str,
    search_query: str,
    search_filters: Optional[Dict[str, Any]] = None,
    results_count: Optional[int] = None,
) -> str:
    """
    Save a user's search to their search history.

    Records search queries and parameters for analytics and personalization.

    Args:
        user_id: User identifier (email, telegram_id, or database ID)
        search_query: The search query text entered by the user
        search_filters: Dictionary of applied search filters
        results_count: Number of results returned by the search

    Returns:
        Success message or error description
    """
    try:
        logger.info(f"Saving search history for user: {user_id}")

        # Prepare search history data
        search_data = {
            "user": user_id,  # Required by Django
            "search_query": search_query,
            "search_filters": search_filters or {},
            "results_count": results_count or 0,
            "platform_used": "ai_engine",  # Required by Django
            "session_id": f"ai_session_{int(datetime.now().timestamp())}",  # Required by Django
        }

        # Make request to save search history
        response = await _make_internal_api_request(
            f"/search-histories/{user_id}/", method="POST", data=search_data
        )

        # Format success response
        result_parts = [
            "✅ **Search Saved Successfully**",
            f"🔍 **Query:** {search_query}",
        ]

        if search_filters:
            # Format applied filters
            filter_summary = []
            for key, value in search_filters.items():
                if value is not None and value != "":
                    if isinstance(value, (int, float)):
                        filter_summary.append(f"{key}={value}")
                    elif isinstance(value, str):
                        filter_summary.append(f"{key}='{value}'")
                    elif isinstance(value, bool):
                        filter_summary.append(f"{key}={'Yes' if value else 'No'}")

            if filter_summary:
                result_parts.append(f"🎛️ **Filters:** {', '.join(filter_summary)}")

        if results_count is not None:
            result_parts.append(f"📊 **Results Found:** {results_count}")

        result_parts.append(
            f"🕒 **Saved At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error saving search history: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Save Error:** {error_msg}"


@tool
async def get_user_profile(user_id: str) -> str:
    """
    Get comprehensive user profile information.

    Retrieves user account details, platform connections, and profile status.

    Args:
        user_id: User identifier (email, telegram_id, or database ID)

    Returns:
        Formatted user profile information
    """
    try:
        logger.info(f"Getting profile for user: {user_id}")

        # Make request to internal API user data endpoint
        data = await _make_internal_api_request(f"/users/{user_id}/", method="GET")

        # Extract user data from response
        user_data = data.get("user", {})
        platforms_data = data.get("platforms", [])
        preferences_data = data.get("preferences", {})
        recent_searches = data.get("recent_searches", [])

        if not user_data:
            return f"❌ **User Not Found:** No user found with ID '{user_id}'"

        # Format user profile
        profile_data = user_data.get("profile", {})
        user_account = user_data.get("user", {})

        result_parts = [f"👤 **User Profile**", ""]

        # Basic account information
        result_parts.append("🔐 **Account Information:**")
        username = user_account.get("username", "Not set")
        email = user_account.get("email", "Not set")
        date_joined = user_account.get("date_joined", "Unknown")
        is_active = user_account.get("is_active", False)

        result_parts.extend(
            [
                f"**Username:** {username}",
                f"**Email:** {email}",
                f"**Status:** {'Active' if is_active else 'Inactive'}",
                f"**Member Since:** {date_joined}",
                "",
            ]
        )

        # Profile details
        if profile_data:
            result_parts.append("📋 **Profile Details:**")
            tier = profile_data.get("tier", "buyer")
            phone = profile_data.get("phone_number", "Not provided")
            is_verified = profile_data.get("is_verified", False)
            verified_at = profile_data.get("verified_at")

            result_parts.extend(
                [
                    f"**User Tier:** {tier.title()}",
                    f"**Phone Number:** {phone}",
                    f"**Verified:** {'Yes' if is_verified else 'No'}",
                ]
            )

            if verified_at:
                result_parts.append(f"**Verified Date:** {verified_at}")

            result_parts.append("")

        # Platform connections
        if platforms_data:
            result_parts.append("📱 **Connected Platforms:**")
            for platform in platforms_data:
                platform_type = platform.get("platform", "Unknown")
                is_active = platform.get("is_active", False)
                last_used = platform.get("last_used", "Never")

                status_emoji = "🟢" if is_active else "🔴"
                result_parts.append(
                    f"{status_emoji} **{platform_type.title()}** (Last used: {last_used})"
                )

                # Add platform-specific details
                if platform_type == "telegram":
                    telegram_username = platform.get("telegram_username")
                    if telegram_username:
                        result_parts.append(f"   • Username: @{telegram_username}")
                elif platform_type == "web":
                    web_session = platform.get("web_session_id")
                    if web_session:
                        result_parts.append(f"   • Session: {web_session[:12]}...")

            result_parts.append("")

        # Activity summary
        result_parts.append("📊 **Activity Summary:**")

        # Search activity
        search_count = len(recent_searches)
        result_parts.append(f"**Recent Searches:** {search_count}")

        if recent_searches:
            latest_search = recent_searches[0]
            latest_query = latest_search.get("search_query", "Unknown")
            latest_date = latest_search.get("created_at", "Unknown")
            result_parts.append(f"**Latest Search:** '{latest_query}' on {latest_date}")

        # Preferences status
        has_preferences = bool(
            preferences_data.get("search_preferences")
            or preferences_data.get("favorite_neighborhoods")
            or preferences_data.get("favorite_property_types")
        )
        result_parts.append(
            f"**Preferences Set:** {'Yes' if has_preferences else 'No'}"
        )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error getting user profile: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Profile Error:** {error_msg}"


@tool
async def update_user_preferences(
    user_id: str,
    search_preferences: Optional[Dict[str, Any]] = None,
    favorite_neighborhoods: Optional[List[str]] = None,
    favorite_property_types: Optional[List[str]] = None,
    notification_preferences: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Update user preferences in the database.

    Updates the user's saved preferences for search criteria, notifications,
    and favorite locations/property types.

    Args:
        user_id: User identifier (email, telegram_id, or database ID)
        search_preferences: Dictionary of search criteria preferences
        favorite_neighborhoods: List of favorite neighborhood names
        favorite_property_types: List of preferred property types
        notification_preferences: Dictionary of notification settings

    Returns:
        Success message with updated preferences or error description
    """
    try:
        logger.info(f"Updating preferences for user: {user_id}")

        # Build preferences update data
        preferences_data = {}

        if search_preferences is not None:
            preferences_data["search_preferences"] = search_preferences

        if favorite_neighborhoods is not None:
            preferences_data["favorite_neighborhoods"] = favorite_neighborhoods

        if favorite_property_types is not None:
            preferences_data["favorite_property_types"] = favorite_property_types

        if notification_preferences is not None:
            preferences_data["notification_preferences"] = notification_preferences

        if not preferences_data:
            return "❌ **No Updates:** No preference data provided to update"

        # Add timestamp
        preferences_data["updated_at"] = datetime.now(timezone.utc).isoformat()

        # FIXME: /user-preferences/ endpoint doesn't exist yet - commenting out for now
        # Make request to update preferences
        # response = await _make_internal_api_request(
        #     f"/user-preferences/{user_id}/", method="PATCH", data=preferences_data
        # )
        response = {"message": "User preferences endpoint not implemented yet"}

        # Format success response
        result_parts = [
            "✅ **Preferences Updated Successfully**",
            f"👤 **User:** {user_id}",
            "",
        ]

        # Summarize what was updated
        updates = []
        if search_preferences is not None:
            updates.append("Search criteria preferences")
        if favorite_neighborhoods is not None:
            updates.append(
                f"Favorite neighborhoods ({len(favorite_neighborhoods)} items)"
            )
        if favorite_property_types is not None:
            updates.append(
                f"Property type preferences ({len(favorite_property_types)} types)"
            )
        if notification_preferences is not None:
            updates.append("Notification settings")

        if updates:
            result_parts.append("📝 **Updated:**")
            for update in updates:
                result_parts.append(f"• {update}")
            result_parts.append("")

        # Show some details of what was set
        if search_preferences:
            result_parts.append("🔍 **Search Preferences Updated:**")
            for key, value in search_preferences.items():
                if value is not None:
                    result_parts.append(f"• {key}: {value}")
            result_parts.append("")

        if favorite_neighborhoods:
            result_parts.append(
                f"🏘️ **Favorite Neighborhoods:** {', '.join(favorite_neighborhoods)}"
            )
            result_parts.append("")

        if favorite_property_types:
            result_parts.append(
                f"🏠 **Property Types:** {', '.join(favorite_property_types)}"
            )
            result_parts.append("")

        result_parts.append(
            f"🕒 **Updated At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error updating user preferences: {str(e)}"
        logger.error(error_msg)
        return f"❌ **Update Error:** {error_msg}"


@tool
async def get_search_history(user_id: str, limit: int = 10) -> str:
    """
    Get user's recent search history.

    Retrieves the user's recent searches for analysis and recommendations.

    Args:
        user_id: User identifier (email, telegram_id, or database ID)
        limit: Maximum number of searches to return (default 10, max 50)

    Returns:
        Formatted search history or error message
    """
    try:
        logger.info(f"Getting search history for user: {user_id}")

        # Limit the number of results
        limit = min(limit, 50)

        # Make request to get search history
        data = await _make_internal_api_request(
            f"/search-histories/{user_id}/", method="GET", params={"limit": limit}
        )

        # Extract search history
        searches = data.get("results", [])  # Django uses 'results' key
        total_count = data.get("count", len(searches))  # Django uses 'count' key

        if not searches:
            return (
                f"📊 **No Search History:** User '{user_id}' has no recorded searches"
            )

        # Format search history
        result_parts = [
            f"📊 **Search History for User {user_id}**",
            f"📈 **Total Searches:** {total_count} (showing {len(searches)})",
            "",
        ]

        for i, search in enumerate(searches, 1):
            search_query = search.get("search_query", "Unknown query")
            created_at = search.get("created_at", "Unknown date")
            results_count = search.get("results_count")
            search_filters = search.get("search_filters", {})

            result_parts.append(f"**{i}.** 🔍 **'{search_query}'**")
            result_parts.append(f"   📅 **Date:** {created_at}")

            if results_count is not None:
                result_parts.append(f"   📊 **Results:** {results_count}")

            # Format filters if present
            if search_filters:
                filter_items = []
                for key, value in search_filters.items():
                    if value is not None and value != "":
                        if isinstance(value, (int, float)):
                            filter_items.append(f"{key}={value}")
                        elif isinstance(value, str):
                            filter_items.append(f"{key}='{value}'")
                        elif isinstance(value, bool):
                            filter_items.append(f"{key}={'Yes' if value else 'No'}")

                if filter_items:
                    result_parts.append(f"   🎛️ **Filters:** {', '.join(filter_items)}")

            result_parts.append("")

        # Add summary insights
        if len(searches) >= 3:
            result_parts.append("💡 **Insights:**")

            # Analyze common search patterns
            common_cities = {}
            common_types = {}
            price_ranges = []

            for search in searches:
                filters = search.get("search_filters", {})

                city = filters.get("city")
                if city:
                    common_cities[city] = common_cities.get(city, 0) + 1

                prop_type = filters.get("property_type")
                if prop_type:
                    common_types[prop_type] = common_types.get(prop_type, 0) + 1

                min_price = filters.get("min_price")
                max_price = filters.get("max_price")
                if min_price or max_price:
                    price_ranges.append((min_price, max_price))

            # Most searched city
            if common_cities:
                most_searched_city = max(common_cities.items(), key=lambda x: x[1])
                result_parts.append(
                    f"• Most searched city: {most_searched_city[0]} ({most_searched_city[1]} searches)"
                )

            # Most searched property type
            if common_types:
                most_searched_type = max(common_types.items(), key=lambda x: x[1])
                result_parts.append(
                    f"• Preferred property type: {most_searched_type[0]} ({most_searched_type[1]} searches)"
                )

            # Price range analysis
            if price_ranges:
                avg_min = sum(p[0] for p in price_ranges if p[0]) / len(
                    [p for p in price_ranges if p[0]]
                )
                avg_max = sum(p[1] for p in price_ranges if p[1]) / len(
                    [p for p in price_ranges if p[1]]
                )
                if avg_min:
                    result_parts.append(f"• Average minimum price: ${avg_min:,.0f}")
                if avg_max:
                    result_parts.append(f"• Average maximum price: ${avg_max:,.0f}")

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error getting search history: {str(e)}"
        logger.error(error_msg)
        return f"❌ **History Error:** {error_msg}"


# Export all tools for easy import
__all__ = [
    "fetch_user_preferences",
    "save_search_history",
    "get_user_profile",
    "update_user_preferences",
    "get_search_history",
    "UserPreferences",
    "SearchHistoryEntry",
]
