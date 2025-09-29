import 'dart:math' as math;

import 'package:flutter/widgets.dart';

import 'layout_breakpoints.dart';

/// Computed layout metrics for key structural widgets such as [PageTemplate].
@immutable
class PageLayoutMetrics {
  const PageLayoutMetrics._({
    required this.layoutSize,
    required this.hasPersistentSidebar,
    required this.hasOverlaySidebar,
    required this.persistentSidebarWidth,
    required this.overlaySidebarWidth,
    required this.headerHeight,
    required this.footerHeight,
    required this.contentPadding,
    required this.headerPadding,
    required this.footerPadding,
    required this.contentMaxWidth,
  });

  /// Active layout bucket.
  final LayoutSize layoutSize;

  /// Whether a sidebar should persist alongside the main content.
  final bool hasPersistentSidebar;

  /// Whether a sidebar should appear as an overlay.
  final bool hasOverlaySidebar;

  /// Width of the persistent sidebar when [hasPersistentSidebar] is true.
  final double persistentSidebarWidth;

  /// Width of the overlay sidebar when [hasOverlaySidebar] is true.
  final double overlaySidebarWidth;

  /// Reserved height for the header region.
  final double headerHeight;

  /// Reserved height for the footer region.
  final double footerHeight;

  /// Padding applied around the primary content area.
  final EdgeInsets contentPadding;

  /// Padding applied within the header region.
  final EdgeInsets headerPadding;

  /// Padding applied within the footer region.
  final EdgeInsets footerPadding;

  /// Maximum width for the main content column.
  final double contentMaxWidth;

  /// Convenience getter for mobile layout checks.
  bool get isMobile => layoutSize == LayoutSize.mobile;

  /// Convenience getter for tablet layout checks.
  bool get isTablet => layoutSize == LayoutSize.tablet;

  /// Convenience getter for desktop layout checks.
  bool get isDesktop => layoutSize == LayoutSize.desktop;

  /// Convenience getter for widescreen layout checks.
  bool get isWidescreen => layoutSize == LayoutSize.widescreen;

  /// Resolve layout metrics for a given viewport [size].
  factory PageLayoutMetrics.fromSize(Size size) {
    final layoutSize = LayoutBreakpoints.sizeForSize(size);
    switch (layoutSize) {
      case LayoutSize.mobile:
        return PageLayoutMetrics._(
          layoutSize: layoutSize,
          hasPersistentSidebar: false,
          hasOverlaySidebar: true,
          persistentSidebarWidth: 0,
          overlaySidebarWidth: math.min(
            math.max(size.width * 0.9, 260.0),
            size.width,
          ),
          headerHeight: 56,
          footerHeight: 56,
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 20,
            vertical: 16,
          ),
          headerPadding: const EdgeInsets.symmetric(
            horizontal: 20,
            vertical: 12,
          ),
          footerPadding: const EdgeInsets.symmetric(
            horizontal: 20,
            vertical: 12,
          ),
          contentMaxWidth: double.infinity,
        );
      case LayoutSize.tablet:
        final sidebarWidth = math.min(
          math.max(size.width * 0.26, 240.0),
          320.0,
        );
        return PageLayoutMetrics._(
          layoutSize: layoutSize,
          hasPersistentSidebar: true,
          hasOverlaySidebar: false,
          persistentSidebarWidth: sidebarWidth,
          overlaySidebarWidth: sidebarWidth,
          headerHeight: 64,
          footerHeight: 56,
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 24,
            vertical: 20,
          ),
          headerPadding: const EdgeInsets.symmetric(
            horizontal: 24,
            vertical: 12,
          ),
          footerPadding: const EdgeInsets.symmetric(
            horizontal: 24,
            vertical: 12,
          ),
          contentMaxWidth: 900,
        );
      case LayoutSize.desktop:
        final sidebarWidth = math.min(
          math.max(size.width * 0.22, 260.0),
          340.0,
        );
        return PageLayoutMetrics._(
          layoutSize: layoutSize,
          hasPersistentSidebar: true,
          hasOverlaySidebar: false,
          persistentSidebarWidth: sidebarWidth,
          overlaySidebarWidth: sidebarWidth,
          headerHeight: 72,
          footerHeight: 64,
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 32,
            vertical: 24,
          ),
          headerPadding: const EdgeInsets.symmetric(
            horizontal: 32,
            vertical: 16,
          ),
          footerPadding: const EdgeInsets.symmetric(
            horizontal: 32,
            vertical: 16,
          ),
          contentMaxWidth: 1100,
        );
      case LayoutSize.widescreen:
        final sidebarWidth = math.min(
          math.max(size.width * 0.18, 300.0),
          380.0,
        );
        return PageLayoutMetrics._(
          layoutSize: layoutSize,
          hasPersistentSidebar: true,
          hasOverlaySidebar: false,
          persistentSidebarWidth: sidebarWidth,
          overlaySidebarWidth: sidebarWidth,
          headerHeight: 80,
          footerHeight: 64,
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 40,
            vertical: 28,
          ),
          headerPadding: const EdgeInsets.symmetric(
            horizontal: 40,
            vertical: 18,
          ),
          footerPadding: const EdgeInsets.symmetric(
            horizontal: 40,
            vertical: 18,
          ),
          contentMaxWidth: 1280,
        );
    }
  }
}

/// Public entry points for computing responsive metrics.
class ResponsiveLayout {
  const ResponsiveLayout._();

  /// Resolve [PageLayoutMetrics] for the provided [context].
  static PageLayoutMetrics pageMetrics(BuildContext context) =>
      PageLayoutMetrics.fromSize(MediaQuery.of(context).size);

  /// Resolve the active [LayoutSize] for the provided [context].
  static LayoutSize layoutSizeOf(BuildContext context) =>
      LayoutBreakpoints.sizeOf(context);
}

/// Convenience extensions for retrieving responsive layout data.
extension ResponsiveContext on BuildContext {
  /// Layout metrics for `PageTemplate` and related structural widgets.
  PageLayoutMetrics get pageLayoutMetrics => ResponsiveLayout.pageMetrics(this);

  /// Layout size bucket based on the current viewport width.
  LayoutSize get layoutSize => ResponsiveLayout.layoutSizeOf(this);
}
