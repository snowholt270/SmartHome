import '../user/user_account.dart';

/// Outcome of an authentication-related API call.
class AuthResult {
  const AuthResult._({
    required this.success,
    this.message,
    this.error,
    this.user,
    this.requiresEmailVerification = false,
    this.requiresTwoFactor = false,
    this.token,
  });

  factory AuthResult.success({
    String? message,
    UserAccount? user,
    bool requiresEmailVerification = false,
    bool requiresTwoFactor = false,
    String? token,
  }) {
    return AuthResult._(
      success: true,
      message: message,
      user: user,
      requiresEmailVerification: requiresEmailVerification,
      requiresTwoFactor: requiresTwoFactor,
      token: token,
    );
  }

  factory AuthResult.error(String message) {
    return AuthResult._(success: false, error: message);
  }

  final bool success;
  final String? message;
  final String? error;
  final UserAccount? user;
  final bool requiresEmailVerification;
  final bool requiresTwoFactor;
  final String? token;

  bool get hasError => !success;
}
