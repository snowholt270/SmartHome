import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_home_template/core/responsive/layout_breakpoints.dart';
import 'package:smart_home_template/core/responsive/page_layout_metrics.dart';

void main() {
  group('PageLayoutMetrics', () {
    test('mobile layout provides overlay sidebar and infinite max width', () {
      const size = Size(480, 800);

      final metrics = PageLayoutMetrics.fromSize(size);

      expect(metrics.layoutSize, LayoutSize.mobile);
      expect(metrics.hasPersistentSidebar, isFalse);
      expect(metrics.hasOverlaySidebar, isTrue);
      expect(metrics.overlaySidebarWidth, closeTo(size.width * 0.9, 0.001));
      expect(metrics.contentMaxWidth, double.infinity);
      expect(metrics.headerHeight, 56);
      expect(metrics.footerHeight, 56);
    });

    test('desktop layout constrains content and keeps persistent sidebar', () {
      const size = Size(1280, 900);

      final metrics = PageLayoutMetrics.fromSize(size);

      expect(metrics.layoutSize, LayoutSize.desktop);
      expect(metrics.hasPersistentSidebar, isTrue);
      expect(metrics.hasOverlaySidebar, isFalse);
      expect(metrics.persistentSidebarWidth, inInclusiveRange(260, 340));
      expect(metrics.contentMaxWidth, 1100);
      expect(metrics.contentPadding.horizontal, greaterThan(0));
      expect(metrics.headerHeight, 72);
      expect(metrics.footerHeight, 64);
    });
  });
}
