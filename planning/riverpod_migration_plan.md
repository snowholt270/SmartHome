# Riverpod Migration Plan

| Step | Scope | Status | Notes |
| ---- | ----- | ------ | ----- |
| 1 | Introduce Riverpod foundation: add `flutter_riverpod`, wrap `ProviderScope`, surface starter providers for auth/theme. | ✅ Completed | Implemented during initial migration; `pubspec.yaml`, `main.dart`, and `lib/providers/app_providers.dart` reflect the ProviderScope bootstrap. |
| 2 | Convert services to Riverpod + typed models: refactor auth/theme services, create immutable auth/user models, wire state via Riverpod controllers. | ✅ Completed | `AuthService`, `ThemeService`, and controller layers now consume typed models with dependency injection. |
| 3 | Environment configuration layer: add `EnvironmentConfig`, inject via providers, decouple API endpoints. | ✅ Completed | `lib/config/environment_config.dart` provides base URLs and is overridden in `main.dart` and tests. |
| 4 | Responsive layout utilities: centralize breakpoints and layout metrics, refactor `PageTemplate` and related widgets. | ✅ Completed | Introduced `lib/core/responsive/` helpers and refactored structural widgets to consume shared metrics across breakpoints. |
| 5 | Documentation & tests: refresh READMEs, add mock-based service tests, expand widget coverage, document commands. | ✅ Completed | README highlights responsive helpers, expanded auth/widget tests, and analyzer-clean regression coverage now in place. |
| 6 | Dependency & quality sweep: update lint/config, run `flutter pub outdated`, adopt new analysis rules. | 🚧 In Progress | Analyzer cleanup landed (opacity helpers, async context guards); dependency audit and lint updates remain. |

## Next Actions
1. Run `flutter pub outdated` and capture dependency upgrade recommendations for Step 6.
2. Align lint configuration with Flutter 3.24+ defaults (analysis options, CI hooks) once dependency plan is ready.
3. Monitor new tests (auth controller, responsive layout, widget overlay flow) during upcoming refactors to guard regressions.
