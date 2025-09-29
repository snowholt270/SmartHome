import 'package:flutter/material.dart';
import '../core/theme/app_colors.dart';
import '../core/theme/app_spacing.dart';

/// Reusable card widget with consistent styling
/// Provides a flexible container for content with customizable appearance
/// 
/// Features:
/// - Customizable padding and margins
/// - Border radius options
/// - Elevation and shadow control
/// - Background color customization
/// - Border styling
/// - Responsive design
class AppCard extends StatelessWidget {
  /// Child widget to display inside the card
  final Widget child;
  
  /// Card padding - defaults to standard card padding
  final EdgeInsetsGeometry? padding;
  
  /// Card margin - defaults to standard card margin
  final EdgeInsetsGeometry? margin;
  
  /// Background color - defaults to theme card color
  final Color? backgroundColor;
  
  /// Border radius - defaults to medium radius
  final double? borderRadius;
  
  /// Card elevation - defaults to 2
  final double? elevation;
  
  /// Shadow color - defaults to theme shadow color
  final Color? shadowColor;
  
  /// Border color - if provided, adds a border
  final Color? borderColor;
  
  /// Border width - defaults to 1.0 if borderColor is provided
  final double? borderWidth;
  
  /// Card width - null for auto width
  final double? width;
  
  /// Card height - null for auto height
  final double? height;
  
  /// Whether card is clickable - adds hover effects
  final bool isClickable;
  
  /// Callback when card is tapped (only works if isClickable is true)
  final VoidCallback? onTap;
  
  /// Custom decoration - overrides other decoration properties
  final Decoration? decoration;

  const AppCard({
    super.key,
    required this.child,
    this.padding,
    this.margin,
    this.backgroundColor,
    this.borderRadius,
    this.elevation,
    this.shadowColor,
    this.borderColor,
    this.borderWidth,
    this.width,
    this.height,
    this.isClickable = false,
    this.onTap,
    this.decoration,
  });

  @override
  Widget build(BuildContext context) {
    Widget cardChild = Container(
      width: width,
      height: height,
      padding: padding ?? AppSpacing.cardPadding,
      decoration: decoration ?? _buildDecoration(context),
      child: child,
    );

    if (isClickable && onTap != null) {
      cardChild = InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(borderRadius ?? AppSpacing.radiusMedium),
        child: cardChild,
      );
    }

    return Container(
      margin: margin ?? AppSpacing.all(AppSpacing.base),
      child: cardChild,
    );
  }

  /// Builds the card decoration
  Decoration _buildDecoration(BuildContext context) {
    final hasBorder = borderColor != null;
    
    return BoxDecoration(
      color: backgroundColor ?? Theme.of(context).cardColor,
      borderRadius: BorderRadius.circular(borderRadius ?? AppSpacing.radiusMedium),
      boxShadow: elevation != null && elevation! > 0
          ? [
              BoxShadow(
                color: shadowColor ?? AppColors.darkSlate.withValues(alpha: 0.1),
                blurRadius: elevation! * 2,
                offset: Offset(0, elevation!),
              ),
            ]
          : null,
      border: hasBorder
          ? Border.all(
              color: borderColor!,
              width: borderWidth ?? 1.0,
            )
          : null,
    );
  }
}

/// Specialized card for displaying content with header
/// Includes a header section with title and optional actions
class AppCardWithHeader extends StatelessWidget {
  /// Header title text
  final String title;
  
  /// Header subtitle text (optional)
  final String? subtitle;
  
  /// Header actions widget (optional)
  final Widget? headerActions;
  
  /// Main content widget
  final Widget child;
  
  /// Header background color
  final Color? headerBackgroundColor;
  
  /// Header text color
  final Color? headerTextColor;
  
  /// Card padding - defaults to standard card padding
  final EdgeInsetsGeometry? padding;
  
  /// Card margin - defaults to standard card margin
  final EdgeInsetsGeometry? margin;
  
  /// Background color - defaults to theme card color
  final Color? backgroundColor;
  
  /// Border radius - defaults to medium radius
  final double? borderRadius;
  
  /// Card elevation - defaults to 2
  final double? elevation;

  const AppCardWithHeader({
    super.key,
    required this.title,
    required this.child,
    this.subtitle,
    this.headerActions,
    this.headerBackgroundColor,
    this.headerTextColor,
    this.padding,
    this.margin,
    this.backgroundColor,
    this.borderRadius,
    this.elevation,
  });

  @override
  Widget build(BuildContext context) {
    return AppCard(
      padding: EdgeInsets.zero,
      margin: margin,
      backgroundColor: backgroundColor,
      borderRadius: borderRadius,
      elevation: elevation,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header section
          Container(
            width: double.infinity,
            padding: AppSpacing.all(AppSpacing.lg),
            decoration: BoxDecoration(
              color: headerBackgroundColor ?? Theme.of(context).primaryColor.withValues(alpha: 0.1),
              borderRadius: BorderRadius.only(
                topLeft: Radius.circular(borderRadius ?? AppSpacing.radiusMedium),
                topRight: Radius.circular(borderRadius ?? AppSpacing.radiusMedium),
              ),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        title,
                        style: Theme.of(context).textTheme.titleMedium?.copyWith(
                          color: headerTextColor,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      if (subtitle != null) ...[
                        SizedBox(height: AppSpacing.xs),
                        Text(
                          subtitle!,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                            color: headerTextColor?.withValues(alpha: 0.7),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                if (headerActions != null) headerActions!,
              ],
            ),
          ),
          // Content section
          Padding(
            padding: padding ?? AppSpacing.all(AppSpacing.lg),
            child: child,
          ),
        ],
      ),
    );
  }
}

/// Specialized card for displaying statistics or metrics
/// Includes value, label, and optional icon
class AppMetricCard extends StatelessWidget {
  /// Metric value to display
  final String value;
  
  /// Metric label/description
  final String label;
  
  /// Optional icon widget
  final Widget? icon;
  
  /// Value color
  final Color? valueColor;
  
  /// Label color
  final Color? labelColor;
  
  /// Icon color
  final Color? iconColor;
  
  /// Card background color
  final Color? backgroundColor;
  
  /// Whether to show trend indicator
  final bool showTrend;
  
  /// Trend value (positive for up, negative for down)
  final double? trendValue;
  
  /// Callback when card is tapped
  final VoidCallback? onTap;

  const AppMetricCard({
    super.key,
    required this.value,
    required this.label,
    this.icon,
    this.valueColor,
    this.labelColor,
    this.iconColor,
    this.backgroundColor,
    this.showTrend = false,
    this.trendValue,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return AppCard(
      isClickable: onTap != null,
      onTap: onTap,
      backgroundColor: backgroundColor,
      padding: AppSpacing.all(AppSpacing.lg),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              if (icon != null) ...[
                SizedBox(
                  width: 24,
                  height: 24,
                  child: IconTheme(
                    data: IconThemeData(
                      color: iconColor ?? Theme.of(context).primaryColor,
                      size: 24,
                    ),
                    child: icon!,
                  ),
                ),
                SizedBox(width: AppSpacing.md),
              ],
              if (showTrend && trendValue != null) _buildTrendIndicator(context),
            ],
          ),
          SizedBox(height: AppSpacing.md),
          Text(
            value,
            style: Theme.of(context).textTheme.headlineMedium?.copyWith(
              color: valueColor ?? Theme.of(context).textTheme.headlineMedium?.color,
              fontWeight: FontWeight.bold,
            ),
          ),
          SizedBox(height: AppSpacing.xs),
          Text(
            label,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
              color: labelColor ?? Theme.of(context).textTheme.bodyMedium?.color?.withValues(alpha: 0.7),
            ),
          ),
        ],
      ),
    );
  }

  /// Builds trend indicator widget
  Widget _buildTrendIndicator(BuildContext context) {
    final isPositive = trendValue! > 0;
    final trendColor = isPositive ? AppColors.success : AppColors.error;
    final trendIcon = isPositive ? Icons.trending_up : Icons.trending_down;
    
    return Container(
      padding: AppSpacing.all(AppSpacing.xs),
      decoration: BoxDecoration(
  color: trendColor.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(AppSpacing.radiusSmall),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            trendIcon,
            size: 16,
            color: trendColor,
          ),
          SizedBox(width: AppSpacing.xs),
          Text(
            '${trendValue!.abs().toStringAsFixed(1)}%',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: trendColor,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
