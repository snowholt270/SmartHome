import 'package:flutter/material.dart';

/// Color palette for the Smart Home Template application
/// Based on Trust & Tech (Blue/Slate) color scheme
/// 
/// Usage guidelines:
/// - 60% Neutrals (backgrounds/cards)
/// - 30% Primary/Secondary (header/CTA/links)
/// - 10% Accent (notifications/price tags/charts)
class AppColors {
  // Private constructor to prevent instantiation
  AppColors._();

  // Primary Colors - Main brand colors
  /// Primary blue color - Used for main buttons and links
  /// Hex: #2563EB (Blue 600)
  static const Color primary = Color(0xFF2563EB);
  
  /// Secondary cyan color - Used for highlights and secondary elements
  /// Hex: #0EA5E9 (Cyan 500)
  static const Color secondary = Color(0xFF0EA5E9);
  
  /// Accent amber color - Used for CTA buttons, special prices, and charts
  /// Hex: #F59E0B (Amber 500)
  static const Color accent = Color(0xFFF59E0B);

  // Neutral Colors - Background and text colors
  /// Dark slate color - Used for dark text
  /// Hex: #0F172A
  static const Color darkSlate = Color(0xFF0F172A);
  
  /// Dark gray color - Used for secondary text
  /// Hex: #111827
  static const Color darkGray = Color(0xFF111827);
  
  /// Light gray color - Used for borders and dividers
  /// Hex: #E5E7EB
  static const Color lightGray = Color(0xFFE5E7EB);
  
  /// Very light gray color - Used for card backgrounds
  /// Hex: #F8FAFC
  static const Color veryLightGray = Color(0xFFF8FAFC);

  // Semantic Colors - Status and feedback colors
  /// Success green color - Used for success messages and indicators
  /// Hex: #10B981
  static const Color success = Color(0xFF10B981);
  
  /// Warning amber color - Used for warning messages and indicators
  /// Hex: #F59E0B
  static const Color warning = Color(0xFFF59E0B);
  
  /// Error red color - Used for error messages and indicators
  /// Hex: #EF4444
  static const Color error = Color(0xFFEF4444);
  
  /// Info cyan color - Used for informational messages
  /// Hex: #0EA5E9
  static const Color info = Color(0xFF0EA5E9);

  // Additional Utility Colors
  /// Pure white color
  static const Color white = Color(0xFFFFFFFF);
  
  /// Pure black color
  static const Color black = Color(0xFF000000);
  
  /// Transparent color
  static const Color transparent = Color(0x00000000);

  // Dark Mode Colors
  /// Dark background color for dark mode
  /// Hex: #0F172A (Dark Slate)
  static const Color darkBackground = Color(0xFF0F172A);
  
  /// Dark surface color for cards in dark mode
  /// Hex: #1E293B (Slate 800)
  static const Color darkSurface = Color(0xFF1E293B);
  
  /// Dark card color for dark mode
  /// Hex: #334155 (Slate 700)
  static const Color darkCard = Color(0xFF334155);
  
  /// Light text color for dark mode
  /// Hex: #F8FAFC (Very Light Gray)
  static const Color lightText = Color(0xFFF8FAFC);
  
  /// Secondary light text for dark mode
  /// Hex: #CBD5E1 (Slate 300)
  static const Color lightTextSecondary = Color(0xFFCBD5E1);
  
  /// Dark mode border color
  /// Hex: #475569 (Slate 600)
  static const Color darkBorder = Color(0xFF475569);

  // Color Variants with Opacity
  /// Primary color with 10% opacity
  static Color get primaryLight => primary.withValues(alpha: 0.1);
  
  /// Primary color with 20% opacity
  static Color get primaryMedium => primary.withValues(alpha: 0.2);
  
  /// Secondary color with 10% opacity
  static Color get secondaryLight => secondary.withValues(alpha: 0.1);
  
  /// Accent color with 10% opacity
  static Color get accentLight => accent.withValues(alpha: 0.1);

  // Gradient Colors
  /// Primary gradient colors
  static const List<Color> primaryGradient = [primary, secondary];
  
  /// Accent gradient colors
  static const List<Color> accentGradient = [accent, warning];
  
  /// Neutral gradient colors
  static const List<Color> neutralGradient = [veryLightGray, lightGray];
}
