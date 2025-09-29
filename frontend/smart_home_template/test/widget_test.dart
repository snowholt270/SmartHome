// This is a basic Flutter widget test.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:smart_home_template/config/environment_config.dart';
import 'package:smart_home_template/core/page_template.dart';
import 'package:smart_home_template/main.dart';
import 'package:smart_home_template/providers/app_providers.dart';

void main() {
  setUp(() {
    SharedPreferences.setMockInitialValues(<String, Object>{});
  });

  testWidgets('SmartHomeTemplateApp builds with provider overrides', (
    WidgetTester tester,
  ) async {
    tester.view.physicalSize = const Size(1280, 720);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final prefs = await SharedPreferences.getInstance();

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          sharedPreferencesProvider.overrideWithValue(prefs),
          environmentConfigProvider.overrideWithValue(EnvironmentConfig.test()),
        ],
        child: const SmartHomeTemplateApp(),
      ),
    );

    await tester.pumpAndSettle();

    expect(find.byType(MaterialApp), findsOneWidget);
    expect(find.textContaining('Smart Home'), findsWidgets);
  });

  testWidgets('PageTemplate shows overlay sidebar on mobile viewport', (
    WidgetTester tester,
  ) async {
    tester.view.physicalSize = const Size(400, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final prefs = await SharedPreferences.getInstance();

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          sharedPreferencesProvider.overrideWithValue(prefs),
          environmentConfigProvider.overrideWithValue(EnvironmentConfig.test()),
        ],
        child: const MaterialApp(
          home: PageTemplate(content: Center(child: Text('Body content'))),
        ),
      ),
    );

    await tester.pump();

    expect(find.byType(AppSidebar), findsNothing);

    await tester.tap(find.byIcon(Icons.menu));
    await tester.pumpAndSettle();

    expect(
      find.byType(AppSidebar),
      findsOneWidget,
      reason: 'Overlay sidebar should open on mobile',
    );

    await tester.tap(find.byKey(const ValueKey('sidebar-overlay-dismiss')));
    await tester.pumpAndSettle();

    expect(
      find.byType(AppSidebar),
      findsNothing,
      reason: 'Overlay sidebar should close when backdrop tapped',
    );
  });
}
