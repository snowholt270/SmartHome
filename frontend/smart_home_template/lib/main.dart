import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'core/theme/app_theme.dart';
import 'core/page_template.dart';
import 'widgets/app_button.dart';
import 'widgets/app_card.dart';
import 'pages/mobile_test_page.dart';
import 'pages/login_page.dart';
import 'pages/profile_page.dart';
import 'providers/app_providers.dart';
import 'services/auth_service.dart';
import 'services/theme_service.dart';

/// Main entry point for the Smart Home Template application
/// 
/// Features:
/// - Custom theme configuration
/// - Template-based page structure
/// - Reusable components
/// - Multi-platform support (Android, iOS, Web)
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize services
  await AuthService.instance.initialize();
  await ThemeService.instance.initialize();
  
  runApp(const ProviderScope(child: SmartHomeTemplateApp()));
}

/// Root application widget
/// Configures the overall app theme and routing
class SmartHomeTemplateApp extends ConsumerWidget {
  const SmartHomeTemplateApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeService = ref.watch(themeServiceProvider);

    return MaterialApp(
      title: 'Smart Home Template',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: themeService.themeMode,
      home: const MobileTestPage(),
    );
  }
}

/// Demo page showcasing the template structure and components
/// This page demonstrates the three-section layout:
/// 1. Header (1/5 of screen width)
/// 2. Main content area
/// 3. Footer (reserved for future use)
class TemplateDemoPage extends StatelessWidget {
  const TemplateDemoPage({super.key});

  @override
  Widget build(BuildContext context) {
    return PageTemplate(
      content: _buildMainContent(context),
      sidebar: const AppSidebar(),
      footer: const AppFooter(),
    );
  }

  /// Builds the main content area with demo components
  Widget _buildMainContent(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Welcome Section
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Welcome to Smart Home Template',
                  style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'This template provides a ChatGPT-style layout with sidebar navigation, clean header, and footer. Perfect for modern web applications.',
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
              ],
            ),
          ),

          // Button Examples Section
          AppCardWithHeader(
            title: 'Button Examples',
            subtitle: 'Different button types and sizes',
            child: Column(
              children: [
                // Button Types
                Wrap(
                  spacing: 16,
                  runSpacing: 16,
                  children: [
                    AppButton(
                      text: 'Primary',
                      type: AppButtonType.primary,
                      onPressed: () => _showSnackBar(context, 'Primary button pressed'),
                    ),
                    AppButton(
                      text: 'Secondary',
                      type: AppButtonType.secondary,
                      onPressed: () => _showSnackBar(context, 'Secondary button pressed'),
                    ),
                    AppButton(
                      text: 'Outline',
                      type: AppButtonType.outline,
                      onPressed: () => _showSnackBar(context, 'Outline button pressed'),
                    ),
                    AppButton(
                      text: 'Text',
                      type: AppButtonType.text,
                      onPressed: () => _showSnackBar(context, 'Text button pressed'),
                    ),
                  ],
                ),
                const SizedBox(height: 24),
                
                // Button Sizes
                Wrap(
                  spacing: 16,
                  runSpacing: 16,
                  children: [
                    AppButton(
                      text: 'Small',
                      size: AppButtonSize.small,
                      onPressed: () => _showSnackBar(context, 'Small button pressed'),
                    ),
                    AppButton(
                      text: 'Medium',
                      size: AppButtonSize.medium,
                      onPressed: () => _showSnackBar(context, 'Medium button pressed'),
                    ),
                    AppButton(
                      text: 'Large',
                      size: AppButtonSize.large,
                      onPressed: () => _showSnackBar(context, 'Large button pressed'),
                    ),
                  ],
                ),
                const SizedBox(height: 24),
                
                // Button with Icon
                AppButton(
                  text: 'Button with Icon',
                  icon: const Icon(Icons.star, size: 20),
                  iconPosition: AppButtonIconPosition.left,
                  onPressed: () => _showSnackBar(context, 'Button with icon pressed'),
                ),
              ],
            ),
          ),

          // Metric Cards Section
          AppCardWithHeader(
            title: 'Metric Cards',
            subtitle: 'Display statistics and data',
            child: GridView.count(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisCount: MediaQuery.of(context).size.width > 768 ? 3 : 1,
              crossAxisSpacing: 16,
              mainAxisSpacing: 16,
              children: [
                AppMetricCard(
                  value: '1,234',
                  label: 'Total Users',
                  icon: const Icon(Icons.people),
                  trendValue: 12.5,
                  showTrend: true,
                  onTap: () => _showSnackBar(context, 'Users metric tapped'),
                ),
                AppMetricCard(
                  value: '567',
                  label: 'Active Sessions',
                  icon: const Icon(Icons.smartphone),
                  trendValue: -3.2,
                  showTrend: true,
                  onTap: () => _showSnackBar(context, 'Sessions metric tapped'),
                ),
                AppMetricCard(
                  value: '89%',
                  label: 'Success Rate',
                  icon: const Icon(Icons.check_circle),
                  onTap: () => _showSnackBar(context, 'Success rate metric tapped'),
                ),
              ],
            ),
          ),

          // Layout Information Section
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'ChatGPT-Style Layout',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  'This template follows a modern ChatGPT-style layout structure:',
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: 16),
                _buildLayoutInfo(context, 'Top Header', 'Narrow bar - Navigation and branding'),
                _buildLayoutInfo(context, 'Left Sidebar', '1/5 screen width - Hidden on mobile, visible on web'),
                _buildLayoutInfo(context, 'Main Content', 'Flexible area - Your page content'),
                _buildLayoutInfo(context, 'Bottom Footer', 'Links and information - About Us, Contact, Website'),
              ],
            ),
          ),
        ],
      ),
    );
  }

  /// Builds layout information item
  Widget _buildLayoutInfo(BuildContext context, String title, String description) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 8,
            height: 8,
            margin: const EdgeInsets.only(top: 6, right: 12),
            decoration: BoxDecoration(
              color: Theme.of(context).primaryColor,
              shape: BoxShape.circle,
            ),
          ),
          Expanded(
        child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w600,
                  ),
                ),
            Text(
                  description,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).textTheme.bodyMedium?.color?.withOpacity(0.7),
                  ),
                ),
              ],
            ),
            ),
          ],
        ),
    );
  }

  /// Shows a snackbar with the given message
  void _showSnackBar(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        duration: const Duration(seconds: 2),
      ),
    );
  }
}