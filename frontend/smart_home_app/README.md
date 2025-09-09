# SmartHome Realtor Mobile App

A Flutter mobile application for SmartHome Realtor with the same design system as the website.

## Features

- **Consistent Design System**: Same color palette and typography as the website
- **Bilingual Support**: English and French language switching
- **Responsive Layout**: Optimized for mobile devices
- **Component-Based Architecture**: Reusable UI components
- **Modern UI**: Material Design 3 with custom theming

## Design System

### Colors
- **Primary**: #2563EB (Blue 600)
- **Secondary**: #0EA5E9 (Cyan 500)
- **Accent**: #F59E0B (Amber 500)
- **Neutrals**: #0F172A, #111827, #E5E7EB, #F8FAFC

### Typography
- **Font Family**: Inter
- **Sizes**: 12px to 48px
- **Weights**: Light to Extra Bold

### Components
- **AppButton**: Customizable buttons with different types and sizes
- **AppCard**: Flexible card component with shadows and borders
- **AppAppBar**: Custom app bar with logo support
- **AppFooter**: Footer component with company info and links
- **HeroCarousel**: Image carousel with navigation
- **LanguageSwitcher**: Language toggle component

## Project Structure

```
lib/
├── main.dart                 # App entry point
├── theme/                   # Design system
│   ├── app_colors.dart      # Color palette
│   ├── app_typography.dart  # Typography system
│   ├── app_spacing.dart     # Spacing system
│   └── app_theme.dart       # Theme configuration
├── widgets/                 # Reusable components
│   ├── app_button.dart      # Button component
│   ├── app_card.dart        # Card component
│   ├── app_app_bar.dart     # App bar component
│   ├── app_footer.dart      # Footer component
│   ├── hero_carousel.dart   # Carousel component
│   └── language_switcher.dart # Language switcher
└── screens/                 # App screens
    └── home_screen.dart     # Main home screen
```

## Getting Started

### Prerequisites
- Flutter SDK (>=3.0.0)
- Dart SDK
- Android Studio / VS Code
- Android SDK / Xcode (for mobile development)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd frontend/smart_home_app
   ```

2. **Install dependencies**
   ```bash
   flutter pub get
   ```

3. **Run the app**
   ```bash
   flutter run
   ```

### Dependencies

- **google_fonts**: Custom font loading
- **carousel_slider**: Image carousel functionality
- **smooth_page_indicator**: Page indicators
- **flutter_svg**: SVG support

## Customization

### Colors
Modify `lib/theme/app_colors.dart` to change the color palette:

```dart
class AppColors {
  static const Color primary = Color(0xFF2563EB);
  // ... other colors
}
```

### Typography
Update `lib/theme/app_typography.dart` to change fonts:

```dart
static TextStyle get heading1 => GoogleFonts.inter(
  fontSize: fontSize4xl,
  fontWeight: fontWeightBold,
);
```

### Components
All components are modular and can be customized:

```dart
AppButton(
  text: 'Click Me',
  type: AppButtonType.primary,
  size: AppButtonSize.medium,
  onPressed: () {},
)
```

## Building for Production

### Android
```bash
flutter build apk --release
```

### iOS
```bash
flutter build ios --release
```

## Future Enhancements

- [ ] Add more screens (property details, search, etc.)
- [ ] Implement API integration
- [ ] Add user authentication
- [ ] Add push notifications
- [ ] Implement offline support
- [ ] Add more language support

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is part of the SmartHome Realtor application suite.




