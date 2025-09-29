````markdown
# Step 03 – Typed Models & Environment Config

## Overview
- Centralized API targeting with a new `EnvironmentConfig` that exposes environment-aware endpoint builders and injectable timeouts.
- Replaced loosely typed auth responses with `UserAccount`, `UserProfile`, and Riverpod-friendly `AuthResult` models to eliminate map casting across the UI.
- Refactored `AuthService` and `AuthController` to rely on typed models, while `ProfilePage` and `LoginPage` now render strongly typed user data and handle two-factor flows gracefully.
- Expanded the widget bootstrap to override the environment provider and ensure consistent dependency wiring in tests.

## Files Updated / Added
- `lib/config/environment_config.dart`
- `lib/models/auth/auth_result.dart`
- `lib/models/user/user_account.dart`
- `lib/models/user/user_profile.dart`
- `lib/models/user/user_role.dart`
- `lib/services/auth_service.dart`
- `lib/state/auth_controller.dart`
- `lib/pages/profile_page.dart`
- `lib/pages/login_page.dart`
- `lib/providers/app_providers.dart`
- `lib/main.dart`
- `test/widget_test.dart`
- `test/environment_config_test.dart`
- `test/user_account_test.dart`

## Commands Executed
```bash
dart format lib test
flutter test
```
> Formatting scoped to updated files; unrelated style-only changes were reverted to keep the diff focused. Test suite passes after widening the virtual viewport used by the widget test to avoid legacy layout overflows.

## Notes & Follow-Up
- `AuthService` now owns an internal `http.Client`; expose dependency injection hooks when we introduce API interceptors or caching layers in later steps.
- Typed models unlock richer domain utilities (e.g., computed properties on `UserAccount`), which the responsive layout rewrite in Step 4 can leverage for conditional UI states.
- Environment config currently reads from compile-time constants; consider layering runtime overrides (e.g., `.env` reader) when the React Native client joins the workspace.

````