import 'package:flutter/material.dart';
import '../core/theme/app_colors.dart';
import '../core/theme/app_typography.dart';
import '../core/theme/app_spacing.dart';

/// Reusable button widget with consistent styling
/// Supports multiple button types and customization options
/// 
/// Features:
/// - Primary, secondary, outline, and text button types
/// - Icon support
/// - Loading state
/// - Disabled state
/// - Responsive sizing
class AppButton extends StatelessWidget {
  /// Button text content
  final String text;
  
  /// Button type - determines styling and behavior
  final AppButtonType type;
  
  /// Button size - determines padding and font size
  final AppButtonSize size;
  
  /// Optional icon widget
  final Widget? icon;
  
  /// Icon position relative to text
  final AppButtonIconPosition iconPosition;
  
  /// Whether button is in loading state
  final bool isLoading;
  
  /// Whether button is disabled
  final bool isDisabled;
  
  /// Button width - null for auto width
  final double? width;
  
  /// Button height - null for auto height
  final double? height;
  
  /// Custom background color
  final Color? backgroundColor;
  
  /// Custom text color
  final Color? textColor;
  
  /// Custom border color (for outline buttons)
  final Color? borderColor;
  
  /// Border radius
  final double? borderRadius;
  
  /// Callback function when button is pressed
  final VoidCallback? onPressed;

  const AppButton({
    super.key,
    required this.text,
    this.type = AppButtonType.primary,
    this.size = AppButtonSize.medium,
    this.icon,
    this.iconPosition = AppButtonIconPosition.left,
    this.isLoading = false,
    this.isDisabled = false,
    this.width,
    this.height,
    this.backgroundColor,
    this.textColor,
    this.borderColor,
    this.borderRadius,
    this.onPressed,
  });

  @override
  Widget build(BuildContext context) {
    final isEnabled = !isDisabled && !isLoading && onPressed != null;
    
    return SizedBox(
      width: width,
      height: height ?? _getButtonHeight(),
      child: _buildButton(context, isEnabled),
    );
  }

  /// Builds the appropriate button widget based on type
  Widget _buildButton(BuildContext context, bool isEnabled) {
    switch (type) {
      case AppButtonType.primary:
        return ElevatedButton(
          onPressed: isEnabled ? onPressed : null,
          style: _getElevatedButtonStyle(context, isEnabled),
          child: _buildButtonContent(),
        );
      case AppButtonType.secondary:
        return ElevatedButton(
          onPressed: isEnabled ? onPressed : null,
          style: _getSecondaryButtonStyle(context, isEnabled),
          child: _buildButtonContent(),
        );
      case AppButtonType.outline:
        return OutlinedButton(
          onPressed: isEnabled ? onPressed : null,
          style: _getOutlinedButtonStyle(context, isEnabled),
          child: _buildButtonContent(),
        );
      case AppButtonType.text:
        return TextButton(
          onPressed: isEnabled ? onPressed : null,
          style: _getTextButtonStyle(context, isEnabled),
          child: _buildButtonContent(),
        );
    }
  }

  /// Builds button content with icon and text
  Widget _buildButtonContent() {
    if (isLoading) {
      return SizedBox(
        width: _getIconSize(),
        height: _getIconSize(),
        child: const CircularProgressIndicator(
          strokeWidth: 2,
          valueColor: AlwaysStoppedAnimation<Color>(AppColors.white),
        ),
      );
    }

    final textWidget = Text(
      text,
      style: _getTextStyle(),
      textAlign: TextAlign.center,
    );

    if (icon == null) {
      return textWidget;
    }

    final iconWidget = SizedBox(
      width: _getIconSize(),
      height: _getIconSize(),
      child: icon,
    );

    if (iconPosition == AppButtonIconPosition.left) {
      return Row(
        mainAxisSize: MainAxisSize.min,
        mainAxisAlignment: MainAxisAlignment.center,
        children: [iconWidget, SizedBox(width: AppSpacing.sm), textWidget],
      );
    } else {
      return Row(
        mainAxisSize: MainAxisSize.min,
        mainAxisAlignment: MainAxisAlignment.center,
        children: [textWidget, SizedBox(width: AppSpacing.sm), iconWidget],
      );
    }
  }

  /// Gets button height based on size
  double _getButtonHeight() {
    switch (size) {
      case AppButtonSize.small:
        return 32;
      case AppButtonSize.medium:
        return 40;
      case AppButtonSize.large:
        return 48;
    }
  }

  /// Gets icon size based on button size
  double _getIconSize() {
    switch (size) {
      case AppButtonSize.small:
        return 16;
      case AppButtonSize.medium:
        return 20;
      case AppButtonSize.large:
        return 24;
    }
  }

  /// Gets text style based on button size
  TextStyle _getTextStyle() {
    switch (size) {
      case AppButtonSize.small:
        return AppTypography.buttonSmall.copyWith(color: textColor);
      case AppButtonSize.medium:
        return AppTypography.buttonMedium.copyWith(color: textColor);
      case AppButtonSize.large:
        return AppTypography.buttonLarge.copyWith(color: textColor);
    }
  }

  /// Gets elevated button style
  ButtonStyle _getElevatedButtonStyle(BuildContext context, bool isEnabled) {
    return ElevatedButton.styleFrom(
      backgroundColor: backgroundColor ?? (isEnabled ? AppColors.primary : AppColors.lightGray),
      foregroundColor: textColor ?? (isEnabled ? AppColors.white : AppColors.darkGray),
      elevation: isEnabled ? 2 : 0,
      shadowColor: AppColors.primary.withValues(alpha: 0.3),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(borderRadius ?? AppSpacing.radiusMedium),
      ),
      padding: _getButtonPadding(),
    );
  }

  /// Gets secondary button style
  ButtonStyle _getSecondaryButtonStyle(BuildContext context, bool isEnabled) {
    return ElevatedButton.styleFrom(
      backgroundColor: backgroundColor ?? (isEnabled ? AppColors.secondary : AppColors.lightGray),
      foregroundColor: textColor ?? (isEnabled ? AppColors.white : AppColors.darkGray),
      elevation: isEnabled ? 2 : 0,
      shadowColor: AppColors.secondary.withValues(alpha: 0.3),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(borderRadius ?? AppSpacing.radiusMedium),
      ),
      padding: _getButtonPadding(),
    );
  }

  /// Gets outlined button style
  ButtonStyle _getOutlinedButtonStyle(BuildContext context, bool isEnabled) {
    return OutlinedButton.styleFrom(
      foregroundColor: textColor ?? (isEnabled ? AppColors.primary : AppColors.lightGray),
      side: BorderSide(
        color: borderColor ?? (isEnabled ? AppColors.primary : AppColors.lightGray),
        width: 1.5,
      ),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(borderRadius ?? AppSpacing.radiusMedium),
      ),
      padding: _getButtonPadding(),
    );
  }

  /// Gets text button style
  ButtonStyle _getTextButtonStyle(BuildContext context, bool isEnabled) {
    return TextButton.styleFrom(
      foregroundColor: textColor ?? (isEnabled ? AppColors.primary : AppColors.lightGray),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(borderRadius ?? AppSpacing.radiusMedium),
      ),
      padding: _getButtonPadding(),
    );
  }

  /// Gets button padding based on size
  EdgeInsetsGeometry _getButtonPadding() {
    switch (size) {
      case AppButtonSize.small:
        return AppSpacing.all(AppSpacing.sm);
      case AppButtonSize.medium:
        return AppSpacing.buttonPadding;
      case AppButtonSize.large:
        return AppSpacing.all(AppSpacing.xl);
    }
  }
}

/// Button type enumeration
enum AppButtonType {
  /// Primary button - main actions
  primary,
  /// Secondary button - alternative actions
  secondary,
  /// Outline button - less prominent actions
  outline,
  /// Text button - minimal actions
  text,
}

/// Button size enumeration
enum AppButtonSize {
  /// Small button - compact spaces
  small,
  /// Medium button - standard size
  medium,
  /// Large button - prominent actions
  large,
}

/// Button icon position enumeration
enum AppButtonIconPosition {
  /// Icon on the left side of text
  left,
  /// Icon on the right side of text
  right,
}
