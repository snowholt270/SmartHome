import 'package:flutter/material.dart';

/// Spacing system for the Smart Home Template application
/// Provides consistent spacing values across all components
/// 
/// Based on 8px grid system for consistent visual rhythm
class AppSpacing {
  // Private constructor to prevent instantiation
  AppSpacing._();

  // Base spacing unit (8px)
  static const double _baseUnit = 8.0;

  // Micro spacing (0-8px)
  /// Extra small spacing - 2px
  static const double xs = _baseUnit * 0.25;
  
  /// Small spacing - 4px
  static const double sm = _baseUnit * 0.5;
  
  /// Base spacing - 8px
  static const double base = _baseUnit;

  // Small spacing (8-24px)
  /// Medium spacing - 12px
  static const double md = _baseUnit * 1.5;
  
  /// Large spacing - 16px
  static const double lg = _baseUnit * 2;
  
  /// Extra large spacing - 24px
  static const double xl = _baseUnit * 3;

  // Medium spacing (24-48px)
  /// 2X large spacing - 32px
  static const double xxl = _baseUnit * 4;
  
  /// 3X large spacing - 48px
  static const double xxxl = _baseUnit * 6;

  // Large spacing (48px+)
  /// 4X large spacing - 64px
  static const double huge = _baseUnit * 8;
  
  /// 5X large spacing - 80px
  static const double massive = _baseUnit * 10;
  
  /// 6X large spacing - 96px
  static const double enormous = _baseUnit * 12;

  // Edge spacing (for margins and padding)
  /// Screen edge spacing - 16px
  static const double screenEdge = lg;
  
  /// Section spacing - 32px
  static const double section = xxl;
  
  /// Component spacing - 24px
  static const double component = xl;

  // Border radius values
  /// Small border radius - 4px
  static const double radiusSmall = _baseUnit * 0.5;
  
  /// Medium border radius - 8px
  static const double radiusMedium = _baseUnit;
  
  /// Large border radius - 12px
  static const double radiusLarge = _baseUnit * 1.5;
  
  /// Extra large border radius - 16px
  static const double radiusXLarge = _baseUnit * 2;
  
  /// Circular border radius - 50%
  static const double radiusCircular = 50.0;

  // Component specific spacing
  /// Button padding - 12px vertical, 24px horizontal
  static const EdgeInsets buttonPadding = EdgeInsets.symmetric(
    vertical: md,
    horizontal: xl,
  );
  
  /// Card padding - 16px
  static const EdgeInsets cardPadding = EdgeInsets.all(lg);
  
  /// Input field padding - 12px vertical, 16px horizontal
  static const EdgeInsets inputPadding = EdgeInsets.symmetric(
    vertical: md,
    horizontal: lg,
  );
  
  /// Screen padding - 16px
  static const EdgeInsets screenPadding = EdgeInsets.all(lg);
  
  /// Section padding - 24px
  static const EdgeInsets sectionPadding = EdgeInsets.all(xl);

  // Responsive spacing
  /// Get responsive spacing based on screen width
  /// Returns different spacing values for different screen sizes
  static double getResponsiveSpacing(
    double baseSpacing, {
    double? mobileMultiplier,
    double? tabletMultiplier,
    double? desktopMultiplier,
  }) {
    // These multipliers will be applied based on screen size
    // Default values provide good spacing for all devices
    final mobile = mobileMultiplier ?? 0.75;
    final tablet = tabletMultiplier ?? 1.0;
    final desktop = desktopMultiplier ?? 1.25;
    
    // For now, return base spacing
    // This can be enhanced with MediaQuery context later
    return baseSpacing;
  }

  // Spacing utilities
  /// Get horizontal spacing
  static EdgeInsets horizontal(double spacing) => 
      EdgeInsets.symmetric(horizontal: spacing);
  
  /// Get vertical spacing
  static EdgeInsets vertical(double spacing) => 
      EdgeInsets.symmetric(vertical: spacing);
  
  /// Get all-around spacing
  static EdgeInsets all(double spacing) => EdgeInsets.all(spacing);
  
  /// Get top spacing only
  static EdgeInsets top(double spacing) => EdgeInsets.only(top: spacing);
  
  /// Get bottom spacing only
  static EdgeInsets bottom(double spacing) => EdgeInsets.only(bottom: spacing);
  
  /// Get left spacing only
  static EdgeInsets left(double spacing) => EdgeInsets.only(left: spacing);
  
  /// Get right spacing only
  static EdgeInsets right(double spacing) => EdgeInsets.only(right: spacing);
}
