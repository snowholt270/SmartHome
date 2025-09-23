# Internal API Documentation for IsAIEngineService

## Overview
This internal API provides secure access to user management data for the IsAIEngineService. It includes authentication, user CRUD operations, and profile management.

## Authentication
The API uses API key authentication via the `X-Internal-API-Key` header.

### API Key
- **Header**: `X-Internal-API-Key`
- **Value**: `smarthome_internal_api_key_2024` (default)
- **Environment Variable**: `INTERNAL_API_KEY`

## Base URL
```
http://127.0.0.1:8000/internal-api/users/
```

## Endpoints

### 1. Health Check
**GET** `/health/`

Check if the internal API is running.

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
```

**Response:**
```json
{
  "status": "healthy",
  "service": "user_management_internal_api",
  "version": "1.0.0"
}
```

### 2. Get User List
**GET** `/users/`

Get a list of users with optional filtering and pagination.

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
```

**Query Parameters:**
- `tier` (optional): Filter by user tier (buyer, seller, agent)
- `is_verified` (optional): Filter by verification status (true/false)
- `is_active` (optional): Filter by active status (true/false)
- `search` (optional): Search in username, email, first_name, last_name
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 20)

**Response:**
```json
{
  "users": [
    {
      "id": 123,
      "username": "johndoe",
      "email": "john@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "is_active": true,
      "is_email_verified": true,
      "profile": {
        "tier": "buyer",
        "phone_number": "+1234567890",
        "is_verified": true,
        "last_activity": "2025-01-21T10:30:00Z"
      }
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_count": 1,
    "has_next": false,
    "has_previous": false
  }
}
```

### 3. Get User Detail
**GET** `/users/{user_id}/`

Get detailed information about a specific user.

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
```

**Response:**
```json
{
  "user_id": 123,
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "is_active": true,
  "is_email_verified": true,
  "is_2fa_enabled": false,
  "date_joined": "2025-01-21T10:30:00Z",
  "last_login": "2025-01-21T10:30:00Z",
  "profile": {
    "tier": "buyer",
    "phone_number": "+1234567890",
    "is_verified": true,
    "last_activity": "2025-01-21T10:30:00Z",
    "bio": "Real estate enthusiast",
    "profile_picture_url": "https://example.com/avatar.jpg",
    "preferred_language": "en",
    "timezone": "UTC",
    "date_of_birth": "1990-01-01",
    "address": "123 Main St",
    "city": "New York",
    "state": "NY",
    "country": "US",
    "postal_code": "10001",
    "notification_preferences": {},
    "privacy_settings": {},
    "created_at": "2025-01-21T10:30:00Z",
    "updated_at": "2025-01-21T10:30:00Z"
  }
}
```

### 4. Create User
**POST** `/users/create/`

Create a new user.

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
Content-Type: application/json
```

**Request Body:**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "password": "SecurePass123!",
  "is_active": true,
  "is_email_verified": true,
  "is_2fa_enabled": false,
  "profile": {
    "tier": "buyer",
    "phone_number": "+1234567890",
    "is_verified": true,
    "bio": "Real estate enthusiast"
  }
}
```

**Response:**
```json
{
  "user_id": 123,
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "is_active": true,
  "is_email_verified": true,
  "is_2fa_enabled": false,
  "profile": {
    "tier": "buyer",
    "phone_number": "+1234567890",
    "is_verified": true,
    "last_activity": null
  }
}
```

### 5. Update User
**PUT/PATCH** `/users/{user_id}/update/`

Update user information. Use PATCH for partial updates.

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
Content-Type: application/json
```

**Request Body (PATCH example):**
```json
{
  "first_name": "Updated",
  "last_name": "Name",
  "profile": {
    "tier": "seller",
    "phone_number": "+9876543210",
    "is_verified": true
  }
}
```

**Response:**
```json
{
  "user_id": 123,
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "Updated",
  "last_name": "Name",
  "is_active": true,
  "is_email_verified": true,
  "is_2fa_enabled": false,
  "profile": {
    "tier": "seller",
    "phone_number": "+9876543210",
    "is_verified": true,
    "last_activity": "2025-01-21T10:30:00Z"
  }
}
```

### 6. Delete User (Soft Delete)
**DELETE** `/users/{user_id}/delete/`

Soft delete a user (set is_active=False).

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
```

**Response:**
```json
{
  "message": "User deactivated successfully",
  "user_id": 123
}
```

### 7. Get User by Email
**GET** `/users/by-email/?email={email}`

Get user information by email address.

**Headers:**
```
X-Internal-API-Key: smarthome_internal_api_key_2024
```

**Query Parameters:**
- `email` (required): User's email address

**Response:**
```json
{
  "user_id": 123,
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "is_active": true,
  "is_email_verified": true,
  "is_2fa_enabled": false,
  "profile": {
    "tier": "buyer",
    "phone_number": "+1234567890",
    "is_verified": true,
    "last_activity": "2025-01-21T10:30:00Z"
  }
}
```

## Error Responses

### 401 Unauthorized
```json
{
  "error": "Invalid or missing internal API key",
  "code": "INVALID_API_KEY"
}
```

### 400 Bad Request
```json
{
  "error": "Validation failed",
  "details": {
    "email": ["This field is required."],
    "password": ["This password is too short."]
  }
}
```

### 404 Not Found
```json
{
  "error": "User not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Failed to retrieve user data",
  "details": "Database connection error"
}
```

## Usage Examples

### Python Example
```python
import requests

# Configuration
BASE_URL = "http://127.0.0.1:8000/internal-api/users"
API_KEY = "smarthome_internal_api_key_2024"

headers = {
    "X-Internal-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# Get user by ID
response = requests.get(f"{BASE_URL}/users/123/", headers=headers)
user_data = response.json()

# Create new user
new_user = {
    "username": "newuser",
    "email": "newuser@example.com",
    "first_name": "New",
    "last_name": "User",
    "password": "SecurePass123!",
    "profile": {
        "tier": "buyer",
        "phone_number": "+1234567890"
    }
}
response = requests.post(f"{BASE_URL}/users/create/", headers=headers, json=new_user)
```

### cURL Example
```bash
# Health check
curl -H "X-Internal-API-Key: smarthome_internal_api_key_2024" \
     http://127.0.0.1:8000/internal-api/users/health/

# Get user by ID
curl -H "X-Internal-API-Key: smarthome_internal_api_key_2024" \
     http://127.0.0.1:8000/internal-api/users/users/123/

# Create user
curl -X POST \
     -H "X-Internal-API-Key: smarthome_internal_api_key_2024" \
     -H "Content-Type: application/json" \
     -d '{"username":"testuser","email":"test@example.com","first_name":"Test","last_name":"User","password":"TestPass123!"}' \
     http://127.0.0.1:8000/internal-api/users/users/create/
```

## Security Notes

1. **API Key Protection**: Keep the internal API key secure and rotate it regularly
2. **HTTPS**: Use HTTPS in production environments
3. **Rate Limiting**: Consider implementing rate limiting for production use
4. **Logging**: Monitor API usage and log all requests
5. **Environment Variables**: Use environment variables for sensitive configuration

## Testing

Run the test script to verify all endpoints:
```bash
cd backend
python test_internal_api.py
```
