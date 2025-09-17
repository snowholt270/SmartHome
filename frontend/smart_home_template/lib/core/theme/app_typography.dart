import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'app_colors.dart';

/// Typography system for the Smart Home Template application
/// Provides consistent text styles across all platforms
/// 
/// Uses Google Fonts 'Inter' for modern, clean typography
class AppTypography {
  // Private constructor to prevent instantiation
  AppTypography._();

  /// Base font family - Inter from Google Fonts
  static const String _fontFamily = 'Inter';

  /// Main theme data for typography (light theme)
  static TextTheme get theme => GoogleFonts.interTextTheme();

  /// Dark theme typography with proper colors
  static TextTheme get darkTheme => GoogleFonts.interTextTheme().copyWith(
    // Headlines
    headlineLarge: GoogleFonts.inter(
      fontSize: 32,
      fontWeight: FontWeight.bold,
      height: 1.2,
      color: AppColors.lightText,
    ),
    headlineMedium: GoogleFonts.inter(
      fontSize: 28,
      fontWeight: FontWeight.bold,
      height: 1.2,
      color: AppColors.lightText,
    ),
    headlineSmall: GoogleFonts.inter(
      fontSize: 24,
      fontWeight: FontWeight.w600,
      height: 1.3,
      color: AppColors.lightText,
    ),
    
    // Titles
    titleLarge: GoogleFonts.inter(
      fontSize: 22,
      fontWeight: FontWeight.w600,
      height: 1.3,
      color: AppColors.lightText,
    ),
    titleMedium: GoogleFonts.inter(
      fontSize: 16,
      fontWeight: FontWeight.w600,
      height: 1.3,
      color: AppColors.lightText,
    ),
    titleSmall: GoogleFonts.inter(
      fontSize: 14,
      fontWeight: FontWeight.w600,
      height: 1.3,
      color: AppColors.lightText,
    ),
    
    // Body text
    bodyLarge: GoogleFonts.inter(
      fontSize: 16,
      fontWeight: FontWeight.normal,
      height: 1.5,
      color: AppColors.lightText,
    ),
    bodyMedium: GoogleFonts.inter(
      fontSize: 14,
      fontWeight: FontWeight.normal,
      height: 1.5,
      color: AppColors.lightText,
    ),
    bodySmall: GoogleFonts.inter(
      fontSize: 12,
      fontWeight: FontWeight.normal,
      height: 1.4,
      color: AppColors.lightTextSecondary,
    ),
    
    // Labels
    labelLarge: GoogleFonts.inter(
      fontSize: 14,
      fontWeight: FontWeight.w500,
      height: 1.2,
      color: AppColors.lightText,
    ),
    labelMedium: GoogleFonts.inter(
      fontSize: 12,
      fontWeight: FontWeight.w500,
      height: 1.2,
      color: AppColors.lightText,
    ),
    labelSmall: GoogleFonts.inter(
      fontSize: 11,
      fontWeight: FontWeight.w500,
      height: 1.2,
      color: AppColors.lightTextSecondary,
    ),
    
    // Display text
    displayLarge: GoogleFonts.inter(
      fontSize: 57,
      fontWeight: FontWeight.bold,
      height: 1.2,
      color: AppColors.lightText,
    ),
    displayMedium: GoogleFonts.inter(
      fontSize: 45,
      fontWeight: FontWeight.bold,
      height: 1.2,
      color: AppColors.lightText,
    ),
    displaySmall: GoogleFonts.inter(
      fontSize: 36,
      fontWeight: FontWeight.bold,
      height: 1.2,
      color: AppColors.lightText,
    ),
  );

  // Heading Styles
  /// Large heading style - Used for page titles
  /// Font size: 32, Weight: Bold, Height: 1.2
  static const TextStyle headingLarge = TextStyle(
    fontSize: 32,
    fontWeight: FontWeight.bold,
    height: 1.2,
    fontFamily: _fontFamily,
  );

  /// Medium heading style - Used for section titles
  /// Font size: 24, Weight: Semi-bold, Height: 1.3
  static const TextStyle headingMedium = TextStyle(
    fontSize: 24,
    fontWeight: FontWeight.w600,
    height: 1.3,
    fontFamily: _fontFamily,
  );

  /// Small heading style - Used for subsection titles
  /// Font size: 20, Weight: Semi-bold, Height: 1.3
  static const TextStyle headingSmall = TextStyle(
    fontSize: 20,
    fontWeight: FontWeight.w600,
    height: 1.3,
    fontFamily: _fontFamily,
  );

  /// Extra small heading style - Used for card titles
  /// Font size: 18, Weight: Medium, Height: 1.4
  static const TextStyle headingExtraSmall = TextStyle(
    fontSize: 18,
    fontWeight: FontWeight.w500,
    height: 1.4,
    fontFamily: _fontFamily,
  );

  // Body Text Styles
  /// Large body text style - Used for important content
  /// Font size: 16, Weight: Regular, Height: 1.5
  static const TextStyle bodyLarge = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.normal,
    height: 1.5,
    fontFamily: _fontFamily,
  );

  /// Medium body text style - Used for regular content
  /// Font size: 14, Weight: Regular, Height: 1.5
  static const TextStyle bodyMedium = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.normal,
    height: 1.5,
    fontFamily: _fontFamily,
  );

  /// Small body text style - Used for secondary content
  /// Font size: 12, Weight: Regular, Height: 1.4
  static const TextStyle bodySmall = TextStyle(
    fontSize: 12,
    fontWeight: FontWeight.normal,
    height: 1.4,
    fontFamily: _fontFamily,
  );

  // Button Text Styles
  /// Large button text style - Used for primary buttons
  /// Font size: 16, Weight: Semi-bold, Height: 1.2
  static const TextStyle buttonLarge = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w600,
    height: 1.2,
    fontFamily: _fontFamily,
  );

  /// Medium button text style - Used for secondary buttons
  /// Font size: 14, Weight: Semi-bold, Height: 1.2
  static const TextStyle buttonMedium = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w600,
    height: 1.2,
    fontFamily: _fontFamily,
  );

  /// Small button text style - Used for small buttons
  /// Font size: 12, Weight: Semi-bold, Height: 1.2
  static const TextStyle buttonSmall = TextStyle(
    fontSize: 12,
    fontWeight: FontWeight.w600,
    height: 1.2,
    fontFamily: _fontFamily,
  );

  // Caption and Label Styles
  /// Caption text style - Used for image captions and small labels
  /// Font size: 12, Weight: Regular, Height: 1.3
  static const TextStyle caption = TextStyle(
    fontSize: 12,
    fontWeight: FontWeight.normal,
    height: 1.3,
    fontFamily: _fontFamily,
  );

  /// Label text style - Used for form labels
  /// Font size: 14, Weight: Medium, Height: 1.2
  static const TextStyle label = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w500,
    height: 1.2,
    fontFamily: _fontFamily,
  );

  /// Overline text style - Used for categories and tags
  /// Font size: 10, Weight: Medium, Height: 1.2, Letter spacing: 0.5
  static const TextStyle overline = TextStyle(
    fontSize: 10,
    fontWeight: FontWeight.w500,
    height: 1.2,
    letterSpacing: 0.5,
    fontFamily: _fontFamily,
  );

  // Special Text Styles
  /// Link text style - Used for clickable text
  /// Font size: 14, Weight: Medium, Height: 1.2
  static const TextStyle link = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w500,
    height: 1.2,
    decoration: TextDecoration.underline,
    fontFamily: _fontFamily,
  );

  /// Code text style - Used for code snippets
  /// Font size: 14, Weight: Regular, Height: 1.4, Font: Monospace
  static const TextStyle code = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.normal,
    height: 1.4,
    fontFamily: 'monospace',
  );

  // Responsive Text Styles
  /// Get responsive text style based on screen width
  /// Returns different font sizes for different screen sizes
  static TextStyle getResponsiveTextStyle(BuildContext context, {
    required TextStyle baseStyle,
    double? mobileMultiplier,
    double? tabletMultiplier,
    double? desktopMultiplier,
  }) {
    final screenWidth = MediaQuery.of(context).size.width;
    
    if (screenWidth >= 1024) {
      // Desktop
      return baseStyle.copyWith(
        fontSize: baseStyle.fontSize! * (desktopMultiplier ?? 1.0),
      );
    } else if (screenWidth >= 768) {
      // Tablet
      return baseStyle.copyWith(
        fontSize: baseStyle.fontSize! * (tabletMultiplier ?? 1.0),
      );
    } else {
      // Mobile
      return baseStyle.copyWith(
        fontSize: baseStyle.fontSize! * (mobileMultiplier ?? 1.0),
      );
    }
  }
}
