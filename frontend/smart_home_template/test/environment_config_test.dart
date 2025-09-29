import 'package:flutter_test/flutter_test.dart';
import 'package:smart_home_template/config/environment_config.dart';

void main() {
  test('authEndpoint resolves under auth base path', () {
    final config = EnvironmentConfig.test(
      apiBaseUrl: Uri.parse('http://example.com/api/'),
      authBasePath: 'user/',
    );

    expect(
      config.authEndpoint('login/').toString(),
      'http://example.com/api/user/login/',
    );
  });

  test('resolveApiPath strips leading slash and preserves trailing slash', () {
    final config = EnvironmentConfig.test(
      apiBaseUrl: Uri.parse('http://example.com/root/'),
    );

    expect(
      config.resolveApiPath('/listing/listings/').toString(),
      'http://example.com/root/listing/listings/',
    );
  });
}
