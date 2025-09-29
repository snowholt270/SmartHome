/// Extended profile attributes for a user account.
class UserProfile {
  const UserProfile({
    this.phoneNumber,
    this.address,
    this.city,
    this.state,
    this.country,
    this.licenseNumber,
    this.companyName,
    this.yearsOfExperience,
  });

  factory UserProfile.fromJson(Map<String, dynamic> json) {
    return UserProfile(
      phoneNumber: json['phone_number'] as String?,
      address: json['address'] as String?,
      city: json['city'] as String?,
      state: json['state'] as String?,
      country: json['country'] as String?,
      licenseNumber: json['license_number'] as String?,
      companyName: json['company_name'] as String?,
      yearsOfExperience: _parseYears(json['years_of_experience']),
    );
  }

  /// Builds a profile object when the backing API value may be null.
  static UserProfile? fromNullable(Map<String, dynamic>? json) {
    if (json == null || json.isEmpty) {
      return null;
    }
    return UserProfile.fromJson(json);
  }

  final String? phoneNumber;
  final String? address;
  final String? city;
  final String? state;
  final String? country;
  final String? licenseNumber;
  final String? companyName;
  final int? yearsOfExperience;

  /// Whether the profile has professional-only fields populated.
  bool get hasProfessionalDetails =>
      (licenseNumber?.isNotEmpty ?? false) ||
      (companyName?.isNotEmpty ?? false) ||
      yearsOfExperience != null;

  Map<String, dynamic> toJson() {
    return {
      'phone_number': phoneNumber,
      'address': address,
      'city': city,
      'state': state,
      'country': country,
      'license_number': licenseNumber,
      'company_name': companyName,
      'years_of_experience': yearsOfExperience,
    }..removeWhere((key, value) => value == null);
  }

  UserProfile copyWith({
    String? phoneNumber,
    String? address,
    String? city,
    String? state,
    String? country,
    String? licenseNumber,
    String? companyName,
    int? yearsOfExperience,
    bool unsetYearsOfExperience = false,
  }) {
    return UserProfile(
      phoneNumber: phoneNumber ?? this.phoneNumber,
      address: address ?? this.address,
      city: city ?? this.city,
      state: state ?? this.state,
      country: country ?? this.country,
      licenseNumber: licenseNumber ?? this.licenseNumber,
      companyName: companyName ?? this.companyName,
      yearsOfExperience: unsetYearsOfExperience
          ? null
          : yearsOfExperience ?? this.yearsOfExperience,
    );
  }

  static int? _parseYears(Object? value) {
    if (value == null) {
      return null;
    }
    if (value is int) {
      return value;
    }
    if (value is double) {
      return value.round();
    }
    if (value is String) {
      return int.tryParse(value);
    }
    return null;
  }
}
