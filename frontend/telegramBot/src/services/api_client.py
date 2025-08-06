"""
API service for interacting with the Django backend.

This module provides a clean interface for making HTTP requests to the 
Django backend API endpoints, with proper error handling and response parsing.
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List, Union
from urllib.parse import urljoin, urlencode

import aiohttp
import requests
from aiohttp import ClientSession, ClientTimeout, ClientError

from ..models.property import (
    Listing, 
    ListingSimple, 
    APIResponse, 
    SearchFilters
)
from config.settings import Settings, APIEndpoints


logger = logging.getLogger(__name__)

# Initialize default settings and endpoints - will be set in __init__
settings = None
api_endpoints = None


class APIServiceError(Exception):
    """Base exception for API service errors."""
    pass


class APIConnectionError(APIServiceError):
    """Raised when API connection fails."""
    pass


class APIResponseError(APIServiceError):
    """Raised when API returns an error response."""
    pass


class PropertyAPIService:
    """Service class for property API operations."""
    
    def __init__(self, base_url: Optional[str] = None):
        """
        Initialize the API client.
        
        Args:
            base_url: Base URL for the API. If None, uses settings.django_api_base_url
        """
        # Initialize settings with defaults for non-critical fields
        try:
            self.settings = Settings()
        except Exception:
            # Fallback to a minimal settings object with defaults
            class DefaultSettings:
                django_api_base_url = "http://localhost:8000"
            self.settings = DefaultSettings()
        
        try:
            self.api_endpoints = APIEndpoints(base_url=self.settings.django_api_base_url)
        except Exception:
            # Fallback to basic endpoints
            class DefaultEndpoints:
                listings = f"{self.settings.django_api_base_url}/listing/listings/"
                listing_detail = f"{self.settings.django_api_base_url}/listing/listings/"
                nearby_search = f"{self.settings.django_api_base_url}/listing/listings/"
                price_range_search = f"{self.settings.django_api_base_url}/listing/listings/"
                filter_summary = f"{self.settings.django_api_base_url}/listing/listings/"
            self.api_endpoints = DefaultEndpoints()
        
        self.base_url = base_url or self.settings.django_api_base_url
        self.timeout = ClientTimeout(total=30)  # Add timeout attribute
        self.session = None
        
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = ClientSession(timeout=self.timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def close(self):
        """Close the API service and clean up resources."""
        if self.session:
            await self.session.close()
            self.session = None
            logger.debug("API service session closed")
    
    async def _ensure_session(self):
        """Ensure the session is initialized."""
        if not self.session:
            self.session = ClientSession(timeout=self.timeout)
            logger.debug("API service session initialized")
    
    async def _make_request(
        self, 
        method: str, 
        url: str, 
        params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make an async HTTP request.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Request URL
            params: Query parameters
            **kwargs: Additional arguments for aiohttp
            
        Returns:
            Response data as dictionary
            
        Raises:
            APIConnectionError: If connection fails
            APIResponseError: If API returns error response
        """
        # Ensure session is initialized
        await self._ensure_session()
        
        try:
            logger.debug(f"Making {method} request to {url} with params: {params}")
            
            async with self.session.request(
                method, 
                url, 
                params=params, 
                **kwargs
            ) as response:
                
                # Log response details
                logger.debug(f"Response status: {response.status}")
                
                # Check for HTTP errors
                if response.status >= 400:
                    error_text = await response.text()
                    logger.error(f"API error {response.status}: {error_text}")
                    raise APIResponseError(
                        f"API returned {response.status}: {error_text}"
                    )
                
                # Parse JSON response
                try:
                    data = await response.json()
                    logger.debug(f"Response data keys: {list(data.keys()) if isinstance(data, dict) else type(data)}")
                    return data
                except Exception as e:
                    logger.error(f"Failed to parse JSON response: {e}")
                    raise APIResponseError(f"Invalid JSON response: {e}")
                    
        except ClientError as e:
            logger.error(f"Connection error: {e}")
            raise APIConnectionError(f"Failed to connect to API: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in API request: {e}")
            raise APIServiceError(f"Unexpected error: {e}")
    
    async def search_properties(
        self, 
        filters: Optional[SearchFilters] = None,
        page: int = 1,
        page_size: int = 20,
        detail_level: str = "simple"
    ) -> APIResponse:
        """
        Search properties with optional filters using the Django API.
        
        Args:
            filters: Search filters to apply
            page: Page number for pagination
            page_size: Number of results per page
            detail_level: Level of detail ("simple" or "full")
            
        Returns:
            API response with property listings
        """
        url = self.api_endpoints.listings
        params = {
            "page": page,
            "page_size": page_size,
            "detail": detail_level
        }
        
        if filters:
            # Convert SearchFilters to API query parameters
            filter_params = self._convert_filters_to_api_params(filters)
            params.update(filter_params)
        
        logger.info(f"Searching properties with filters: {params}")
        
        try:
            data = await self._make_request("GET", url, params=params)
            
            # Parse response into our models
            response = APIResponse(**data)
            
            # Convert results to appropriate model type based on detail level  
            detail_level = params.get("detail", "simple")
            if detail_level == "simple":
                response.results = [
                    ListingSimple(**item) for item in response.results
                ]
            else:
                response.results = [
                    Listing(**item) for item in response.results
                ]
            
            logger.info(f"Found {response.count} properties")
            return response
            
        except Exception as e:
            logger.error(f"Failed to search properties: {e}")
            raise
    
    async def get_property_details(self, property_id: int) -> Listing:
        """
        Get detailed information for a specific property.
        
        Args:
            property_id: ID of the property to retrieve
            
        Returns:
            Complete property listing
        """
        url = f"{self.api_endpoints.listing_detail}{property_id}/"
        
        logger.info(f"Getting details for property {property_id}")
        
        try:
            data = await self._make_request("GET", url)
            listing = Listing(**data)
            
            logger.info(f"Retrieved property details for {listing.mls_number}")
            return listing
            
        except Exception as e:
            logger.error(f"Failed to get property details: {e}")
            raise
    
    def _convert_filters_to_api_params(self, filters: SearchFilters) -> Dict[str, Any]:
        """
        Convert SearchFilters to Django API query parameters.
        
        Args:
            filters: SearchFilters object
            
        Returns:
            Dictionary of API query parameters
        """
        params = {}
        
        # Price filters
        if filters.min_price:
            params["list_price__gte"] = str(filters.min_price)
        if filters.max_price:
            params["list_price__lte"] = str(filters.max_price)
        
        # Bedroom filters
        if filters.min_bedrooms:
            params["details__num_bedrooms__gte"] = filters.min_bedrooms
        if filters.max_bedrooms:
            params["details__num_bedrooms__lte"] = filters.max_bedrooms
        
        # Bathroom filters
        if filters.min_bathrooms:
            params["details__num_bathrooms__gte"] = filters.min_bathrooms
        if filters.max_bathrooms:
            params["details__num_bathrooms__lte"] = filters.max_bathrooms
        
        # Location filters
        if filters.city:
            params["address__city__contains"] = filters.city
        if filters.state:
            params["address__state__contains"] = filters.state
        
        # Property type filters
        if filters.property_type:
            params["details__property_type__contains"] = filters.property_type
        if filters.property_class:
            params["property_class"] = filters.property_class
        
        # Status filter
        if filters.status:
            params["status__contains"] = filters.status
        
        # Square footage filters
        if filters.min_sqft:
            params["details__sqft__gte"] = filters.min_sqft
        if filters.max_sqft:
            params["details__sqft__lte"] = filters.max_sqft
        
        # Pagination (handled separately in search_properties)
        
        return params

    async def get_nearby_properties(
        self,
        property_id: int,
        radius_km: float = 5.0,
        limit: int = 5
    ) -> APIResponse:
        """
        Get properties near a specific property using the Django API.
        
        Args:
            property_id: Reference property ID
            radius_km: Search radius in kilometers
            limit: Maximum number of results
            
        Returns:
            API response with nearby properties
        """
        # First get the reference property to get its coordinates
        try:
            reference_property = await self.get_property_details(property_id)
            
            if not reference_property.map_data or not reference_property.map_data.latitude:
                raise APIServiceError("Reference property has no location data")
            
            # Use the Django API's filtering capabilities to search nearby
            # Note: This is a simplified implementation - the actual API may have geospatial search
            url = self.api_endpoints.listings
            params = {
                "page_size": limit,
                "detail": "simple"
                # Add geographical filtering parameters when available in Django API
            }
            
            data = await self._make_request("GET", url, params=params)
            response = APIResponse(**data)
            
            # Convert results to Listing objects
            response.results = [
                Listing(**item) if isinstance(item, dict) else item 
                for item in response.results
            ]
            
            return response
            
        except Exception as e:
            logger.error(f"Failed to get nearby properties: {e}")
            raise
    
    async def price_range_search(
        self, 
        min_price: Optional[float] = None, 
        max_price: Optional[float] = None
    ) -> APIResponse:
        """
        Search properties by price range.
        
        Args:
            min_price: Minimum price
            max_price: Maximum price
            
        Returns:
            API response with properties in price range
        """
        url = self.api_endpoints.price_range_search
        params = {}
        
        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price
        
        logger.info(f"Searching properties in price range ${min_price} - ${max_price}")
        
        try:
            data = await self._make_request("GET", url, params=params)
            response = APIResponse(**data)
            
            # Convert to Listing objects
            response.results = [
                Listing(**item) for item in response.results
            ]
            
            logger.info(f"Found {response.count} properties in price range")
            return response
            
        except Exception as e:
            logger.error(f"Failed to search by price range: {e}")
            raise
    
    async def get_filter_summary(
        self, 
        filters: Optional[SearchFilters] = None
    ) -> Dict[str, Any]:
        """
        Get summary statistics for filtered results.
        
        Args:
            filters: Search filters to apply
            
        Returns:
            Summary statistics dictionary
        """
        url = self.api_endpoints.filter_summary
        params = {}
        
        if filters:
            params = filters.to_query_params()
        
        logger.info("Getting filter summary")
        
        try:
            data = await self._make_request("GET", url, params=params)
            return data
            
        except Exception as e:
            logger.error(f"Failed to get filter summary: {e}")
            raise


class SyncPropertyAPIService:
    """Synchronous version of the API service for simple operations."""
    
    def __init__(self, base_url: Optional[str] = None, timeout: int = 30):
        """
        Initialize the sync API service.
        
        Args:
            base_url: Base URL for the API
            timeout: Request timeout in seconds
        """
        # Initialize settings with defaults for non-critical fields
        try:
            self.settings = Settings()
        except Exception:
            # Fallback to a minimal settings object with defaults
            class DefaultSettings:
                django_api_base_url = "http://localhost:8000"
            self.settings = DefaultSettings()
        
        try:
            self.api_endpoints = APIEndpoints(base_url=self.settings.django_api_base_url)
        except Exception:
            # Fallback to basic endpoints
            class DefaultEndpoints:
                listings = f"{self.settings.django_api_base_url}/listing/listings/"
                listing_detail = f"{self.settings.django_api_base_url}/listing/listings/"
                nearby_search = f"{self.settings.django_api_base_url}/listing/listings/"
                price_range_search = f"{self.settings.django_api_base_url}/listing/listings/"
                filter_summary = f"{self.settings.django_api_base_url}/listing/listings/"
            self.api_endpoints = DefaultEndpoints()
        
        self.base_url = base_url or self.settings.django_api_base_url
        self.timeout = timeout
    
    def _make_request(
        self, 
        method: str, 
        url: str, 
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make a synchronous HTTP request.
        
        Args:
            method: HTTP method
            url: Request URL
            params: Query parameters
            
        Returns:
            Response data as dictionary
        """
        try:
            logger.debug(f"Making sync {method} request to {url}")
            
            response = requests.request(
                method, 
                url, 
                params=params, 
                timeout=self.timeout
            )
            
            # Check for HTTP errors
            response.raise_for_status()
            
            # Parse JSON
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Sync API request failed: {e}")
            raise APIConnectionError(f"Request failed: {e}")
    
    def test_connection(self) -> bool:
        """
        Test if the API is accessible.
        
        Returns:
            True if API is accessible, False otherwise
        """
        try:
            url = self.api_endpoints.listings
            params = {"page_size": 1, "detail": "simple"}
            
            self._make_request("GET", url, params=params)
            logger.info("API connection test successful")
            return True
            
        except Exception as e:
            logger.warning(f"API connection test failed: {e}")
            return False


# Convenience function for async operations
async def get_property_api_service() -> PropertyAPIService:
    """Get an async property API service instance."""
    return PropertyAPIService()


# Convenience function for sync operations
def get_sync_property_api_service() -> SyncPropertyAPIService:
    """Get a sync property API service instance."""
    return SyncPropertyAPIService()
