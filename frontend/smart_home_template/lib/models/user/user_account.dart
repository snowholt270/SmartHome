import 'user_profile.dart';
import 'user_role.dart';

/// Strongly-typed representation of the authenticated user.
class UserAccount {
  const UserAccount({
    required this.id,
    required this.username,
    required this.email,
    required this.firstName,
    required this.lastName,
    required this.role,
    required this.isEmailVerified,
    required this.isPhoneVerified,
    required this.isTwoFactorEnabled,
    this.createdAt,
    this.lastLogin,
    this.profile,
  });

  factory UserAccount.fromJson(Map<String, dynamic> json) {
    return UserAccount(
      id: json['id'] as int?,
      username: json['username'] as String? ?? '',
      email: json['email'] as String? ?? '',
      firstName: json['first_name'] as String? ?? '',
      lastName: json['last_name'] as String? ?? '',
      role: UserRoleX.fromKey(json['user_type'] as String?),
      isEmailVerified: json['is_email_verified'] == true,
      isPhoneVerified: json['is_phone_verified'] == true,
      isTwoFactorEnabled: json['is_2fa_enabled'] == true,
      createdAt: _parseDate(json['created_at']),
      lastLogin: _parseDate(json['last_login']),
      profile: UserProfile.fromNullable(
        json['profile'] as Map<String, dynamic>?,
      ),
    );
  }

  final int? id;
  final String username;
  final String email;
  final String firstName;
  final String lastName;
  final UserRole role;
  final bool isEmailVerified;
  final bool isPhoneVerified;
  final bool isTwoFactorEnabled;
  final DateTime? createdAt;
  final DateTime? lastLogin;
  final UserProfile? profile;

  /// Convenience alias used by UI components bound to raw API values.
  String get roleKey => role.key;

  /// Readable label for surfaces such as the profile screen.
  String get roleLabel => role.displayName;

  /// Full name fallback used by greeting components.
  String get fullName {
    final parts = [firstName, lastName].where((value) => value.isNotEmpty);
    return parts.isEmpty ? username : parts.join(' ');
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'username': username,
      'email': email,
      'first_name': firstName,
      'last_name': lastName,
      'user_type': role.key,
      'is_email_verified': isEmailVerified,
      'is_phone_verified': isPhoneVerified,
      'is_2fa_enabled': isTwoFactorEnabled,
      'created_at': createdAt?.toIso8601String(),
      'last_login': lastLogin?.toIso8601String(),
      'profile': profile?.toJson(),
    }..removeWhere((key, value) => value == null);
  }

  UserAccount copyWith({
    int? id,
    String? username,
    String? email,
    String? firstName,
    String? lastName,
    UserRole? role,
    bool? isEmailVerified,
    bool? isPhoneVerified,
    bool? isTwoFactorEnabled,
    DateTime? createdAt,
    DateTime? lastLogin,
    UserProfile? profile,
  }) {
    return UserAccount(
      id: id ?? this.id,
      username: username ?? this.username,
      email: email ?? this.email,
      firstName: firstName ?? this.firstName,
      lastName: lastName ?? this.lastName,
      role: role ?? this.role,
      isEmailVerified: isEmailVerified ?? this.isEmailVerified,
      isPhoneVerified: isPhoneVerified ?? this.isPhoneVerified,
      isTwoFactorEnabled: isTwoFactorEnabled ?? this.isTwoFactorEnabled,
      createdAt: createdAt ?? this.createdAt,
      lastLogin: lastLogin ?? this.lastLogin,
      profile: profile ?? this.profile,
    );
  }

  static DateTime? _parseDate(Object? value) {
    if (value is String) {
      return DateTime.tryParse(value);
    }
    if (value is DateTime) {
      return value;
    }
    return null;
  }
}
