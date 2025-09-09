import 'package:flutter/material.dart';

/// SmartHome Realtor Color Palette
/// Trust & Tech Color Scheme
class AppColors {
  // Primary Colors
  static const Color primary = Color(0xFF2563EB);        // Blue 600 - Main buttons/links
  static const Color secondary = Color(0xFF0EA5E9);      // Cyan 500 - Highlights, secondary
  static const Color accent = Color(0xFFF59E0B);         // Amber 500 - CTAs, special prices
  
  // Neutral Colors
  static const Color neutralDark = Color(0xFF0F172A);    // Dark text
  static const Color neutralMedium = Color(0xFF111827);  // Medium dark
  static const Color neutralLight = Color(0xFFE5E7EB);   // Light borders
  static const Color neutralBg = Color(0xFFF8FAFC);      // Background surfaces
  
  // Semantic Colors
  static const Color success = Color(0xFF10B981);        // Success states
  static const Color warning = Color(0xFFF59E0B);        // Warning states
  static const Color error = Color(0xFFEF4444);          // Error states
  static const Color info = Color(0xFF0EA5E9);           // Info states
  
  // Additional Colors
  static const Color white = Color(0xFFFFFFFF);
  static const Color black = Color(0xFF000000);
  static const Color transparent = Color(0x00000000);
  
  // Gradient Colors
  static const List<Color> primaryGradient = [
    Color(0xFF2563EB),
    Color(0xFF0EA5E9),
  ];
  
  static const List<Color> heroGradient = [
    Color(0x4D0F172A), // 30% opacity
    Color(0x4D2563EB), // 30% opacity
  ];
}




