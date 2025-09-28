import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Theme service for managing dark/light mode switching
/// Persists user's theme preference locally
class ThemeService {
  static const String _themeKey = 'theme_mode';

  ThemeService({required SharedPreferences preferences})
      : _preferences = preferences;

  final SharedPreferences _preferences;

  ThemeMode _themeMode = ThemeMode.system;
  bool _isDarkMode = false;

  /// Current theme mode
  ThemeMode get themeMode => _themeMode;

  /// Whether dark mode is currently active
  bool get isDarkMode => _isDarkMode;

  /// Initialize the theme service
  Future<void> initialize() async {
    final savedTheme = _preferences.getString(_themeKey);

    if (savedTheme != null) {
      switch (savedTheme) {
        case 'light':
          _themeMode = ThemeMode.light;
          _isDarkMode = false;
          break;
        case 'dark':
          _themeMode = ThemeMode.dark;
          _isDarkMode = true;
          break;
        case 'system':
        default:
          _themeMode = ThemeMode.system;
          _isDarkMode = _getSystemTheme();
          break;
      }
    } else {
      // Default to system theme
      _themeMode = ThemeMode.system;
      _isDarkMode = _getSystemTheme();
    }
  }

  /// Toggle between light and dark themes
  Future<void> toggleTheme() async {
    if (_themeMode == ThemeMode.light) {
      await setDarkMode();
    } else {
      await setLightMode();
    }
  }

  /// Set light mode
  Future<void> setLightMode() async {
    _themeMode = ThemeMode.light;
    _isDarkMode = false;
    await _saveTheme('light');
  }

  /// Set dark mode
  Future<void> setDarkMode() async {
    _themeMode = ThemeMode.dark;
    _isDarkMode = true;
    await _saveTheme('dark');
  }

  /// Set system theme (follow device settings)
  Future<void> setSystemTheme() async {
    _themeMode = ThemeMode.system;
    _isDarkMode = _getSystemTheme();
    await _saveTheme('system');
  }

  /// Get system theme preference
  bool _getSystemTheme() {
    // This will be updated by the app when the system theme changes
    return false; // Default to light
  }

  /// Update system theme (called by the app)
  void updateSystemTheme(bool isDark) {
    if (_themeMode == ThemeMode.system) {
      _isDarkMode = isDark;
    }
  }

  /// Save theme preference to local storage
  Future<void> _saveTheme(String theme) async {
    await _preferences.setString(_themeKey, theme);
  }

  /// Get theme mode as string for display
  String get themeModeString {
    switch (_themeMode) {
      case ThemeMode.light:
        return 'Light';
      case ThemeMode.dark:
        return 'Dark';
      case ThemeMode.system:
        return 'System';
    }
  }

  /// Check if current theme is light
  bool get isLightMode => !_isDarkMode;
}
