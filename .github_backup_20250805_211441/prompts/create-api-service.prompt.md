---
mode: agent
description: Create API integration service for connecting bot to Django backend
tools: ['codebase', 'edit', 'create', 'terminal']
---

# API Integration Service Creation

Create a robust API integration service for connecting the Telegram bot to the Django backend API.

## Service Requirements

### 1. Core Functionality
- HTTP client with proper timeout and retry mechanisms
- Authentication token management
- Request/response logging and error handling
- Response caching for frequently accessed data
- Circuit breaker pattern for API reliability

### 2. Error Handling
- Comprehensive exception handling for all API scenarios
- Graceful degradation when API is unavailable
- User-friendly error messages
- Automatic retry with exponential backoff

### 3. Security
- Secure token storage and transmission
- Input validation and sanitization
- Rate limiting implementation
- SSL/TLS verification

### 4. Performance
- Async HTTP client for non-blocking operations
- Connection pooling
- Response compression support
- Efficient data serialization

## Implementation Template

```python
import asyncio
import aiohttp
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

@dataclass
class APIResponse:
    """Structured API response wrapper."""
    success: bool
    data: Optional[Dict[Any, Any]]
    error: Optional[str]
    status_code: Optional[int]

class SmartHomeAPI:
    """API service for SmartHome backend integration."""
    
    def __init__(self, base_url: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.api_token = api_token
        self._session: Optional[aiohttp.ClientSession] = None
        self._cache: Dict[str, Any] = {}
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self._get_session()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self._close_session()
        
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=30)
            self._session = aiohttp.ClientSession(
                timeout=timeout,
                headers={
                    'Authorization': f'Bearer {self.api_token}',
                    'Content-Type': 'application/json',
                    'User-Agent': 'SmartHome-TelegramBot/1.0'
                }
            )
        return self._session
        
    async def _close_session(self):
        """Close HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
            
    async def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        data: Optional[Dict] = None,
        params: Optional[Dict] = None
    ) -> APIResponse:
        """Make HTTP request with error handling."""
        url = f"{self.base_url}/api/{endpoint.lstrip('/')}"
        session = await self._get_session()
        
        try:
            async with session.request(
                method, url, json=data, params=params
            ) as response:
                response_data = await response.json() if response.content_type == 'application/json' else None
                
                if response.status == 200:
                    return APIResponse(True, response_data, None, response.status)
                else:
                    error_msg = f"API error: {response.status}"
                    logger.warning(f"{error_msg} - {url}")
                    return APIResponse(False, None, error_msg, response.status)
                    
        except asyncio.TimeoutError:
            logger.error(f"API timeout for {url}")
            return APIResponse(False, None, "Request timeout", None)
        except Exception as e:
            logger.error(f"API error for {url}: {e}")
            return APIResponse(False, None, str(e), None)
    
    # Implement specific API methods here
    async def get_listings(self, filters: Optional[Dict] = None) -> APIResponse:
        """Get property listings from backend."""
        return await self._make_request('GET', 'listings/', params=filters)
        
    async def get_listing_detail(self, listing_id: int) -> APIResponse:
        """Get detailed information for a specific listing."""
        return await self._make_request('GET', f'listings/{listing_id}/')
        
    # Add more API methods as needed
```

## What to Implement:

**API Base URL**: ${input:apiUrl:Backend API base URL (e.g., http://localhost:8000)}
**Required Endpoints**: ${input:endpoints:List of API endpoints needed (comma-separated)}
**Authentication Method**: ${input:authMethod:Authentication method (Bearer token, API key, etc.)}

## Expected Deliverables:

1. **API Service Class** - Complete implementation with all required methods
2. **Configuration Module** - Environment-based configuration management
3. **Unit Tests** - Comprehensive test suite with mocking
4. **Integration Examples** - Usage examples for bot handlers
5. **Documentation** - API service documentation and usage guide

## Integration Points:

- Reference existing backend API structure: [backend API docs](../../backend/Listing/README_API.md)
- Integrate with bot handlers in: [frontend/telegramBot](../../frontend/telegramBot)
- Follow project structure patterns: [project instructions](../copilot-instructions.md)
