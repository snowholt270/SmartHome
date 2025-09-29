import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../services/auth_service.dart';
import '../services/theme_service.dart';
import '../state/auth_controller.dart';
import '../state/theme_controller.dart';
import '../config/environment_config.dart';

/// Provides ready-to-use SharedPreferences; must be overridden at app bootstrap.
final sharedPreferencesProvider = Provider<SharedPreferences>((ref) {
  throw UnimplementedError('SharedPreferences not initialized');
});

final environmentConfigProvider = Provider<EnvironmentConfig>((ref) {
  return EnvironmentConfig.fromDefaults();
});

/// Low-level service providers – controllers depend on these.
final authServiceProvider = Provider<AuthService>((ref) {
  final prefs = ref.watch(sharedPreferencesProvider);
  final config = ref.watch(environmentConfigProvider);
  final service = AuthService(preferences: prefs, config: config);
  ref.onDispose(service.dispose);
  return service;
});

final themeServiceProvider = Provider<ThemeService>((ref) {
  final prefs = ref.watch(sharedPreferencesProvider);
  return ThemeService(preferences: prefs);
});

/// High-level state controllers consumed by widgets.
final authControllerProvider = StateNotifierProvider<AuthController, AuthState>(
  (ref) {
    final service = ref.watch(authServiceProvider);
    return AuthController(service);
  },
);

final themeControllerProvider =
    StateNotifierProvider<ThemeController, ThemeState>((ref) {
      final service = ref.watch(themeServiceProvider);
      return ThemeController(service);
    });
