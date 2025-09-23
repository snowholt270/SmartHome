# SmartHome User Management API Documentation

**Generated Date**: September 23, 2025  
**API Version**: 1.0  
**Base URL**: `/users/`

---

## 📋 Overview

This document provides comprehensive documentation for the SmartHome User Management API endpoints. The API handles user registration, authentication, profile management, and security features including two-factor authentication and email verification.

---

## 🔐 Authentication

All protected endpoints require a token in the Authorization header:
```
Authorization: Token <your_token_here>
```

---

## 🔗 API Endpoints

### 1. User Registration

#### **POST** `/users/register/`
**Purpose**: Register a new user account  
**Authentication**: None required  

**Request Schema**:
```json
{
  "username": "string",
  "email": "string (required)",
  "first_name": "string (required)",
  "last_name": "string (required)",
  "user_type": "buyer|seller|agent",
  "password": "string",
  "password_confirm": "string"
}
```

**Password Requirements**:
- Minimum 8 characters
- No spaces allowed
- Must contain uppercase letter
- Must contain lowercase letter
- Must contain number
- Must contain special character (!@#$%^&*(),.?":{}|<>)

**Response Schema** (201 Created):
```json
{
  "message": "User created successfully. Please check your email for verification.",
  "user_id": 123
}
```

**Error Responses**:
- `400 Bad Request`: User with email already exists
- `400 Bad Request`: Password validation errors
- `400 Bad Request`: Passwords don't match

---

### 2. User Login

#### **POST** `/users/login/`
**Purpose**: Authenticate user and receive access token  
**Authentication**: None required  

**Request Schema**:
```json
{
  "email": "string (required)",
  "password": "string (required)",
  "remember_me": "boolean (default: false)"
}
```

**Response Schema** (200 OK):
```json
{
  "message": "Login successful",
  "token": "auth_token_string",
  "user": {
    "id": 123,
    "username": "string",
    "email": "string",
    "first_name": "string",
    "last_name": "string",
    "user_type": "buyer|seller|agent",
    "is_email_verified": true,
    "is_phone_verified": false,
    "is_2fa_enabled": false,
    "profile": {
      "phone_number": "string",
      "date_of_birth": "YYYY-MM-DD",
      "gender": "male|female|other",
      "address": "string",
      "city": "string",
      "state": "string",
      "country": "string",
      "postal_code": "string",
      "license_number": "string",
      "company_name": "string",
      "years_of_experience": 5,
      "preferred_language": "en|fa",
      "notification_preferences": {},
      "profile_image": "url_string",
      "created_at": "2025-09-23T10:30:00Z",
      "updated_at": "2025-09-23T10:30:00Z"
    }
  }
}
```

**Error Responses**:
- `400 Bad Request`: Invalid email or password
- `400 Bad Request`: User account is disabled
- `400 Bad Request`: Please verify your email before logging in

**Features**:
- Login attempts are tracked with IP address and user agent
- Token is created or retrieved for session management
- Complete user profile included in response

---

### 3. User Logout

#### **POST** `/users/logout/`
**Purpose**: Logout user and invalidate token  
**Authentication**: Required (Token)  

**Response Schema** (200 OK):
```json
{
  "message": "Logged out successfully"
}
```

---

### 4. Email Verification

#### **POST** `/users/verify-email/<token>/`
**Purpose**: Verify user email address using verification token  
**Authentication**: None required  

**Response Schema** (200 OK):
```json
{
  "message": "Email verified successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Verification token has expired
- `400 Bad Request`: Invalid verification token

**Features**:
- Tokens expire after 7 days
- Tokens are single-use only
- User's `is_email_verified` flag is set to true upon successful verification

---

#### **POST** `/users/resend-verification/`
**Purpose**: Resend email verification to authenticated user  
**Authentication**: Required (Token)  

**Response Schema** (200 OK):
```json
{
  "message": "Verification email sent successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Email is already verified

---

### 5. User Profile Management

#### **GET** `/users/profile/`
**Purpose**: Retrieve authenticated user's profile  
**Authentication**: Required (Token)  

**Response Schema** (200 OK):
```json
{
  "id": 123,
  "username": "string",
  "email": "string",
  "first_name": "string",
  "last_name": "string",
  "user_type": "buyer|seller|agent",
  "is_email_verified": true,
  "is_phone_verified": false,
  "is_2fa_enabled": false,
  "profile": {
    "phone_number": "string",
    "date_of_birth": "YYYY-MM-DD",
    "gender": "male|female|other",
    "address": "string",
    "city": "string",
    "state": "string",
    "country": "string",
    "postal_code": "string",
    "license_number": "string",
    "company_name": "string",
    "years_of_experience": 5,
    "preferred_language": "en|fa",
    "notification_preferences": {},
    "profile_image": "url_string",
    "created_at": "2025-09-23T10:30:00Z",
    "updated_at": "2025-09-23T10:30:00Z"
  }
}
```

#### **PATCH** `/users/profile/`
**Purpose**: Update authenticated user's profile  
**Authentication**: Required (Token)  

**Request Schema** (partial updates allowed):
```json
{
  "first_name": "string",
  "last_name": "string",
  "user_type": "buyer|seller|agent",
  "profile": {
    "phone_number": "string",
    "date_of_birth": "YYYY-MM-DD",
    "gender": "male|female|other",
    "address": "string",
    "city": "string",
    "state": "string",
    "country": "string",
    "postal_code": "string",
    "license_number": "string",
    "company_name": "string",
    "years_of_experience": 5,
    "preferred_language": "en|fa",
    "notification_preferences": {}
  }
}
```

---

### 6. Password Management

#### **POST** `/users/change-password/`
**Purpose**: Change user password  
**Authentication**: Required (Token)  

**Request Schema**:
```json
{
  "old_password": "string",
  "new_password": "string",
  "new_password_confirm": "string"
}
```

**Response Schema** (200 OK):
```json
{
  "message": "Password changed successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Old password is incorrect
- `400 Bad Request`: New passwords don't match
- `400 Bad Request`: Password validation errors

---

### 7. Two-Factor Authentication

#### **GET** `/users/2fa/setup/`
**Purpose**: Get 2FA setup information (QR code and backup codes)  
**Authentication**: Required (Token)  

**Response Schema** (200 OK):
```json
{
  "qr_code": "base64_encoded_qr_image",
  "backup_codes": [],
  "secret_key": "string"
}
```

**Error Responses**:
- `400 Bad Request`: 2FA is already enabled

**Features**:
- Generates QR code for authenticator apps
- Creates backup codes for account recovery
- QR code includes service name "Smart Home"

---

#### **POST** `/users/2fa/verify/`
**Purpose**: Verify and enable 2FA with TOTP token  
**Authentication**: Required (Token)  

**Request Schema**:
```json
{
  "token": "123456"
}
```

**Response Schema** (200 OK):
```json
{
  "message": "2FA verified and enabled successfully"
}
```

**Error Responses**:
- `400 Bad Request`: 2FA is not set up
- `400 Bad Request`: Invalid 2FA token
- `400 Bad Request`: Token must be a 6-digit number

---

#### **POST** `/users/2fa/disable/`
**Purpose**: Disable 2FA for authenticated user  
**Authentication**: Required (Token)  

**Response Schema** (200 OK):
```json
{
  "message": "2FA disabled successfully"
}
```

**Error Responses**:
- `400 Bad Request`: 2FA is not enabled

---

### 8. Login History

#### **GET** `/users/login-attempts/`
**Purpose**: Get login attempt history for authenticated user  
**Authentication**: Required (Token)  

**Response Schema** (200 OK):
```json
[
  {
    "email": "user@example.com",
    "ip_address": "192.168.1.100",
    "user_agent": "Mozilla/5.0...",
    "success": true,
    "created_at": "2025-09-23T10:30:00Z"
  }
]
```

**Features**:
- Ordered by most recent first
- Includes both successful and failed attempts
- Tracks IP address and user agent for security

---

### 9. Social Login (Planned)

#### **POST** `/users/social-login/`
**Purpose**: Authenticate using Google or Apple  
**Authentication**: None required  
**Status**: Not implemented (returns 501 Not Implemented)  

**Request Schema**:
```json
{
  "access_token": "string",
  "provider": "google|apple"
}
```

**Current Response**:
```json
{
  "error": "google login not implemented yet"
}
```

---

## 🏗️ Data Models

### User Model Fields:
- `id`: Auto-incrementing primary key
- `username`: Unique username
- `email`: Unique email address (used for authentication)
- `first_name`: User's first name (required)
- `last_name`: User's last name (required)
- `user_type`: buyer|seller|agent (default: buyer)
- `is_email_verified`: Email verification status (default: true)
- `is_phone_verified`: Phone verification status (default: false)
- `is_2fa_enabled`: Two-factor authentication status (default: false)
- `created_at`: Account creation timestamp
- `updated_at`: Last modification timestamp
- `last_login_ip`: IP address of last login
- `google_id`: Google OAuth ID (optional)
- `apple_id`: Apple OAuth ID (optional)

### UserProfile Model Fields:
- `user`: One-to-one relationship with User
- `phone_number`: Phone number (optional)
- `date_of_birth`: Birth date (optional)
- `gender`: male|female|other (optional)
- `address`: Street address (optional)
- `city`: City name (optional)
- `state`: State/Province (optional)
- `country`: Country (optional)
- `postal_code`: ZIP/Postal code (optional)
- `license_number`: Real estate license (for agents)
- `company_name`: Company name (for agents)
- `years_of_experience`: Experience years (for agents)
- `preferred_language`: en|fa (default: en)
- `notification_preferences`: JSON field for preferences
- `profile_image`: Image upload field (optional)
- `created_at`: Profile creation timestamp
- `updated_at`: Last modification timestamp

---

## 🔒 Security Features

### Password Security:
- Strong password validation with multiple requirements
- Password hashing using Django's built-in system
- Old password verification for changes

### Email Verification:
- Mandatory email verification for new accounts
- Secure token generation with 7-day expiration
- Single-use verification tokens

### Two-Factor Authentication:
- TOTP-based 2FA using `pyotp` library
- QR code generation for authenticator apps
- Backup codes for account recovery
- Optional 2FA (user can enable/disable)

### Login Security:
- Login attempt tracking with IP and user agent
- Token-based session management
- Account lockout protection (user account can be disabled)

### API Security:
- Token-based authentication for protected endpoints
- CSRF protection for state-changing operations
- Input validation and sanitization

---

## 📊 Error Handling

### Standard HTTP Status Codes:
- `200 OK`: Successful request
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data or validation errors
- `401 Unauthorized`: Authentication required or invalid token
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error
- `501 Not Implemented`: Feature not yet implemented

### Error Response Format:
```json
{
  "error": "Error message description",
  "message": "Additional context (optional)"
}
```

---

## 🧪 Testing Examples

### Registration Example:
```bash
curl -X POST http://localhost:8000/users/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "buyer",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!"
  }'
```

### Login Example:
```bash
curl -X POST http://localhost:8000/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

### Profile Access Example:
```bash
curl -X GET http://localhost:8000/users/profile/ \
  -H "Authorization: Token your_token_here"
```

---

## 🔮 Future Enhancements

### Planned Features:
1. **Social Login**: Google and Apple OAuth integration
2. **Phone Verification**: SMS-based phone number verification
3. **Password Reset**: Email-based password reset functionality
4. **Account Deactivation**: User-initiated account deactivation
5. **Profile Image Upload**: Enhanced image handling with validation

### API Improvements:
1. **API Versioning**: Support for multiple API versions
2. **Rate Limiting**: Request throttling per user
3. **Pagination**: Paginated responses for list endpoints
4. **Filtering**: Advanced filtering options for user queries

---

**Documentation Status**: ✅ Complete  
**Last Updated**: September 23, 2025  
**API Version**: 1.0