import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../services/auth_service.dart';
import '../services/theme_service.dart';

/// Exposes the authentication service through Riverpod.
final authServiceProvider = Provider<AuthService>((ref) {
  // TODO: replace with injected instance once services lose their singleton pattern.
  return AuthService.instance;
});

/// Provides the theme service so widgets can react to theme changes.
final themeServiceProvider = ChangeNotifierProvider<ThemeService>((ref) {
  final service = ThemeService.instance;
  ref.onDispose(() {
    // The current service is a singleton; avoid closing it here.
  });
  return service;
});
