# Internal API Endpoints Documentation

> **Internal API for AI Engine Communication**  
> Base URL: `http://localhost:8000/internal-api/`  
> Authentication: Internal Service Token  
> Content-Type: `application/json`

## 🔐 Authentication

All internal API endpoints require authentication using an internal service token. The token should be provided in the request headers:

```http
X-Internal-Token: your-internal-service-token
# OR
Authorization: Internal your-internal-service-token
```

## 📊 Health & Monitoring Endpoints

### 1. Health Check
**Endpoint:** `GET /internal-api/health/`  
**Description:** Comprehensive health check for internal services  
**Permissions:** IsInternalService  

**Response Schema:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-24T10:30:00Z",
  "service": "ai-engine",
  "django_version": "5.2",
  "database_status": "connected",
  "cache_status": "working",
  "memory_usage": {
    "rss_mb": 128.5,
    "vms_mb": 256.0,
    "percent": 12.3
  }
}
```

### 2. Ping
**Endpoint:** `GET /internal-api/ping/`  
**Description:** Simple connectivity test  
**Permissions:** IsInternalService  

**Response Schema:**
```json
{
  "message": "pong",
  "timestamp": "2025-09-24T10:30:00Z",
  "service": "ai-engine"
}
```

### 3. Version Information
**Endpoint:** `GET /internal-api/version/`  
**Description:** Get API version information  
**Permissions:** IsInternalService  

**Response Schema:**
```json
{
  "api_version": "1.0",
  "django_version": "5.2",
  "timestamp": "2025-09-24T10:30:00Z"
}
```

### 4. Service Statistics
**Endpoint:** `GET /internal-api/stats/`  
**Description:** Get comprehensive service statistics and monitoring data  
**Permissions:** IsInternalService  

**Response Schema:**
```json
{
  "timestamp": "2025-09-24T10:30:00Z",
  "requesting_service": "ai-engine",
  "active_services": [
    {
      "service_name": "ai-engine",
      "service_type": "ai_processing",
      "last_used": "2025-09-24T10:29:45Z",
      "created_at": "2025-09-24T08:00:00Z"
    }
  ],
  "api_call_summary": {
    "total_calls_last_hour": 150,
    "status_breakdown": {
      "200": 140,
      "404": 5,
      "500": 5
    },
    "average_duration_ms": 125.5,
    "period": "last_hour"
  },
  "rate_limit_status": [
    {
      "service_name": "ai-engine",
      "calls_this_minute": 10,
      "rate_limit": 100,
      "total_calls": 1500,
      "violations_count": 0,
      "last_call": "2025-09-24T10:29:45Z"
    }
  ],
  "system_metrics": {
    "active_users_count": 250,
    "total_api_calls": 15000,
    "active_services_count": 3
  }
}
```

## 👤 User Data Endpoints

### 5. Get User Data
**Endpoint:** `GET /internal-api/users/<user_id>/`  
**Description:** Retrieve comprehensive user data for AI processing  
**Permissions:** IsAuthenticated  

**URL Parameters:**
- `user_id` (integer): The ID of the user to retrieve data for

**Response Schema:**
```json
{
  "id": 123,
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "full_name": "John Doe",
  "user_type": "buyer",
  "is_email_verified": true,
  "is_phone_verified": false,
  "is_2fa_enabled": false,
  "last_login": "2025-09-24T09:00:00Z",
  "last_login_ip": "192.168.1.100",
  "created_at": "2025-09-01T12:00:00Z",
  "updated_at": "2025-09-24T09:00:00Z",
  "profile": {
    "phone_number": "+1234567890",
    "date_of_birth": "1990-01-01",
    "gender": "male",
    "address": "123 Main St",
    "city": "Toronto",
    "state": "Ontario",
    "country": "Canada",
    "postal_code": "M5V 3A8",
    "license_number": null,
    "company_name": null,
    "years_of_experience": null,
    "preferred_language": "en",
    "notification_preferences": {
      "email_notifications": true,
      "sms_notifications": false,
      "push_notifications": true
    }
  }
}
```

**Error Responses:**
- `404 Not Found`: User not found
- `403 Forbidden`: Insufficient permissions

## 🔍 Search History Endpoints

### 6. List/Create User Search History
**Endpoint:** `GET/POST /internal-api/search-histories/<user_id>/`  
**Description:** Retrieve or create search history entries for a specific user  
**Permissions:** IsAuthenticated  

#### GET Request
**URL Parameters:**
- `user_id` (integer): The ID of the user

**Response Schema:**
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "user": 123,
      "search_query": "3 bedroom house downtown Toronto",
      "search_filters": {
        "min_price": 500000,
        "max_price": 800000,
        "bedrooms": 3,
        "property_type": "house"
      },
      "results_count": 15,
      "platform_used": "telegram_bot",
      "session_id": "session_abc123",
      "created_at": "2025-09-24T10:00:00Z"
    }
  ]
}
```

#### POST Request
**Request Body Schema:**
```json
{
  "search_query": "2 bedroom condo near subway",
  "search_filters": {
    "min_price": 400000,
    "max_price": 600000,
    "bedrooms": 2,
    "property_type": "condo",
    "location": "downtown"
  },
  "results_count": 25,
  "platform_used": "telegram_bot",
  "session_id": "session_xyz789"
}
```

**Response Schema:**
```json
{
  "id": 2,
  "user": 123,
  "search_query": "2 bedroom condo near subway",
  "search_filters": {
    "min_price": 400000,
    "max_price": 600000,
    "bedrooms": 2,
    "property_type": "condo",
    "location": "downtown"
  },
  "results_count": 25,
  "platform_used": "telegram_bot",
  "session_id": "session_xyz789",
  "created_at": "2025-09-24T10:15:00Z"
}
```

## 🏠 Property Listing Integration

While not directly part of the internal API, the AI Engine can access property listings through the main API:

### Listing Endpoints (via main API)
- `GET /listing/listings/` - Get all property listings
- `GET /listing/listings/<id>/` - Get specific property listing
- `POST /listing/listings/` - Create new listing (for agents)
- `PUT/PATCH /listing/listings/<id>/` - Update listing (for agents)

## 🔒 Permission Classes Used

### IsInternalService
- Validates internal service tokens
- Checks endpoint permissions
- Enforces rate limits
- Tracks API usage

### IsAuthenticated
- Standard Django REST framework authentication
- Requires valid user session or token

### IsAIEngineService (Specific Permissions)
Allowed endpoints for AI Engine:
- `GET /users/profile/*`
- `PATCH /users/preferences/*`
- `POST /users/search-history/`
- `GET /listing/listings/`
- `GET /listing/listings/*`
- `POST /internal-api/ai/chat/`
- `GET /internal-api/ai/health/`

## 📝 Error Response Format

All endpoints follow a consistent error response format:

```json
{
  "error": "Error description",
  "message": "Detailed error message",
  "code": "ERROR_CODE",
  "timestamp": "2025-09-24T10:30:00Z"
}
```

**Common HTTP Status Codes:**
- `200 OK` - Success
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Invalid or missing authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

## 🚀 Usage Examples

### Python Example (for AI Engine)
```python
import requests

headers = {
    'X-Internal-Token': 'your-internal-service-token',
    'Content-Type': 'application/json'
}

# Health check
response = requests.get('http://localhost:8000/internal-api/health/', headers=headers)
print(response.json())

# Get user data
user_id = 123
response = requests.get(f'http://localhost:8000/internal-api/users/{user_id}/', headers=headers)
user_data = response.json()

# Create search history
search_data = {
    'search_query': '3 bedroom house',
    'search_filters': {'min_price': 500000, 'max_price': 800000},
    'results_count': 15,
    'platform_used': 'ai_engine',
    'session_id': 'ai_session_123'
}
response = requests.post(
    f'http://localhost:8000/internal-api/search-histories/{user_id}/',
    json=search_data,
    headers=headers
)
```

## 📊 Rate Limiting

Internal services are subject to rate limiting:
- **Default limit:** 100 requests per minute per service
- **Burst limit:** 20 requests per 10 seconds
- **Daily limit:** 10,000 requests per day

Rate limit headers are included in responses:
```http
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1695551400
X-RateLimit-Limit: 100
```

## 🔧 Configuration

Internal API configuration in Django settings:

```python
# Internal API Configuration
INTERNAL_API_VERSION = "1.0"
INTERNAL_API_BASE_URL = "http://localhost:8000/internal-api"
INTERNAL_API_SERVICE_TOKEN = "dev-service-token-12345"  # Change in production

# AI Engine specific settings
INTERNAL_API_KEY = "smarthome_internal_api_key_2024"
INTERNAL_API_SECRET_KEY = "smarthome_jwt_secret_key_2024"
```

---

**Note:** This documentation covers the internal API endpoints specifically designed for AI Engine communication. For user-facing APIs, refer to the main API documentation at `/api/docs/`.