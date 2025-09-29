import 'package:flutter/widgets.dart';

/// Screen size buckets used across the Smart Home template.
enum LayoutSize { mobile, tablet, desktop, widescreen }

/// Breakpoint helpers for resolving layout buckets.
class LayoutBreakpoints {
  LayoutBreakpoints._();

  /// Maximum logical pixel width for the mobile layout bucket.
  static const double mobileMaxWidth = 767;

  /// Maximum logical pixel width for the tablet layout bucket.
  static const double tabletMaxWidth = 1023;

  /// Maximum logical pixel width for the desktop layout bucket.
  static const double desktopMaxWidth = 1439;

  /// Resolve the [LayoutSize] that matches the provided [width].
  static LayoutSize sizeForWidth(double width) {
    if (width <= mobileMaxWidth) {
      return LayoutSize.mobile;
    }
    if (width <= tabletMaxWidth) {
      return LayoutSize.tablet;
    }
    if (width <= desktopMaxWidth) {
      return LayoutSize.desktop;
    }
    return LayoutSize.widescreen;
  }

  /// Resolve the [LayoutSize] that matches the provided [size].
  static LayoutSize sizeForSize(Size size) => sizeForWidth(size.width);

  /// Resolve the [LayoutSize] for the active [BuildContext].
  static LayoutSize sizeOf(BuildContext context) =>
      sizeForWidth(MediaQuery.of(context).size.width);

  /// True when the width is considered mobile.
  static bool isMobile(double width) => width <= mobileMaxWidth;

  /// True when the width is considered tablet.
  static bool isTablet(double width) =>
      width > mobileMaxWidth && width <= tabletMaxWidth;

  /// True when the width is considered desktop.
  static bool isDesktop(double width) =>
      width > tabletMaxWidth && width <= desktopMaxWidth;

  /// True when the width is considered widescreen.
  static bool isWidescreen(double width) => width > desktopMaxWidth;
}
