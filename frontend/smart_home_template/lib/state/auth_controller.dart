import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/auth/auth_result.dart';
import '../models/user/user_account.dart';
import '../services/auth_service.dart';

/// Represents the authentication state consumed by the UI.
class AuthState {
  const AuthState({
    required this.initialized,
    required this.isLoading,
    required this.isLoggedIn,
    this.user,
    this.token,
    this.error,
  });

  factory AuthState.initial() =>
      const AuthState(initialized: false, isLoading: false, isLoggedIn: false);

  final bool initialized;
  final bool isLoading;
  final bool isLoggedIn;
  final UserAccount? user;
  final String? token;
  final String? error;

  AuthState copyWith({
    bool? initialized,
    bool? isLoading,
    bool? isLoggedIn,
    UserAccount? user,
    String? token,
    String? error,
    bool clearError = false,
    bool clearUser = false,
    bool clearToken = false,
  }) {
    return AuthState(
      initialized: initialized ?? this.initialized,
      isLoading: isLoading ?? this.isLoading,
      isLoggedIn: isLoggedIn ?? this.isLoggedIn,
      user: clearUser ? null : user ?? this.user,
      token: clearToken ? null : token ?? this.token,
      error: clearError ? null : error ?? this.error,
    );
  }
}

/// Coordinates authentication actions and keeps state in sync with the service.
class AuthController extends StateNotifier<AuthState> {
  AuthController(this._service) : super(AuthState.initial()) {
    _initialize();
  }

  final AuthService _service;

  Future<void> _initialize() async {
    state = state.copyWith(isLoading: true, clearError: true);
    await _service.initialize();
    state = state.copyWith(
      initialized: true,
      isLoading: false,
      isLoggedIn: _service.isLoggedIn,
      user: _service.currentUser,
      token: _service.token,
    );
  }

  Future<AuthResult> login({
    required String email,
    required String password,
    bool rememberMe = false,
  }) async {
    state = state.copyWith(isLoading: true, clearError: true);
    final result = await _service.login(
      email: email,
      password: password,
      rememberMe: rememberMe,
    );

    if (result.success) {
      state = state.copyWith(
        isLoading: false,
        isLoggedIn: true,
        user: result.user ?? _service.currentUser,
        token: result.token ?? _service.token,
        error: null,
      );
    } else {
      state = state.copyWith(
        isLoading: false,
        error: result.error ?? 'Login failed',
      );
    }
    return result;
  }

  Future<AuthResult> register({
    required String username,
    required String email,
    required String firstName,
    required String lastName,
    required String userType,
    required String password,
    required String passwordConfirm,
  }) async {
    state = state.copyWith(isLoading: true, clearError: true);
    final result = await _service.register(
      username: username,
      email: email,
      firstName: firstName,
      lastName: lastName,
      userType: userType,
      password: password,
      passwordConfirm: passwordConfirm,
    );

    state = state.copyWith(isLoading: false);

    return result;
  }

  Future<AuthResult> refreshProfile() async {
    state = state.copyWith(isLoading: true, clearError: true);
    final result = await _service.getProfile();
    if (result.success) {
      state = state.copyWith(isLoading: false, user: result.user, error: null);
    } else {
      state = state.copyWith(
        isLoading: false,
        error: result.error ?? 'Failed to fetch profile',
      );
    }
    return result;
  }

  Future<AuthResult> updateProfile({
    String? firstName,
    String? lastName,
    String? phoneNumber,
    String? address,
    String? city,
    String? region,
    String? country,
    String? licenseNumber,
    String? companyName,
    int? yearsOfExperience,
  }) async {
    state = state.copyWith(isLoading: true, clearError: true);
    final result = await _service.updateProfile(
      firstName: firstName,
      lastName: lastName,
      phoneNumber: phoneNumber,
      address: address,
      city: city,
      state: region,
      country: country,
      licenseNumber: licenseNumber,
      companyName: companyName,
      yearsOfExperience: yearsOfExperience,
    );

    if (result.success) {
      state = state.copyWith(
        isLoading: false,
        user: result.user ?? _service.currentUser,
        error: null,
      );
    } else {
      state = state.copyWith(
        isLoading: false,
        error: result.error ?? 'Failed to update profile',
      );
    }
    return result;
  }

  Future<void> logout() async {
    state = state.copyWith(isLoading: true, clearError: true);
    await _service.logout();
    state = state.copyWith(
      isLoading: false,
      isLoggedIn: false,
      clearUser: true,
      clearToken: true,
    );
  }

  String getUserTypeDisplay(String userType) =>
      _service.getUserTypeDisplay(userType);
}
