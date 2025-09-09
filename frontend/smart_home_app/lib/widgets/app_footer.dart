import 'package:flutter/material.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';
import '../theme/app_spacing.dart';

/// SmartHome Realtor Footer Component
class AppFooter extends StatelessWidget {
  final String companyName;
  final String tagline;
  final String email;
  final String phone;
  final List<FooterLink> quickLinks;
  final String copyright;

  const AppFooter({
    super.key,
    required this.companyName,
    required this.tagline,
    required this.email,
    required this.phone,
    required this.quickLinks,
    required this.copyright,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      color: AppColors.neutralDark,
      child: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(AppSpacing.spacing8),
            child: Column(
              children: [
                // Company Info
                _buildCompanySection(),
                const SizedBox(height: AppSpacing.spacing8),
                
                // Quick Links
                _buildQuickLinksSection(),
                const SizedBox(height: AppSpacing.spacing8),
                
                // Contact Info
                _buildContactSection(),
              ],
            ),
          ),
          
          // Copyright
          Container(
            width: double.infinity,
            padding: const EdgeInsets.symmetric(
              horizontal: AppSpacing.spacing8,
              vertical: AppSpacing.spacing4,
            ),
            decoration: const BoxDecoration(
              border: Border(
                top: BorderSide(
                  color: AppColors.neutralMedium,
                  width: 1,
                ),
              ),
            ),
            child: Text(
              copyright,
              style: AppTypography.caption.copyWith(
                color: AppColors.neutralLight,
              ),
              textAlign: TextAlign.center,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCompanySection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Logo placeholder
        Row(
          children: [
            Container(
              width: 32,
              height: 32,
              decoration: BoxDecoration(
                color: AppColors.primary,
                borderRadius: BorderRadius.circular(AppSpacing.spacing2),
              ),
              child: const Icon(
                Icons.home,
                color: AppColors.white,
                size: 20,
              ),
            ),
            const SizedBox(width: AppSpacing.spacing3),
            Text(
              companyName,
              style: AppTypography.heading4.copyWith(
                color: AppColors.white,
              ),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.spacing4),
        Text(
          tagline,
          style: AppTypography.bodyMedium.copyWith(
            color: AppColors.neutralLight,
          ),
        ),
      ],
    );
  }

  Widget _buildQuickLinksSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Quick Links',
          style: AppTypography.heading4.copyWith(
            color: AppColors.white,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing4),
        ...quickLinks.map((link) => Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.spacing2),
          child: GestureDetector(
            onTap: link.onTap,
            child: Text(
              link.title,
              style: AppTypography.bodyMedium.copyWith(
                color: AppColors.neutralLight,
              ),
            ),
          ),
        )),
      ],
    );
  }

  Widget _buildContactSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Contact',
          style: AppTypography.heading4.copyWith(
            color: AppColors.white,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing4),
        _buildContactItem(Icons.email, email),
        const SizedBox(height: AppSpacing.spacing2),
        _buildContactItem(Icons.phone, phone),
      ],
    );
  }

  Widget _buildContactItem(IconData icon, String text) {
    return Row(
      children: [
        Icon(
          icon,
          color: AppColors.neutralLight,
          size: 16,
        ),
        const SizedBox(width: AppSpacing.spacing2),
        Text(
          text,
          style: AppTypography.bodyMedium.copyWith(
            color: AppColors.neutralLight,
          ),
        ),
      ],
    );
  }
}

/// Footer Link Model
class FooterLink {
  final String title;
  final VoidCallback? onTap;

  const FooterLink({
    required this.title,
    this.onTap,
  });
}




