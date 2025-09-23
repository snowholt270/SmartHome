# Django User Management System

A comprehensive user management system for Django with multiple authentication methods, 2FA, and email verification.

## Features

### 🔐 Authentication Methods
- **Email/Password**: Traditional email and password login
- **Username/Password**: Username and password login
- **Gmail OAuth**: Login with Google account
- **Apple ID**: Login with Apple account (when configured)

### 🛡️ Security Features
- **Email Verification**: Mandatory email verification before login
- **Two-Factor Authentication (2FA)**: TOTP-based 2FA with QR codes
- **Login Attempt Tracking**: Monitor and limit login attempts
- **Password Validation**: Strong password requirements
- **Session Management**: Secure session handling

### 👤 User Types
- **Buyer**: Property buyers
- **Seller**: Property sellers  
- **Real Estate Agent**: Licensed agents

### 📋 User Information
- **Basic Info**: First name, last name, email, user type
- **Profile Info**: Phone, address, professional details
- **Preferences**: Language, notification settings
- **Security**: 2FA settings, login history

## API Endpoints

### Authentication
- `POST /api/user/register/` - User registration
- `POST /api/user/login/` - User login
- `POST /api/user/logout/` - User logout
- `POST /api/user/social-login/` - Social login (Google/Apple)

### Email Verification
- `GET /api/user/verify-email/{token}/` - Verify email address
- `POST /api/user/resend-verification/` - Resend verification email

### Profile Management
- `GET /api/user/profile/` - Get user profile
- `PUT /api/user/profile/` - Update user profile
- `POST /api/user/change-password/` - Change password

### Two-Factor Authentication
- `GET /api/user/2fa/setup/` - Setup 2FA (get QR code)
- `POST /api/user/2fa/verify/` - Verify 2FA token
- `POST /api/user/2fa/disable/` - Disable 2FA

### Security
- `GET /api/user/login-attempts/` - View login attempts

## Models

### User Model
```python
class User(AbstractUser):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    user_type = models.CharField(choices=[('buyer', 'Buyer'), ('seller', 'Seller'), ('agent', 'Agent')])
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    is_2fa_enabled = models.BooleanField(default=False)
    google_id = models.CharField(max_length=100, blank=True, null=True)
    apple_id = models.CharField(max_length=100, blank=True, null=True)
```

### UserProfile Model
```python
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50)  # For agents
    company_name = models.CharField(max_length=200)   # For agents
    years_of_experience = models.PositiveIntegerField()  # For agents
    profile_image = models.ImageField(upload_to='profile_images/')
    notification_preferences = models.JSONField(default=dict)
```

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements_user_management.txt
```

### 2. Configure Settings
Add to your `settings.py`:
```python
INSTALLED_APPS = [
    # ... other apps
    'user_management',
]

AUTH_USER_MODEL = 'user_management.User'
```

### 3. Run Migrations
```bash
python manage.py makemigrations user_management
python manage.py migrate
```

### 4. Create Superuser
```bash
python manage.py createsuperuser
```

### 5. Configure Email (Production)
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

### 6. Configure Social Login (Optional)
```python
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
        'OAUTH_PKCE_ENABLED': True,
    }
}
```

## Usage Examples

### User Registration
```python
POST /api/user/register/
{
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "buyer",
    "password": "securepassword123",
    "password_confirm": "securepassword123"
}
```

### User Login
```python
POST /api/user/login/
{
    "email": "john@example.com",
    "password": "securepassword123",
    "remember_me": true
}
```

### Setup 2FA
```python
GET /api/user/2fa/setup/
# Returns QR code for authenticator app

POST /api/user/2fa/verify/
{
    "token": "123456"
}
```

### Update Profile
```python
PUT /api/user/profile/
{
    "profile": {
        "phone_number": "+1234567890",
        "city": "New York",
        "state": "NY",
        "country": "USA"
    }
}
```

## Security Considerations

1. **Email Verification**: All users must verify their email before login
2. **Password Strength**: Minimum 8 characters with validation
3. **Login Attempts**: Limited to 5 attempts with 5-minute timeout
4. **2FA**: Optional but recommended for sensitive accounts
5. **Session Security**: Secure session handling with proper logout

## Admin Interface

The system includes a comprehensive admin interface for:
- User management
- Profile management
- Email verification tracking
- 2FA settings
- Login attempt monitoring

Access at `/admin/` after creating a superuser.

## Testing

Test the API endpoints using:
- Django REST Framework browsable API
- Postman
- curl commands
- Frontend integration

## Support

For issues or questions, please refer to the Django documentation or create an issue in the project repository.
