# Authentication Service

A comprehensive authentication service for Flutter that communicates with Django backend API.

## Features

### 🔐 Authentication Methods
- **Email/Password Login**: Traditional email and password authentication
- **Username/Password Login**: Username and password authentication
- **Social Login**: Google and Apple (ready for implementation)
- **User Registration**: Complete registration with user type selection

### 👤 User Types
- **Buyer**: Property buyers
- **Seller**: Property sellers  
- **Real Estate Agent**: Licensed agents with additional professional fields

### 🛡️ Security Features
- **Email Verification**: Required before login
- **Two-Factor Authentication (2FA)**: TOTP-based 2FA support
- **Token-based Authentication**: Secure API communication
- **Local Storage**: Secure token and user data storage
- **Session Management**: Automatic token refresh and logout

### 📋 User Information
- **Basic Info**: First name, last name, email, user type
- **Profile Info**: Phone, address, professional details
- **Account Status**: Email verification, 2FA status
- **Preferences**: Language, notification settings

## API Integration

### Backend Communication
The service communicates with Django REST API at `http://127.0.0.1:8000/api/user/`:

- `POST /register/` - User registration
- `POST /login/` - User login
- `POST /logout/` - User logout
- `GET /profile/` - Get user profile
- `PUT /profile/` - Update user profile
- `GET /verify-email/{token}/` - Email verification
- `POST /resend-verification/` - Resend verification email
- `GET /2fa/setup/` - Setup 2FA
- `POST /2fa/verify/` - Verify 2FA
- `POST /2fa/disable/` - Disable 2FA

## Usage

### Initialize Service
```dart
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await AuthService.instance.initialize();
  runApp(MyApp());
}
```

### Check Authentication Status
```dart
if (AuthService.instance.isLoggedIn) {
  // User is authenticated
  final user = AuthService.instance.currentUser;
} else {
  // User is not authenticated
}
```

### User Registration
```dart
final result = await AuthService.instance.register(
  username: 'john_doe',
  email: 'john@example.com',
  firstName: 'John',
  lastName: 'Doe',
  userType: 'buyer',
  password: 'securepassword123',
  passwordConfirm: 'securepassword123',
);

if (result.success) {
  if (result.requiresEmailVerification) {
    // Show email verification message
  }
} else {
  // Handle registration error
  print(result.error);
}
```

### User Login
```dart
final result = await AuthService.instance.login(
  email: 'john@example.com',
  password: 'securepassword123',
  rememberMe: true,
);

if (result.success) {
  if (result.requires2FA) {
    // Show 2FA verification
  } else {
    // Login successful
    final user = result.user;
  }
} else {
  // Handle login error
  print(result.error);
}
```

### Update Profile
```dart
final result = await AuthService.instance.updateProfile(
  firstName: 'John',
  lastName: 'Doe',
  phoneNumber: '+1234567890',
  city: 'New York',
  state: 'NY',
  country: 'USA',
  licenseNumber: 'RE123456', // For agents
  companyName: 'ABC Real Estate', // For agents
  yearsOfExperience: 5, // For agents
);

if (result.success) {
  // Profile updated successfully
} else {
  // Handle update error
  print(result.error);
}
```

### User Logout
```dart
await AuthService.instance.logout();
// User is now logged out
```

## Data Models

### User Data Structure
```dart
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "buyer",
  "is_email_verified": true,
  "is_phone_verified": false,
  "is_2fa_enabled": false,
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T12:00:00Z",
  "profile": {
    "phone_number": "+1234567890",
    "address": "123 Main St",
    "city": "New York",
    "state": "NY",
    "country": "USA",
    "license_number": "RE123456", // For agents
    "company_name": "ABC Real Estate", // For agents
    "years_of_experience": 5, // For agents
    "notification_preferences": {}
  }
}
```

### AuthResult Structure
```dart
class AuthResult {
  final bool success;
  final String? message;
  final String? error;
  final Map<String, dynamic>? user;
  final bool requiresEmailVerification;
  final bool requires2FA;
  final String? token;
}
```

## Error Handling

The service provides comprehensive error handling:

- **Network Errors**: Connection timeouts, server errors
- **Validation Errors**: Invalid email, weak password, missing fields
- **Authentication Errors**: Invalid credentials, expired tokens
- **Server Errors**: API errors, database errors

## Security Considerations

1. **Token Storage**: Tokens are stored securely using SharedPreferences
2. **HTTPS**: All API calls should use HTTPS in production
3. **Token Expiration**: Automatic token refresh and logout on expiration
4. **Input Validation**: Client-side validation for all inputs
5. **Error Messages**: Safe error messages that don't expose sensitive information

## Integration with UI

### Login Page
- Email/username and password fields
- Registration form with user type selection
- Social login buttons (Google, Apple)
- Remember me checkbox
- Form validation and error handling

### Profile Page
- View and edit user information
- Professional information for agents
- Account status display
- Sign out functionality
- Profile image upload (future feature)

### Navigation
- Account button in header navigates to appropriate page
- Login page for unauthenticated users
- Profile page for authenticated users
- Automatic navigation after successful login/registration

## Future Enhancements

1. **Social Login**: Google and Apple OAuth implementation
2. **2FA Setup**: QR code generation and verification
3. **Profile Images**: Image upload and management
4. **Push Notifications**: Notification preferences
5. **Offline Support**: Local data caching
6. **Biometric Authentication**: Fingerprint/Face ID support
7. **Password Reset**: Forgot password functionality
8. **Account Deletion**: Account deletion with confirmation

## Testing

Test the authentication service using:
- Unit tests for service methods
- Widget tests for UI components
- Integration tests with backend API
- Manual testing with different user types

## Support

For issues or questions about the authentication service, please refer to the Django backend documentation or create an issue in the project repository.
