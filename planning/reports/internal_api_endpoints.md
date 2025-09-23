# SmartHome Internal API Documentation

**Generated Date**: September 23, 2025  
**API Version**: 1.0  
**Base URL**: `/internal-api/`  
**Purpose**: Secure AI Engine ↔ Django Backend Communication

---

## 📋 Overview

The Internal API provides secure service-to-service communication endpoints specifically designed for the AI Engine to interact with the Django backend. These endpoints are protected by internal service tokens and include health monitoring, user data access, and system statistics.

---

## 🔐 Authentication

All internal API endpoints require an internal service token in the request headers:
```
Authorization: Internal-Token <service_token>
```

**Service Token Configuration**:
- **Development Token**: `dev-service-token-12345`
- **Production**: Use environment variable `INTERNAL_API_SERVICE_TOKEN`

---

## 🏥 Health & Monitoring Endpoints

### 1. Health Check

#### **GET** `/internal-api/health/`
**Purpose**: Comprehensive health check for AI Engine monitoring  
**Authentication**: Internal Service Token Required  

**Response Schema** (200 OK):
```json
{
  "status": "healthy",
  "timestamp": "2025-09-23T10:30:00Z",
  "service": "ai_engine",
  "django_version": "4.2.x",
  "database_status": "connected",
  "cache_status": "working",
  "memory_usage": {
    "rss_mb": 256.5,
    "vms_mb": 512.0,
    "percent": 12.3
  }
}
```

**Error Response** (500 Internal Server Error):
```json
{
  "status": "unhealthy",
  "timestamp": "2025-09-23T10:30:00Z",
  "error": "Database connection failed"
}
```

**Health Check Components**:
- **Database Connectivity**: Tests user model query
- **Cache Status**: Redis/memcache availability test
- **Memory Usage**: Process memory statistics (requires psutil)
- **Django Version**: Framework version information

---

### 2. Simple Connectivity Test

#### **GET** `/internal-api/ping/`
**Purpose**: Basic connectivity test for quick health checks  
**Authentication**: Internal Service Token Required  

**Response Schema** (200 OK):
```json
{
  "message": "pong",
  "timestamp": "2025-09-23T10:30:00Z",
  "service": "ai_engine"
}
```

---

### 3. Version Information

#### **GET** `/internal-api/version/`
**Purpose**: Get API and Django version information  
**Authentication**: Internal Service Token Required  

**Response Schema** (200 OK):
```json
{
  "api_version": "1.0",
  "django_version": "4.2.x",
  "timestamp": "2025-09-23T10:30:00Z"
}
```

---

### 4. Service Statistics

#### **GET** `/internal-api/stats/`
**Purpose**: Comprehensive service usage statistics and metrics  
**Authentication**: Internal Service Token Required  

**Response Schema** (200 OK):
```json
{
  "timestamp": "2025-09-23T10:30:00Z",
  "requesting_service": "ai_engine",
  "active_services": [
    {
      "service_name": "ai_engine",
      "service_type": "ai_engine",
      "last_used": "2025-09-23T10:29:00Z",
      "created_at": "2025-09-23T08:00:00Z"
    }
  ],
  "api_call_summary": {
    "total_calls_last_hour": 45,
    "status_breakdown": {
      "success": 42,
      "error": 2,
      "unauthorized": 1
    },
    "average_duration_ms": 125.5,
    "period": "last_hour"
  },
  "rate_limit_status": [
    {
      "service_name": "ai_engine",
      "calls_this_minute": 3,
      "rate_limit": 100,
      "total_calls": 1250,
      "violations_count": 0,
      "last_call": "2025-09-23T10:29:30Z"
    }
  ],
  "system_metrics": {
    "active_users_count": 150,
    "total_api_calls": 25000,
    "active_services_count": 1
  }
}
```

**Statistics Include**:
- **Active Services**: All registered internal services
- **API Call Summary**: Hourly usage statistics
- **Rate Limit Status**: Current usage vs limits
- **System Metrics**: Overall system health indicators

---

## 👤 User Data Access

### 1. Get User Data

#### **GET** `/internal-api/users/<user_id>/`
**Purpose**: Retrieve user data for AI Engine processing  
**Authentication**: AI Engine Service Token Required  

**Response Schema** (200 OK):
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
  "last_login": "2025-09-23T10:30:00Z",
  "last_login_ip": "192.168.1.100",
  "created_at": "2025-09-01T12:00:00Z",
  "updated_at": "2025-09-23T10:30:00Z",
  "profile": {
    "phone_number": "+1234567890",
    "date_of_birth": "1990-01-01",
    "gender": "male",
    "address": "123 Main St",
    "city": "Anytown",
    "state": "State",
    "country": "Country",
    "postal_code": "12345",
    "license_number": null,
    "company_name": null,
    "years_of_experience": null,
    "preferred_language": "en",
    "notification_preferences": {}
  }
}
```

**Error Responses**:
- `404 Not Found`: User not found
- `404 Not Found`: User profile not found

**Performance Features**:
- **Optimized Queries**: Uses `select_related("profile")` for efficiency
- **Field Selection**: Only fetches required fields with `.only()`
- **Single Query**: User and profile data retrieved in one database hit

---

## 🏗️ Internal Service Models

### InternalServiceToken Model:
- `id`: UUID primary key
- `service_name`: Unique service identifier
- `service_type`: ai_engine|analytics|notification|cache_manager
- `token`: 64-character authentication token
- `description`: Service description
- `is_active`: Token active status
- `allowed_endpoints`: List of permitted endpoint patterns
- `rate_limit_per_minute`: Request throttling (default: 100)
- `created_at`: Token creation timestamp
- `created_by`: Admin who created the token
- `last_used`: Last usage timestamp
- `expires_at`: Optional expiration date

### InternalAPICall Model (Logging):
- `id`: UUID primary key
- `service_token`: Reference to service that made the call
- `endpoint`: API endpoint called
- `method`: HTTP method (GET, POST, etc.)
- `request_data`: Request payload (truncated if large)
- `request_size`: Request size in bytes
- `status`: success|error|unauthorized|rate_limited|timeout
- `status_code`: HTTP status code
- `response_data`: Response payload (truncated if large)
- `response_size`: Response size in bytes
- `duration_ms`: Request duration in milliseconds
- `created_at`: Call timestamp
- `error_message`: Error details if failed
- `traceback`: Full error traceback for debugging

### InternalRateLimit Model:
- `service_token`: One-to-one with service token
- `current_minute`: Current minute being tracked
- `calls_this_minute`: Calls in current minute
- `total_calls`: Total calls ever made
- `last_call_at`: Last call timestamp
- `violations_count`: Rate limit violations
- `last_violation_at`: Last violation timestamp

---

## 🔒 Security & Permissions

### Permission Classes:
- **IsInternalService**: Base permission for all internal endpoints
- **IsAIEngineService**: Specific permission for AI Engine endpoints

### Rate Limiting:
- **Default Limit**: 100 requests per minute per service
- **Tracking**: Per-minute rolling window
- **Violations**: Logged and counted for monitoring
- **Response**: HTTP 429 when limit exceeded

### Request Logging:
- **All Calls**: Every internal API call is logged
- **Performance Tracking**: Duration and payload size monitoring
- **Error Tracking**: Full traceback for failed requests
- **Data Truncation**: Large payloads truncated to prevent database bloat (10KB limit)

---

## 🔄 Service Integration Patterns

### AI Engine → Django Flow:
1. **Authentication**: AI Engine presents internal service token
2. **Request Processing**: Django validates token and permissions
3. **Data Retrieval**: Optimized database queries with proper joins
4. **Response Generation**: Structured JSON response with user data
5. **Logging**: Call logged with performance metrics and status
6. **Rate Limiting**: Request counted against service limits

### Error Handling:
```python
# Example error response format
{
  "error": "User not found",
  "user_id": 123,
  "timestamp": "2025-09-23T10:30:00Z"
}
```

### Performance Optimization:
- **Database Optimization**: `select_related` and `only()` for efficient queries
- **Field Selection**: Only fetch required fields to minimize data transfer
- **Connection Pooling**: Django's database connection management
- **Caching Ready**: Prepared for Redis integration

---

## 📊 Monitoring & Observability

### Health Monitoring:
- **System Health**: Database, cache, and memory status
- **Service Status**: Active services and their last usage
- **Performance Metrics**: Average response times and throughput

### Usage Analytics:
- **Call Volume**: Hourly and total request counts
- **Success Rates**: Success vs error ratio tracking
- **Performance Trends**: Response time analysis
- **Rate Limit Monitoring**: Usage vs limits tracking

### Error Tracking:
- **Categorized Errors**: Success, error, unauthorized, rate_limited, timeout
- **Error Details**: Full error messages and tracebacks
- **Failure Analysis**: Common failure patterns and resolution

---

## 🧪 Testing Examples

### Health Check Test:
```bash
curl -X GET http://localhost:8000/internal-api/health/ \
  -H "Authorization: Internal-Token dev-service-token-12345"
```

### User Data Access Test:
```bash
curl -X GET http://localhost:8000/internal-api/users/123/ \
  -H "Authorization: Internal-Token dev-service-token-12345"
```

### Service Stats Test:
```bash
curl -X GET http://localhost:8000/internal-api/stats/ \
  -H "Authorization: Internal-Token dev-service-token-12345"
```

---

## ⚙️ Configuration

### Django Settings:
```python
# Internal API Configuration
INTERNAL_API_VERSION = "1.0"
INTERNAL_API_BASE_URL = "http://localhost:8000/internal-api"
INTERNAL_API_SERVICE_TOKEN = "dev-service-token-12345"  # Change in production
INTERNAL_API_KEY = os.getenv('INTERNAL_API_KEY', 'smarthome_internal_api_key_2024')
INTERNAL_API_SECRET_KEY = os.getenv('INTERNAL_API_SECRET_KEY', 'smarthome_jwt_secret_key_2024')
```

### Logging Configuration:
```python
LOGGING = {
    'loggers': {
        'internal_api': {
            'handlers': ['internal_api', 'console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
    'handlers': {
        'internal_api': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'internal_api.log',
            'formatter': 'verbose',
        },
    },
}
```

---

## 🔮 Future Enhancements

### Planned Features:
1. **Search History API**: User search pattern tracking for AI personalization
2. **User Preferences API**: Enhanced preference management for AI recommendations
3. **Batch Operations**: Bulk user data retrieval for performance
4. **Webhook Support**: Real-time notifications to AI Engine
5. **Analytics API**: Advanced usage analytics and reporting

### Performance Improvements:
1. **Caching Layer**: Redis caching for frequently accessed data
2. **Database Optimization**: Advanced query optimization and indexing
3. **Async Processing**: Background task processing for heavy operations
4. **Metrics Integration**: Prometheus metrics for advanced monitoring

---

**Documentation Status**: ✅ Complete  
**Last Updated**: September 23, 2025  
**API Version**: 1.0  
**Security Level**: Internal Services Only