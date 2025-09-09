import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'app_colors.dart';
import 'app_typography.dart';
import 'app_spacing.dart';

/// SmartHome Realtor App Theme
class AppTheme {
  static ThemeData get lightTheme {
    return ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.primary,
        brightness: Brightness.light,
        primary: AppColors.primary,
        secondary: AppColors.secondary,
        surface: AppColors.white,
        background: AppColors.neutralBg,
        error: AppColors.error,
      ),
      textTheme: TextTheme(
        displayLarge: AppTypography.heading1.copyWith(color: AppColors.neutralDark),
        displayMedium: AppTypography.heading2.copyWith(color: AppColors.neutralDark),
        displaySmall: AppTypography.heading3.copyWith(color: AppColors.neutralDark),
        headlineLarge: AppTypography.heading4.copyWith(color: AppColors.neutralDark),
        headlineMedium: AppTypography.heading4.copyWith(color: AppColors.neutralDark),
        headlineSmall: AppTypography.heading4.copyWith(color: AppColors.neutralDark),
        titleLarge: AppTypography.heading3.copyWith(color: AppColors.neutralDark),
        titleMedium: AppTypography.heading4.copyWith(color: AppColors.neutralDark),
        titleSmall: AppTypography.label.copyWith(color: AppColors.neutralDark),
        bodyLarge: AppTypography.bodyLarge.copyWith(color: AppColors.neutralMedium),
        bodyMedium: AppTypography.bodyMedium.copyWith(color: AppColors.neutralMedium),
        bodySmall: AppTypography.bodySmall.copyWith(color: AppColors.neutralMedium),
        labelLarge: AppTypography.button.copyWith(color: AppColors.white),
        labelMedium: AppTypography.buttonSmall.copyWith(color: AppColors.white),
        labelSmall: AppTypography.caption.copyWith(color: AppColors.neutralMedium),
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: AppColors.white,
        foregroundColor: AppColors.neutralDark,
        elevation: 0,
        centerTitle: false,
        titleTextStyle: AppTypography.heading4.copyWith(color: AppColors.primary),
        systemOverlayStyle: const SystemUiOverlayStyle(
          statusBarColor: Colors.transparent,
          statusBarIconBrightness: Brightness.dark,
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: AppColors.primary,
          foregroundColor: AppColors.white,
          elevation: 0,
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.spacing6,
            vertical: AppSpacing.spacing4,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.spacing2),
          ),
          textStyle: AppTypography.button,
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: AppColors.primary,
          side: const BorderSide(color: AppColors.primary),
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.spacing6,
            vertical: AppSpacing.spacing4,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.spacing2),
          ),
          textStyle: AppTypography.button,
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(
          foregroundColor: AppColors.primary,
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.spacing4,
            vertical: AppSpacing.spacing2,
          ),
          textStyle: AppTypography.button,
        ),
      ),
      cardTheme: CardThemeData(
        color: AppColors.white,
        elevation: 2,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppSpacing.spacing3),
        ),
        margin: const EdgeInsets.all(AppSpacing.spacing2),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: AppColors.neutralBg,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(AppSpacing.spacing2),
          borderSide: const BorderSide(color: AppColors.neutralLight),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(AppSpacing.spacing2),
          borderSide: const BorderSide(color: AppColors.neutralLight),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(AppSpacing.spacing2),
          borderSide: const BorderSide(color: AppColors.primary, width: 2),
        ),
        errorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(AppSpacing.spacing2),
          borderSide: const BorderSide(color: AppColors.error),
        ),
        contentPadding: const EdgeInsets.symmetric(
          horizontal: AppSpacing.spacing4,
          vertical: AppSpacing.spacing3,
        ),
      ),
      dividerTheme: const DividerThemeData(
        color: AppColors.neutralLight,
        thickness: 1,
        space: 1,
      ),
    );
  }
}
