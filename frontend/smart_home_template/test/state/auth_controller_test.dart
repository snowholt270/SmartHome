import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:smart_home_template/config/environment_config.dart';
import 'package:smart_home_template/models/auth/auth_result.dart';
import 'package:smart_home_template/models/user/user_account.dart';
import 'package:smart_home_template/models/user/user_profile.dart';
import 'package:smart_home_template/models/user/user_role.dart';
import 'package:smart_home_template/services/auth_service.dart';
import 'package:smart_home_template/state/auth_controller.dart';

Future<void> _pumpEventQueue() => Future<void>.delayed(Duration.zero);

Map<String, dynamic> _userPayload({String email = 'test@example.com'}) {
  return UserAccount(
    id: 1,
    username: 'test-user',
    email: email,
    firstName: 'Test',
    lastName: 'User',
    role: UserRole.buyer,
    isEmailVerified: true,
    isPhoneVerified: true,
    isTwoFactorEnabled: false,
    profile: const UserProfile(),
  ).toJson();
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues(<String, Object?>{});
  });

  Future<AuthController> buildController({required http.Client client}) async {
    final prefs = await SharedPreferences.getInstance();
    final config = EnvironmentConfig.test();
    final service = AuthService(
      preferences: prefs,
      config: config,
      httpClient: client,
    );
    final controller = AuthController(service);
    await _pumpEventQueue();
    return controller;
  }

  group('AuthController login', () {
    test('success updates state with user and token', () async {
      final client = MockClient((request) async {
        if (request.url.toString().endsWith('/user/login/')) {
          return http.Response(
            jsonEncode(<String, Object?>{
              'message': 'Login successful',
              'token': 'abc123',
              'user': _userPayload(),
            }),
            200,
            headers: <String, String>{'content-type': 'application/json'},
          );
        }
        return http.Response('Not Found', 404);
      });

      final controller = await buildController(client: client);
      final result = await controller.login(
        email: 'test@example.com',
        password: 'secret',
      );

      expect(result.success, isTrue);
      expect(result.token, 'abc123');
      expect(controller.state.isLoggedIn, isTrue);
      expect(controller.state.token, 'abc123');
      expect(controller.state.user?.email, 'test@example.com');
      expect(controller.state.error, isNull);
    });

    test('failure records error and keeps user logged out', () async {
      final client = MockClient((request) async {
        if (request.url.toString().endsWith('/user/login/')) {
          return http.Response(
            jsonEncode(<String, String>{'message': 'Invalid credentials'}),
            401,
            headers: <String, String>{'content-type': 'application/json'},
          );
        }
        return http.Response('Not Found', 404);
      });

      final controller = await buildController(client: client);
      final result = await controller.login(
        email: 'bad@example.com',
        password: 'nope',
      );

      expect(result, isA<AuthResult>());
      expect(result.success, isFalse);
      expect(controller.state.isLoggedIn, isFalse);
      expect(controller.state.error, isNotEmpty);
    });
  });

  test('logout clears persisted token and user', () async {
    final client = MockClient((request) async {
      if (request.url.toString().endsWith('/user/login/')) {
        return http.Response(
          jsonEncode(<String, Object?>{
            'message': 'Login successful',
            'token': 'abc123',
            'user': _userPayload(email: 'logout@example.com'),
          }),
          200,
          headers: <String, String>{'content-type': 'application/json'},
        );
      }
      return http.Response('OK', 200);
    });

    final controller = await buildController(client: client);
    await controller.login(email: 'logout@example.com', password: 'secret');
    await controller.logout();

    expect(controller.state.isLoggedIn, isFalse);
    expect(controller.state.user, isNull);
    expect(controller.state.token, isNull);
  });
}
