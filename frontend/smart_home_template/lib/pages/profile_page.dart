import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/page_template.dart';
import '../widgets/app_button.dart';
import '../widgets/app_card.dart';
import '../providers/app_providers.dart';

/// Profile page for viewing and editing user information
class ProfilePage extends ConsumerStatefulWidget {
  const ProfilePage({super.key});

  @override
  ConsumerState<ProfilePage> createState() => _ProfilePageState();
}

class _ProfilePageState extends ConsumerState<ProfilePage> {
  final _formKey = GlobalKey<FormState>();
  final _firstNameController = TextEditingController();
  final _lastNameController = TextEditingController();
  final _phoneController = TextEditingController();
  final _addressController = TextEditingController();
  final _cityController = TextEditingController();
  final _stateController = TextEditingController();
  final _countryController = TextEditingController();
  final _licenseController = TextEditingController();
  final _companyController = TextEditingController();
  final _experienceController = TextEditingController();

  bool _isEditing = false;
  Map<String, dynamic>? _userData;
  String _selectedUserType = 'buyer';

  @override
  void initState() {
    super.initState();
    _loadUserData();
  }

  @override
  void dispose() {
    _firstNameController.dispose();
    _lastNameController.dispose();
    _phoneController.dispose();
    _addressController.dispose();
    _cityController.dispose();
    _stateController.dispose();
    _countryController.dispose();
    _licenseController.dispose();
    _companyController.dispose();
    _experienceController.dispose();
    super.dispose();
  }

  Future<void> _loadUserData() async {
    final result = await ref.read(authControllerProvider.notifier).refreshProfile();

    if (result.success && result.user != null) {
      setState(() {
        _userData = result.user;
        _selectedUserType = result.user!['user_type'] ?? 'buyer';
        _populateFields();
      });
    } else {
      _showSnackBar(result.error ?? 'Failed to load profile');
    }
  }

  void _populateFields() {
    if (_userData == null) return;

    _firstNameController.text = _userData!['first_name'] ?? '';
    _lastNameController.text = _userData!['last_name'] ?? '';
    
    final profile = _userData!['profile'];
    if (profile != null) {
      _phoneController.text = profile['phone_number'] ?? '';
      _addressController.text = profile['address'] ?? '';
      _cityController.text = profile['city'] ?? '';
      _stateController.text = profile['state'] ?? '';
      _countryController.text = profile['country'] ?? '';
      _licenseController.text = profile['license_number'] ?? '';
      _companyController.text = profile['company_name'] ?? '';
      _experienceController.text = profile['years_of_experience']?.toString() ?? '';
    }
  }

  @override
  Widget build(BuildContext context) {
    return PageTemplate(
      content: _buildMainContent(context),
      sidebar: const AppSidebar(),
      footer: const AppFooter(),
    );
  }

  Widget _buildMainContent(BuildContext context) {
    final authState = ref.watch(authControllerProvider);
    final isLoading = authState.isLoading && _userData == null;

    if (isLoading) {
      return const Center(
        child: CircularProgressIndicator(),
      );
    }

    if (_userData == null) {
      return Center(
        child: AppCard(
          child: Column(
            children: [
              const Icon(
                Icons.error_outline,
                size: 64,
                color: Colors.red,
              ),
              const SizedBox(height: 16),
              Text(
                'Failed to load profile',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 16),
              AppButton(
                text: 'Retry',
                onPressed: _loadUserData,
              ),
            ],
          ),
        ),
      );
    }

    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Profile',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              Row(
                children: [
                  if (_isEditing) ...[
                    AppButton(
                      text: 'Cancel',
                      type: AppButtonType.outline,
                      onPressed: () {
                        setState(() {
                          _isEditing = false;
                        });
                        _populateFields(); // Reset fields
                      },
                    ),
                    const SizedBox(width: 16),
                    AppButton(
                      text: 'Save',
                      onPressed: _saveProfile,
                      isLoading: isLoading,
                    ),
                  ] else ...[
                    AppButton(
                      text: 'Edit',
                      icon: const Icon(Icons.edit, size: 20),
                      onPressed: () {
                        setState(() {
                          _isEditing = true;
                        });
                      },
                    ),
                  ],
                ],
              ),
            ],
          ),
          const SizedBox(height: 24),

          // Profile Form
          Form(
            key: _formKey,
            child: Column(
              children: [
                // Basic Information Card
                AppCardWithHeader(
                  title: 'Basic Information',
                  subtitle: 'Your personal details',
                  child: _buildBasicInfoForm(),
                ),
                const SizedBox(height: 24),

                // Contact Information Card
                AppCardWithHeader(
                  title: 'Contact Information',
                  subtitle: 'Your contact details',
                  child: _buildContactInfoForm(),
                ),
                const SizedBox(height: 24),

                // Professional Information Card (for agents)
                if (_selectedUserType == 'agent') ...[
                  AppCardWithHeader(
                    title: 'Professional Information',
                    subtitle: 'Your real estate credentials',
                    child: _buildProfessionalInfoForm(),
                  ),
                  const SizedBox(height: 24),
                ],

                // Account Information Card
                AppCardWithHeader(
                  title: 'Account Information',
                  subtitle: 'Your account details',
                  child: _buildAccountInfo(),
                ),
                const SizedBox(height: 24),

                // Sign Out Button
                AppCard(
                  child: Column(
                    children: [
                      const Icon(
                        Icons.logout,
                        size: 48,
                        color: Colors.red,
                      ),
                      const SizedBox(height: 16),
                      Text(
                        'Sign Out',
                        style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          color: Colors.red,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        'Sign out of your account',
                        style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                          color: Colors.grey[600],
                        ),
                      ),
                      const SizedBox(height: 16),
                      AppButton(
                        text: 'Sign Out',
                        type: AppButtonType.outline,
                        backgroundColor: Colors.red,
                        textColor: Colors.red,
                        onPressed: _handleSignOut,
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBasicInfoForm() {
    return Column(
      children: [
        Row(
          children: [
            Expanded(
              child: TextFormField(
                controller: _firstNameController,
                decoration: const InputDecoration(
                  labelText: 'First Name',
                  prefixIcon: Icon(Icons.person_outlined),
                ),
                enabled: _isEditing,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'First name is required';
                  }
                  return null;
                },
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: TextFormField(
                controller: _lastNameController,
                decoration: const InputDecoration(
                  labelText: 'Last Name',
                ),
                enabled: _isEditing,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Last name is required';
                  }
                  return null;
                },
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        DropdownButtonFormField<String>(
          value: _selectedUserType,
          decoration: const InputDecoration(
            labelText: 'User Type',
            prefixIcon: Icon(Icons.work_outlined),
          ),
          items: const [
            DropdownMenuItem(value: 'buyer', child: Text('Buyer')),
            DropdownMenuItem(value: 'seller', child: Text('Seller')),
            DropdownMenuItem(value: 'agent', child: Text('Real Estate Agent')),
          ],
          onChanged: _isEditing ? (value) {
            setState(() {
              _selectedUserType = value!;
            });
          } : null,
        ),
      ],
    );
  }

  Widget _buildContactInfoForm() {
    return Column(
      children: [
        TextFormField(
          controller: _phoneController,
          keyboardType: TextInputType.phone,
          decoration: const InputDecoration(
            labelText: 'Phone Number',
            prefixIcon: Icon(Icons.phone_outlined),
          ),
          enabled: _isEditing,
        ),
        const SizedBox(height: 16),
        TextFormField(
          controller: _addressController,
          decoration: const InputDecoration(
            labelText: 'Address',
            prefixIcon: Icon(Icons.home_outlined),
          ),
          enabled: _isEditing,
          maxLines: 2,
        ),
        const SizedBox(height: 16),
        Row(
          children: [
            Expanded(
              child: TextFormField(
                controller: _cityController,
                decoration: const InputDecoration(
                  labelText: 'City',
                  prefixIcon: Icon(Icons.location_city_outlined),
                ),
                enabled: _isEditing,
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: TextFormField(
                controller: _stateController,
                decoration: const InputDecoration(
                  labelText: 'State',
                ),
                enabled: _isEditing,
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        TextFormField(
          controller: _countryController,
          decoration: const InputDecoration(
            labelText: 'Country',
            prefixIcon: Icon(Icons.public_outlined),
          ),
          enabled: _isEditing,
        ),
      ],
    );
  }

  Widget _buildProfessionalInfoForm() {
    return Column(
      children: [
        TextFormField(
          controller: _licenseController,
          decoration: const InputDecoration(
            labelText: 'License Number',
            prefixIcon: Icon(Icons.badge_outlined),
          ),
          enabled: _isEditing,
        ),
        const SizedBox(height: 16),
        TextFormField(
          controller: _companyController,
          decoration: const InputDecoration(
            labelText: 'Company Name',
            prefixIcon: Icon(Icons.business_outlined),
          ),
          enabled: _isEditing,
        ),
        const SizedBox(height: 16),
        TextFormField(
          controller: _experienceController,
          keyboardType: TextInputType.number,
          decoration: const InputDecoration(
            labelText: 'Years of Experience',
            prefixIcon: Icon(Icons.timeline_outlined),
          ),
          enabled: _isEditing,
        ),
      ],
    );
  }

  Widget _buildAccountInfo() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildInfoRow('Email', _userData!['email'] ?? ''),
        _buildInfoRow('Username', _userData!['username'] ?? ''),
        _buildInfoRow(
          'User Type',
          ref
              .read(authControllerProvider.notifier)
              .getUserTypeDisplay(_userData!['user_type'] ?? ''),
        ),
        _buildInfoRow('Email Verified', _userData!['is_email_verified'] == true ? 'Yes' : 'No'),
        _buildInfoRow('Phone Verified', _userData!['is_phone_verified'] == true ? 'Yes' : 'No'),
        _buildInfoRow('2FA Enabled', _userData!['is_2fa_enabled'] == true ? 'Yes' : 'No'),
        _buildInfoRow('Member Since', _formatDate(_userData!['created_at'])),
        if (_userData!['last_login'] != null)
          _buildInfoRow('Last Login', _formatDate(_userData!['last_login'])),
      ],
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 120,
            child: Text(
              label,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                fontWeight: FontWeight.w500,
                color: Colors.grey[700],
              ),
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: Theme.of(context).textTheme.bodyMedium,
            ),
          ),
        ],
      ),
    );
  }

  String _formatDate(String? dateString) {
    if (dateString == null) return 'N/A';
    try {
      final date = DateTime.parse(dateString);
      return '${date.day}/${date.month}/${date.year}';
    } catch (e) {
      return 'Invalid date';
    }
  }

  Future<void> _saveProfile() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() {
      _isEditing = false;
    });

    final result = await ref.read(authControllerProvider.notifier).updateProfile(
      firstName: _firstNameController.text,
      lastName: _lastNameController.text,
      phoneNumber: _phoneController.text,
      address: _addressController.text,
      city: _cityController.text,
      region: _stateController.text,
      country: _countryController.text,
      licenseNumber: _licenseController.text,
      companyName: _companyController.text,
      yearsOfExperience: _experienceController.text.isNotEmpty 
          ? int.tryParse(_experienceController.text) 
          : null,
    );

    if (result.success) {
      _showSnackBar('Profile updated successfully!');
      await _loadUserData(); // Reload data
    } else {
      _showSnackBar(result.error ?? 'Failed to update profile');
    }
  }

  Future<void> _handleSignOut() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Sign Out'),
        content: const Text('Are you sure you want to sign out?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('Sign Out'),
          ),
        ],
      ),
    );

    if (confirmed == true) {
      await ref.read(authControllerProvider.notifier).logout();
      _showSnackBar('Signed out successfully');
      Navigator.of(context).pop();
    }
  }

  void _showSnackBar(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        duration: const Duration(seconds: 3),
      ),
    );
  }
}
