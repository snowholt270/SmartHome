import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../services/theme_service.dart';

/// Immutable snapshot of theme preferences.
class ThemeState {
  const ThemeState({
    required this.initialized,
    required this.themeMode,
    required this.isDarkMode,
  });

  factory ThemeState.initial() => const ThemeState(
        initialized: false,
        themeMode: ThemeMode.system,
        isDarkMode: false,
      );

  final bool initialized;
  final ThemeMode themeMode;
  final bool isDarkMode;

  ThemeState copyWith({
    bool? initialized,
    ThemeMode? themeMode,
    bool? isDarkMode,
  }) {
    return ThemeState(
      initialized: initialized ?? this.initialized,
      themeMode: themeMode ?? this.themeMode,
      isDarkMode: isDarkMode ?? this.isDarkMode,
    );
  }
}

/// Controls theme persistence and exposes updates via Riverpod.
class ThemeController extends StateNotifier<ThemeState> {
  ThemeController(this._service) : super(ThemeState.initial()) {
    _initialize();
  }

  final ThemeService _service;

  Future<void> _initialize() async {
    await _service.initialize();
    state = state.copyWith(
      initialized: true,
      themeMode: _service.themeMode,
      isDarkMode: _service.isDarkMode,
    );
  }

  Future<void> toggleTheme() async {
    await _service.toggleTheme();
    state = state.copyWith(
      themeMode: _service.themeMode,
      isDarkMode: _service.isDarkMode,
    );
  }

  Future<void> setLightMode() async {
    await _service.setLightMode();
    state = state.copyWith(
      themeMode: _service.themeMode,
      isDarkMode: _service.isDarkMode,
    );
  }

  Future<void> setDarkMode() async {
    await _service.setDarkMode();
    state = state.copyWith(
      themeMode: _service.themeMode,
      isDarkMode: _service.isDarkMode,
    );
  }

  Future<void> setSystemTheme() async {
    await _service.setSystemTheme();
    state = state.copyWith(
      themeMode: _service.themeMode,
      isDarkMode: _service.isDarkMode,
    );
  }

  void updateSystemTheme(bool isDark) {
    _service.updateSystemTheme(isDark);
    state = state.copyWith(isDarkMode: _service.isDarkMode);
  }

  String get themeModeLabel => _service.themeModeString;
}
