import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'config/environment_config.dart';
import 'core/theme/app_theme.dart';
import 'pages/mobile_test_page.dart';
import 'providers/app_providers.dart';

/// Main entry point for the Smart Home Template application
///
/// Features:
/// - Custom theme configuration
/// - Template-based page structure
/// - Reusable components
/// - Multi-platform support (Android, iOS, Web)
void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  final sharedPreferences = await SharedPreferences.getInstance();
  final environmentConfig = EnvironmentConfig.fromDefaults();

  runApp(
    ProviderScope(
      overrides: [
        sharedPreferencesProvider.overrideWithValue(sharedPreferences),
        environmentConfigProvider.overrideWithValue(environmentConfig),
      ],
      child: const SmartHomeTemplateApp(),
    ),
  );
}

/// Root application widget
/// Configures the overall app theme and routing
class SmartHomeTemplateApp extends ConsumerWidget {
  const SmartHomeTemplateApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeState = ref.watch(themeControllerProvider);

    return MaterialApp(
      title: 'Smart Home Template',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: themeState.themeMode,
      home: const MobileTestPage(),
    );
  }
}
