import 'package:flutter_test/flutter_test.dart';
import 'package:smart_home_template/models/user/user_account.dart';

void main() {
  test('UserAccount parses nested profile data', () {
    final account = UserAccount.fromJson({
      'id': 12,
      'username': 'agent_jane',
      'email': 'jane@example.com',
      'first_name': 'Jane',
      'last_name': 'Doe',
      'user_type': 'agent',
      'is_email_verified': true,
      'is_phone_verified': false,
      'is_2fa_enabled': true,
      'created_at': '2024-01-01T12:00:00Z',
      'last_login': '2024-02-01T08:30:00Z',
      'profile': {
        'phone_number': '+123456789',
        'address': '123 Main St',
        'city': 'Metropolis',
        'state': 'NY',
        'country': 'USA',
        'license_number': 'AGT-12345',
        'company_name': 'Smart Realty',
        'years_of_experience': 5,
      },
    });

    expect(account.id, 12);
    expect(account.roleKey, 'agent');
    expect(account.roleLabel, 'Real Estate Agent');
    expect(account.profile?.companyName, 'Smart Realty');
    expect(account.profile?.yearsOfExperience, 5);
  });

  test('UserAccount toJson omits nulls and retains structure', () {
    final account = UserAccount.fromJson({
      'username': 'buyer1',
      'email': 'buyer@example.com',
      'first_name': 'Buyer',
      'last_name': 'One',
      'user_type': 'buyer',
      'is_email_verified': false,
      'is_phone_verified': false,
      'is_2fa_enabled': false,
      'created_at': null,
    });

    final json = account.toJson();
    expect(json['username'], 'buyer1');
    expect(json.containsKey('created_at'), isFalse);
    expect(json['user_type'], 'buyer');
  });
}
