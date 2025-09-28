# Step 02 – Riverpod Services & Controllers

## Overview
- Replaced singleton-based `AuthService` and `ThemeService` with dependency-injected classes that rely on a bootstrapped `SharedPreferences` instance.
- Introduced Riverpod controllers (`AuthController`, `ThemeController`) to own application state and orchestrate async operations, enabling widgets to reactively rebuild without manual `setState` wiring.
- Updated UI layers (`main.dart`, `core/page_template.dart`, `pages/login_page.dart`, `pages/profile_page.dart`) to consume the new providers, eliminating direct static service calls.
- Added provider wiring in `lib/providers/app_providers.dart` including a `sharedPreferencesProvider` override point, plus new `lib/state/` module for controller implementations.
- Refreshed default widget test to bootstrap the app under Riverpod with mocked `SharedPreferences`.

## Files Updated / Added
- `lib/services/auth_service.dart`
- `lib/services/theme_service.dart`
- `lib/providers/app_providers.dart`
- `lib/state/auth_controller.dart` *(new)*
- `lib/state/theme_controller.dart` *(new)*
- `lib/main.dart`
- `lib/core/page_template.dart`
- `lib/pages/login_page.dart`
- `lib/pages/profile_page.dart`
- `lib/providers/app_providers.dart`
- `lib/state/auth_controller.dart`
- `lib/state/theme_controller.dart`
- `test/widget_test.dart`
- `pubspec.yaml`

## Commands Executed
```bash
flutter pub get
flutter analyze
```
> Analyzer still reports existing design-system deprecation warnings (e.g., `withOpacity`, legacy Material tokens) outside the scope of this step; no new errors introduced.

## Notes & Follow-Up
- Controllers currently expose raw map-based user models; Step 3 will replace these with typed data classes and centralized environment config.
- UI components now rely on provider state for loading indicators, paving the way for future error surface improvements and snackbar centralization.
- Documentation still references the old singleton usage (see `lib/services/README.md`) and will be updated during Step 5.
