# Smart Home Flutter Template

A comprehensive Flutter template with ChatGPT-style layout, class-based architecture, consistent design system, and multi-platform support (Android, iOS, Web).

## 🎯 Features

- **ChatGPT-Style Layout**: Modern layout with top header, left sidebar, main content, and bottom footer
- **Riverpod Architecture**: Provider-driven services, controllers, and environment overrides for testability
- **Centralized Responsive Metrics**: Shared layout breakpoints and padding via `core/responsive/`
- **Class-based Architecture**: All components are class-based for easy modification
- **Multi-platform Support**: Android, iOS, and Web
- **Responsive Design**: Sidebar hidden on mobile, visible on web
- **Consistent Design System**: Colors, typography, and spacing
- **Reusable Components**: Buttons, cards, and more
- **Documentation**: Comprehensive comments for all classes and functions

## 🏗️ Project Structure

```
lib/
├── config/
│   └── environment_config.dart # Environment-specific URLs and timeouts
├── core/
│   ├── page_template.dart      # Main template class for all pages
│   ├── responsive/             # Layout breakpoints and metrics
│   └── theme/
│       ├── app_colors.dart     # Color system
│       ├── app_typography.dart # Typography system
│       ├── app_spacing.dart    # Spacing system
│       └── app_theme.dart      # Theme configuration
├── providers/
│   └── app_providers.dart      # Riverpod provider wiring
├── services/
│   ├── auth_service.dart       # Auth API interactions
│   └── theme_service.dart      # Theme persistence helpers
├── state/
│   ├── auth_controller.dart    # Auth state notifier
│   └── theme_controller.dart   # Theme state notifier
├── widgets/
│   ├── app_button.dart         # Button component
│   └── app_card.dart           # Card component
├── pages/
│   └── example_page.dart       # Example page implementation
└── main.dart                   # Main application entry point
```

## 🎨 Design System

### Colors (Trust & Tech Blue/Slate)
- **Primary**: #2563EB (Blue 600)
- **Secondary**: #0EA5E9 (Cyan 500)
- **Accent**: #F59E0B (Amber 500)
- **Neutrals**: #0F172A, #111827, #E5E7EB, #F8FAFC
- **Semantic**: Success, Warning, Error, Info

### Typography
- **Font Family**: Inter (Google Fonts)
- **Responsive**: Different sizes for mobile, tablet, desktop
- **Hierarchy**: Headings, body text, buttons, captions

### Spacing
- **Base Unit**: 8px grid system
- **Consistent**: xs (2px) to enormous (96px)
- **Responsive**: Adapts to different screen sizes

## 🚀 Getting Started

### 1. Create a New Page

```dart
import 'package:flutter/material.dart';
import '../core/page_template.dart';
import '../widgets/app_button.dart';

class MyPage extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return PageTemplate(
      header: AppHeader(title: 'My Page'),
      content: _buildContent(context),
      footer: AppFooter(),
    );
  }

  Widget _buildContent(BuildContext context) {
    return Column(
      children: [
        AppButton(
          text: 'Click Me',
          type: AppButtonType.primary,
          onPressed: () => print('Button pressed!'),
        ),
      ],
    );
  }
}
```

### 2. Use Components

#### AppButton
```dart
AppButton(
  text: 'Primary Button',
  type: AppButtonType.primary,
  size: AppButtonSize.medium,
  icon: Icon(Icons.star),
  iconPosition: AppButtonIconPosition.left,
  onPressed: () => print('Pressed!'),
)
```

#### AppCard
```dart
AppCard(
  child: Text('Card content'),
  padding: AppSpacing.cardPadding,
  elevation: 2,
  onTap: () => print('Card tapped!'),
)
```

#### AppMetricCard
```dart
AppMetricCard(
  value: '1,234',
  label: 'Total Users',
  icon: Icon(Icons.people),
  trendValue: 12.5,
  showTrend: true,
  onTap: () => print('Metric tapped!'),
)
```

### 3. Customize Theme

#### Colors
```dart
// Use predefined colors
Container(color: AppColors.primary)
Text('Hello', style: TextStyle(color: AppColors.secondary))

// Use color variants
Container(color: AppColors.primaryLight)
```

#### Typography
```dart
Text(
  'Heading',
  style: AppTypography.headingLarge,
)

Text(
  'Body text',
  style: AppTypography.bodyMedium,
)
```

#### Spacing
```dart
Padding(
  padding: AppSpacing.all(AppSpacing.lg),
  child: Text('Content'),
)

SizedBox(height: AppSpacing.xl)
```

## 📱 Multi-Platform Support

### Web
```bash
flutter run -d web-server --web-port 3000
```

### Android
```bash
flutter run -d android
flutter build apk --release
```

### iOS
```bash
flutter run -d ios
flutter build ios --release
```

## 🎯 Layout Structure

### ChatGPT-Style Layout
1. **Top Header**: Adaptive height (56–80px via layout metrics)
   - Navigation and branding
   - Menu button for mobile sidebar
   - Customizable title, leading, and actions

2. **Left Sidebar**: Responsive width driven by `PageLayoutMetrics`
   - Navigation menu and options
   - Hidden on mobile (overlay when menu pressed)
   - Always visible on web/desktop

3. **Main Content**: Flexible area with max-width constraints
   - Your page content
   - Scrollable if needed

4. **Bottom Footer**: Adaptive height (56–64px)
   - Copyright information
   - Links (About Us, Contact, Website)

### Responsive Design
- **Desktop**: Full layout with side-by-side elements
- **Tablet**: Adjusted spacing and sizing
- **Mobile**: Single column layout with optimized spacing

## 🛠️ Customization

### Adding New Colors
```dart
// In app_colors.dart
static const Color myCustomColor = Color(0xFF123456);
```

### Adding New Button Types
```dart
// In app_button.dart
enum AppButtonType {
  primary,
  secondary,
  outline,
  text,
  myNewType, // Add here
}
```

### Creating Custom Components
```dart
class MyCustomWidget extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return AppCard(
      child: Text('My custom widget'),
    );
  }
}
```

## 🧩 Riverpod & Configuration

- `ProviderScope` bootstraps the app in `main.dart`, wiring `sharedPreferencesProvider`, `environmentConfigProvider`, and controller providers.
- Override providers per environment or test:

```dart
void main() async {
  final prefs = await SharedPreferences.getInstance();

  runApp(
    ProviderScope(
      overrides: [
        sharedPreferencesProvider.overrideWithValue(prefs),
        environmentConfigProvider.overrideWithValue(EnvironmentConfig.production()),
      ],
      child: const SmartHomeTemplateApp(),
    ),
  );
}
```

- Controllers (`AuthController`, `ThemeController`) expose typed state models so widgets can `ref.watch` without manual `setState` plumbing.
- Responsive helpers live under `core/responsive/` and can be accessed with `context.pageLayoutMetrics` for consistent spacing and breakpoints.

## 📚 Documentation

All classes and functions include comprehensive documentation:
- Purpose and features
- Parameter descriptions
- Usage examples
- Best practices

## 🔧 Development

### Running the App
```bash
# Install dependencies
flutter pub get

# Run on web
flutter run -d web-server --web-port 3000

# Run on Android
flutter run -d android

# Run on iOS
flutter run -d ios
```

### Building for Production
```bash
# Web
flutter build web

# Android
flutter build apk --release

# iOS
flutter build ios --release
```

## 🧪 Testing & Quality

```bash
# Run Riverpod-aware widget and unit tests
flutter test

# Run analyzer with lints and deprecation checks
flutter analyze
```

> Tests use provider overrides and mock `SharedPreferences`; run them before submitting changes to ensure responsive layouts render across breakpoints.

## 📝 License

This template is provided as-is for educational and development purposes.

## 🤝 Contributing

Feel free to extend and modify this template according to your needs. The class-based architecture makes it easy to customize and extend.

---

**Happy Coding! 🚀**