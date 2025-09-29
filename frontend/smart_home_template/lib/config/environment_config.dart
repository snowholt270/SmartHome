import 'package:flutter/foundation.dart';

/// Indicates the build environment the app is currently targeting.
enum AppEnvironment { development, staging, production }

/// Holds runtime configuration such as API endpoints and timeouts.
class EnvironmentConfig {
  const EnvironmentConfig({
    required this.environment,
    required this.apiBaseUrl,
    this.authBasePath = 'user/',
    this.connectTimeout = const Duration(seconds: 15),
    this.receiveTimeout = const Duration(seconds: 15),
  });

  /// Creates a configuration instance using compile-time environment values.
  factory EnvironmentConfig.fromDefaults() {
    final envName = const String.fromEnvironment(
      'APP_ENV',
      defaultValue: 'development',
    );
    final environment = _parseEnvironment(envName);
    final apiBase = const String.fromEnvironment(
      'API_BASE_URL',
      defaultValue: 'http://127.0.0.1:8000/',
    );

    return EnvironmentConfig(
      environment: environment,
      apiBaseUrl: Uri.parse(_ensureTrailingSlash(apiBase)),
    );
  }

  /// Provides an easily overridable configuration for tests.
  factory EnvironmentConfig.test({
    AppEnvironment environment = AppEnvironment.development,
    Uri? apiBaseUrl,
    String authBasePath = 'user/',
  }) {
    return EnvironmentConfig(
      environment: environment,
      apiBaseUrl: apiBaseUrl ?? Uri.parse('http://localhost:8000/'),
      authBasePath: authBasePath,
    );
  }

  /// The active application environment.
  final AppEnvironment environment;

  /// Base URL for the Django REST API. Always expected to include a trailing slash.
  final Uri apiBaseUrl;

  /// Prefix used for authentication endpoints relative to [apiBaseUrl].
  final String authBasePath;

  /// Default HTTP connection timeout.
  final Duration connectTimeout;

  /// Default HTTP receive timeout.
  final Duration receiveTimeout;

  /// Resolves any API-relative [path] against [apiBaseUrl].
  Uri resolveApiPath(String path) {
    final normalized = _normalizePath(path);
    return apiBaseUrl.resolve(normalized);
  }

  /// Base URL for authentication-related requests.
  Uri get authBaseUrl {
    final normalized = authBasePath.endsWith('/')
        ? authBasePath
        : '$authBasePath/';
    return resolveApiPath(normalized);
  }

  /// Resolves an authentication endpoint (e.g. `login/`) under [authBaseUrl].
  Uri authEndpoint(String path) {
    final normalized = _normalizePath(path);
    return authBaseUrl.resolve(normalized);
  }

  /// Human-friendly environment label.
  String get environmentName => describeEnum(environment);

  bool get isDevelopment => environment == AppEnvironment.development;
  bool get isStaging => environment == AppEnvironment.staging;
  bool get isProduction => environment == AppEnvironment.production;

  /// Returns a copy with selective overrides.
  EnvironmentConfig copyWith({
    AppEnvironment? environment,
    Uri? apiBaseUrl,
    String? authBasePath,
    Duration? connectTimeout,
    Duration? receiveTimeout,
  }) {
    return EnvironmentConfig(
      environment: environment ?? this.environment,
      apiBaseUrl: apiBaseUrl ?? this.apiBaseUrl,
      authBasePath: authBasePath ?? this.authBasePath,
      connectTimeout: connectTimeout ?? this.connectTimeout,
      receiveTimeout: receiveTimeout ?? this.receiveTimeout,
    );
  }

  static AppEnvironment _parseEnvironment(String value) {
    switch (value.toLowerCase()) {
      case 'production':
      case 'prod':
        return AppEnvironment.production;
      case 'staging':
        return AppEnvironment.staging;
      case 'development':
      case 'dev':
      default:
        return AppEnvironment.development;
    }
  }

  static String _normalizePath(String path) {
    if (path.isEmpty) {
      return path;
    }
    var normalized = path;
    if (normalized.startsWith('/')) {
      normalized = normalized.substring(1);
    }
    return normalized;
  }

  static String _ensureTrailingSlash(String value) {
    return value.endsWith('/') ? value : '$value/';
  }
}
