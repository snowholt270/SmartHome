/// Supported user roles returned by the authentication API.
enum UserRole { buyer, seller, agent, unknown }

extension UserRoleX on UserRole {
  /// Canonical API key for the role.
  String get key {
    switch (this) {
      case UserRole.buyer:
        return 'buyer';
      case UserRole.seller:
        return 'seller';
      case UserRole.agent:
        return 'agent';
      case UserRole.unknown:
        return 'unknown';
    }
  }

  /// Human-friendly label for presenting to end users.
  String get displayName {
    switch (this) {
      case UserRole.buyer:
        return 'Buyer';
      case UserRole.seller:
        return 'Seller';
      case UserRole.agent:
        return 'Real Estate Agent';
      case UserRole.unknown:
        return 'Unknown';
    }
  }

  /// Whether additional professional details should be collected.
  bool get requiresProfessionalProfile => this == UserRole.agent;

  static UserRole fromKey(String? key) {
    switch (key?.toLowerCase()) {
      case 'buyer':
        return UserRole.buyer;
      case 'seller':
        return UserRole.seller;
      case 'agent':
        return UserRole.agent;
      default:
        return UserRole.unknown;
    }
  }
}
