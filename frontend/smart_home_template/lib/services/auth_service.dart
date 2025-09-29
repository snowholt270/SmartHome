import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../config/environment_config.dart';
import '../models/auth/auth_result.dart';
import '../models/user/user_account.dart';
import '../models/user/user_profile.dart';
import '../models/user/user_role.dart';

/// Authentication service for managing user login/logout and profile.
class AuthService {
  AuthService({
    required SharedPreferences preferences,
    required EnvironmentConfig config,
    http.Client? httpClient,
  }) : _preferences = preferences,
       _config = config,
       _client = httpClient ?? http.Client();

  static const String _tokenKey = 'auth_token';
  static const String _userKey = 'user_data';

  final SharedPreferences _preferences;
  final EnvironmentConfig _config;
  final http.Client _client;

  String? _token;
  UserAccount? _user;

  /// Initialize the auth service
  Future<void> initialize() async {
    _token = _preferences.getString(_tokenKey);
    final userString = _preferences.getString(_userKey);
    if (userString != null) {
      try {
        final json = jsonDecode(userString);
        if (json is Map<String, dynamic>) {
          _user = UserAccount.fromJson(json);
        }
      } catch (_) {
        await _preferences.remove(_userKey);
      }
    }
  }

  /// Check if user is logged in
  bool get isLoggedIn => _token != null && _user != null;

  /// Get current user data
  UserAccount? get currentUser => _user;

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
      final response = await _client.post(
        _registerUri,
        headers: _jsonHeaders(),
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
        final data = _decodeBody(response.body);
        return AuthResult.success(
          message: data['message'] as String? ?? 'Registration successful',
          requiresEmailVerification: true,
        );
      } else {
        final error = _decodeBody(response.body);
        return AuthResult.error(
          error['message'] as String? ?? 'Registration failed',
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
      final response = await _client.post(
        _loginUri,
        headers: _jsonHeaders(),
        body: jsonEncode({
          'email': email,
          'password': password,
          'remember_me': rememberMe,
        }),
      );

      if (response.statusCode == 200) {
        final data = _decodeBody(response.body);
        final token = data['token'] as String?;
        final userJson = data['user'] as Map<String, dynamic>?;

        if (token == null || userJson == null) {
          return AuthResult.error('Unexpected response from server');
        }

        final user = UserAccount.fromJson(userJson);
        await _saveAuthData(token, user);
        return AuthResult.success(
          message: data['message'] as String? ?? 'Login successful',
          user: user,
          token: token,
          requiresEmailVerification:
              data['requires_email_verification'] == true,
          requiresTwoFactor: data['requires_2fa'] == true,
        );
      } else {
        final error = _decodeBody(response.body);
        return AuthResult.error(error['message'] as String? ?? 'Login failed');
      }
    } catch (e) {
      return AuthResult.error('Network error: ${e.toString()}');
    }
  }

  /// User logout
  Future<void> logout() async {
    if (_token != null) {
      try {
        await _client.post(
          _logoutUri,
          headers: _jsonHeaders(includeAuth: true),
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
      final response = await _client.get(
        _profileUri,
        headers: _jsonHeaders(includeAuth: true),
      );

      if (response.statusCode == 200) {
        final data = _decodeBody(response.body);
        final user = UserAccount.fromJson(data);
        if (_token != null) {
          await _saveAuthData(_token!, user);
        } else {
          _user = user;
        }
        return AuthResult.success(user: user);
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
      final payload = <String, dynamic>{};

      if (firstName != null) payload['first_name'] = firstName;
      if (lastName != null) payload['last_name'] = lastName;

      final profileUpdate = UserProfile(
        phoneNumber: phoneNumber,
        address: address,
        city: city,
        state: state,
        country: country,
        licenseNumber: licenseNumber,
        companyName: companyName,
        yearsOfExperience: yearsOfExperience,
      ).toJson();

      if (profileUpdate.isNotEmpty) {
        payload['profile'] = profileUpdate;
      }

      final response = await _client.put(
        _profileUri,
        headers: _jsonHeaders(includeAuth: true),
        body: jsonEncode(payload),
      );

      if (response.statusCode == 200) {
        final data = _decodeBody(response.body);
        final user = UserAccount.fromJson(data);
        await _saveAuthData(_token!, user);
        return AuthResult.success(
          message: 'Profile updated successfully',
          user: user,
        );
      } else {
        final error = _decodeBody(response.body);
        return AuthResult.error(
          error['message'] as String? ?? 'Failed to update profile',
        );
      }
    } catch (e) {
      return AuthResult.error('Network error: ${e.toString()}');
    }
  }

  /// Save authentication data to local storage
  Future<void> _saveAuthData(String token, UserAccount user) async {
    _token = token;
    _user = user;

    await _preferences.setString(_tokenKey, token);
    await _preferences.setString(_userKey, jsonEncode(user.toJson()));
  }

  /// Clear authentication data from local storage
  Future<void> _clearAuthData() async {
    _token = null;
    _user = null;

    await _preferences.remove(_tokenKey);
    await _preferences.remove(_userKey);
  }

  /// Get user type display name
  String getUserTypeDisplay(String userType) {
    final role = UserRoleX.fromKey(userType);
    return role.displayName;
  }

  void dispose() {
    _client.close();
  }

  Uri get _registerUri => _config.authEndpoint('register/');
  Uri get _loginUri => _config.authEndpoint('login/');
  Uri get _logoutUri => _config.authEndpoint('logout/');
  Uri get _profileUri => _config.authEndpoint('profile/');

  Map<String, String> _jsonHeaders({bool includeAuth = false}) {
    final headers = <String, String>{'Content-Type': 'application/json'};
    if (includeAuth && _token != null) {
      headers['Authorization'] = 'Token $_token';
    }
    return headers;
  }

  Map<String, dynamic> _decodeBody(String body) {
    try {
      final decoded = jsonDecode(body);
      if (decoded is Map<String, dynamic>) {
        return decoded;
      }
    } catch (_) {
      // Ignored – callers will fall back to default error copy.
    }
    return <String, dynamic>{};
  }
}
