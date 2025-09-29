````markdown
# Step 06 – Dependency & Quality Sweep

## Overview
- Ran `flutter pub outdated` to inventory remaining upgrade candidates and confirmed only three direct dependencies required action for this sweep.
- Bumped `google_fonts` to `^6.3.2`, kept `flutter_riverpod` on the latest 2.x line (`^2.6.1`) to avoid a breaking v3 migration, and raised `flutter_lints` to `^6.0.0` with a refreshed lockfile via `flutter pub upgrade`.
- Updated `analysis_options.yaml` to match the current Flutter lint template and enabled `strict-casts`, `strict-inference`, and `strict-raw-types` so new analyzer checks align with the rest of the migration stack.
- Addressed the resulting analyzer findings by tightening route type annotations and verified the project is clean under the new lint profile (`flutter analyze`).

## Files Updated / Added
- `frontend/smart_home_template/pubspec.yaml`
- `frontend/smart_home_template/pubspec.lock`
- `frontend/smart_home_template/analysis_options.yaml`
- `frontend/smart_home_template/lib/core/page_template.dart`
- `planning/reports/frontend_flatter/riverpod_migration/step06_dependency_quality_sweep.md`

## Commands Executed
```bash
flutter pub outdated
flutter pub upgrade
flutter analyze
```

## Notes & Follow-Up
- `flutter_riverpod` v3 introduces the new `Notifier` API surface; plan a dedicated migration spike before jumping major versions so controller/test scaffolding stays stable.
- Keep an eye on `material_color_utilities` and `meta` patch releases during the next dependency review—both remain one patch behind but require the upstream Flutter SDK to advance.
- No failing analyzer checks remain; rerun `flutter analyze` in CI to lock in the stricter language settings.
````