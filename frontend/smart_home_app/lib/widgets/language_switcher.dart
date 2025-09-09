import 'package:flutter/material.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';
import '../theme/app_spacing.dart';

class LanguageSwitcher extends StatelessWidget {
  final String currentLanguage;
  final ValueChanged<String> onLanguageChanged;

  const LanguageSwitcher({
    super.key,
    required this.currentLanguage,
    required this.onLanguageChanged,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        _buildLanguageButton('EN', currentLanguage == 'EN'),
        const SizedBox(width: AppSpacing.spacing2),
        _buildLanguageButton('FR', currentLanguage == 'FR'),
      ],
    );
  }

  Widget _buildLanguageButton(String language, bool isSelected) {
    return GestureDetector(
      onTap: () => onLanguageChanged(language),
      child: Container(
        padding: const EdgeInsets.symmetric(
          horizontal: AppSpacing.spacing4,
          vertical: AppSpacing.spacing2,
        ),
        decoration: BoxDecoration(
          color: isSelected ? AppColors.primary : Colors.transparent,
          border: Border.all(
            color: AppColors.neutralLight,
            width: 1,
          ),
          borderRadius: BorderRadius.circular(AppSpacing.spacing2),
        ),
        child: Text(
          language,
          style: AppTypography.buttonSmall.copyWith(
            color: isSelected ? AppColors.white : AppColors.neutralDark,
          ),
        ),
      ),
    );
  }
}




