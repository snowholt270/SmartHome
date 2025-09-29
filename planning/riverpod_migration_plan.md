# Riverpod Migration Plan

| Step | Scope | Status | Notes |
| ---- | ----- | ------ | ----- |
| 1 | Introduce Riverpod foundation: add `flutter_riverpod`, wrap `ProviderScope`, surface starter providers for auth/theme. | ✅ Completed | Implemented during initial migration; `pubspec.yaml`, `main.dart`, and `lib/providers/app_providers.dart` reflect the ProviderScope bootstrap. |
| 2 | Convert services to Riverpod + typed models: refactor auth/theme services, create immutable auth/user models, wire state via Riverpod controllers. | ✅ Completed | `AuthService`, `ThemeService`, and controller layers now consume typed models with dependency injection. |
| 3 | Environment configuration layer: add `EnvironmentConfig`, inject via providers, decouple API endpoints. | ✅ Completed | `lib/config/environment_config.dart` provides base URLs and is overridden in `main.dart` and tests. |
| 4 | Responsive layout utilities: centralize breakpoints and layout metrics, refactor `PageTemplate` and related widgets. | ✅ Completed | Introduced `lib/core/responsive/` helpers and refactored structural widgets to consume shared metrics across breakpoints. |
| 5 | Documentation & tests: refresh READMEs, add mock-based service tests, expand widget coverage, document commands. | ⏳ Not Started | Some unit tests exist, but broader documentation/testing updates remain pending. |
| 6 | Dependency & quality sweep: update lint/config, run `flutter pub outdated`, adopt new analysis rules. | ⏳ Not Started | To be scheduled after layout and documentation work. |

## Next Actions
1. Kick off documentation and test refresh for Step 5 (README alignment, provider mocks that cover the new responsive helpers).
2. Audit analyzer warnings flagged during Step 4 (deprecated color tokens, opacity helpers) and queue fixes alongside the upcoming dependency sweep.
3. Schedule dependency refresh and lint adoption after documentation/testing updates are merged.
