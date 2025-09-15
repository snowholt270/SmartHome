import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

/// Authentication service for managing user login/logout and profile
/// Communicates with Django backend API
class AuthService {
  static const String _baseUrl = 'http://127.0.0.1:8000/user';
  static const String _tokenKey = 'auth_token';
  static const String _userKey = 'user_data';

  static AuthService? _instance;
  static AuthService get instance => _instance ??= AuthService._();
  
  AuthService._();

  String? _token;
  Map<String, dynamic>? _user;

  /// Initialize the auth service
  Future<void> initialize() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString(_tokenKey);
    final userString = prefs.getString(_userKey);
    if (userString != null) {
      _user = jsonDecode(userString);
    }
  }

  /// Check if user is logged in
  bool get isLoggedIn => _token != null && _user != null;

  /// Get current user data
  Map<String, dynamic>? get currentUser => _user;

  /// Get auth token
  String? get token => _token;

  /// User registration
  Future<AuthResult> register({
    required String username,
    required String email,
    required String firstName,
    required String lastName,
    required String userType,
    required String password,
    required String passwordConfirm,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/register/'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'username': username,
          'email': email,
          'first_name': firstName,
          'last_name': lastName,
          'user_type': userType,
          'password': password,
          'password_confirm': passwordConfirm,
        }),
      );

      if (response.statusCode == 201) {
        final data = jsonDecode(response.body);
        return AuthResult.success(
          message: data['message'] ?? 'Registration successful',
          requiresEmailVerification: true,
        );
      } else {
        final error = jsonDecode(response.body);
        return AuthResult.error(
          error['message'] ?? 'Registration failed',
        );
      }
    } catch (e) {
      return AuthResult.error('Network error: ${e.toString()}');
    }
  }

  /// User login
  Future<AuthResult> login({
    required String email,
    required String password,
    bool rememberMe = false,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/login/'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'email': email,
          'password': password,
          'remember_me': rememberMe,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        
        await _saveAuthData(data['token'], data['user']);
        return AuthResult.success(
          message: data['message'] ?? 'Login successful',
          user: data['user'],
        );
      } else {
        final error = jsonDecode(response.body);
        return AuthResult.error(
          error['message'] ?? 'Login failed',
        );
      }
    } catch (e) {
      return AuthResult.error('Network error: ${e.toString()}');
    }
  }

  /// User logout
  Future<void> logout() async {
    if (_token != null) {
      try {
        await http.post(
          Uri.parse('$_baseUrl/logout/'),
          headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Token $_token',
          },
        );
      } catch (e) {
        // Ignore logout errors
      }
    }
    
    await _clearAuthData();
  }

  /// Get user profile
  Future<AuthResult> getProfile() async {
    if (_token == null) {
      return AuthResult.error('Not authenticated');
    }

    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/profile/'),
        headers: {
          'Authorization': 'Token $_token',
        },
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return AuthResult.success(user: data);
      } else {
        return AuthResult.error('Failed to fetch profile');
      }
    } catch (e) {
      return AuthResult.error('Network error: ${e.toString()}');
    }
  }

  /// Update user profile
  Future<AuthResult> updateProfile({
    String? firstName,
    String? lastName,
    String? phoneNumber,
    String? address,
    String? city,
    String? state,
    String? country,
    String? licenseNumber,
    String? companyName,
    int? yearsOfExperience,
  }) async {
    if (_token == null) {
      return AuthResult.error('Not authenticated');
    }

    try {
      final profileData = <String, dynamic>{};
      
      if (firstName != null) profileData['first_name'] = firstName;
      if (lastName != null) profileData['last_name'] = lastName;
      if (phoneNumber != null) profileData['phone_number'] = phoneNumber;
      if (address != null) profileData['address'] = address;
      if (city != null) profileData['city'] = city;
      if (state != null) profileData['state'] = state;
      if (country != null) profileData['country'] = country;
      if (licenseNumber != null) profileData['license_number'] = licenseNumber;
      if (companyName != null) profileData['company_name'] = companyName;
      if (yearsOfExperience != null) profileData['years_of_experience'] = yearsOfExperience;

      final response = await http.put(
        Uri.parse('$_baseUrl/profile/'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Token $_token',
        },
        body: jsonEncode({
          'first_name': firstName,
          'last_name': lastName,
          'profile': profileData,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        await _saveAuthData(_token!, data);
        return AuthResult.success(
          message: 'Profile updated successfully',
          user: data,
        );
      } else {
        final error = jsonDecode(response.body);
        return AuthResult.error(
          error['message'] ?? 'Failed to update profile',
        );
      }
    } catch (e) {
      return AuthResult.error('Network error: ${e.toString()}');
    }
  }

  /// Save authentication data to local storage
  Future<void> _saveAuthData(String token, Map<String, dynamic> user) async {
    _token = token;
    _user = user;
    
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_tokenKey, token);
    await prefs.setString(_userKey, jsonEncode(user));
  }

  /// Clear authentication data from local storage
  Future<void> _clearAuthData() async {
    _token = null;
    _user = null;
    
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_tokenKey);
    await prefs.remove(_userKey);
  }

  /// Get user type display name
  String getUserTypeDisplay(String userType) {
    switch (userType) {
      case 'buyer':
        return 'Buyer';
      case 'seller':
        return 'Seller';
      case 'agent':
        return 'Real Estate Agent';
      default:
        return userType;
    }
  }
}

/// Result class for authentication operations
class AuthResult {
  final bool success;
  final String? message;
  final String? error;
  final Map<String, dynamic>? user;
  final bool requiresEmailVerification;
  final bool requires2FA;
  final String? token;

  AuthResult._({
    required this.success,
    this.message,
    this.error,
    this.user,
    this.requiresEmailVerification = false,
    this.requires2FA = false,
    this.token,
  });

  factory AuthResult.success({
    String? message,
    Map<String, dynamic>? user,
    bool requiresEmailVerification = false,
    bool requires2FA = false,
    String? token,
  }) {
    return AuthResult._(
      success: true,
      message: message,
      user: user,
      requiresEmailVerification: requiresEmailVerification,
      requires2FA: requires2FA,
      token: token,
    );
  }

  factory AuthResult.error(String error) {
    return AuthResult._(
      success: false,
      error: error,
    );
  }
}
