import 'package:flutter/material.dart';
import '../core/page_template.dart';
import '../widgets/app_button.dart';
import '../widgets/app_card.dart';

/// Example page demonstrating how to use the PageTemplate
/// This shows the proper structure for creating new pages
///
/// Features:
/// - Uses PageTemplate for consistent layout
/// - Custom header with title and actions
/// - Main content area with cards and buttons
/// - Footer reserved for future use
class ExamplePage extends StatelessWidget {
  const ExamplePage({super.key});

  @override
  Widget build(BuildContext context) {
    return PageTemplate(
      header: const AppHeader(
        title: 'Example Page',
        leading: Icon(Icons.arrow_back, color: Colors.white),
        actions: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.search, color: Colors.white),
            SizedBox(width: 16),
            Icon(Icons.more_vert, color: Colors.white),
          ],
        ),
      ),
      content: _buildMainContent(context),
      footer: const AppFooter(child: Text('Footer - Reserved for future use')),
    );
  }

  /// Builds the main content area
  Widget _buildMainContent(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Welcome Card
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Welcome to Example Page',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'This page demonstrates how to use the PageTemplate class to create consistent layouts across your application.',
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
              ],
            ),
          ),

          // Button Examples Card
          AppCardWithHeader(
            title: 'Button Examples',
            subtitle: 'Different types and sizes',
            child: Wrap(
              spacing: 16,
              runSpacing: 16,
              children: [
                AppButton(
                  text: 'Primary',
                  type: AppButtonType.primary,
                  onPressed: () =>
                      _showSnackBar(context, 'Primary button pressed!'),
                ),
                AppButton(
                  text: 'Secondary',
                  type: AppButtonType.secondary,
                  onPressed: () =>
                      _showSnackBar(context, 'Secondary button pressed!'),
                ),
                AppButton(
                  text: 'Outline',
                  type: AppButtonType.outline,
                  onPressed: () =>
                      _showSnackBar(context, 'Outline button pressed!'),
                ),
                AppButton(
                  text: 'Text',
                  type: AppButtonType.text,
                  onPressed: () =>
                      _showSnackBar(context, 'Text button pressed!'),
                ),
                AppButton(
                  text: 'With Icon',
                  icon: const Icon(Icons.star, size: 20),
                  iconPosition: AppButtonIconPosition.left,
                  onPressed: () =>
                      _showSnackBar(context, 'Button with icon pressed!'),
                ),
              ],
            ),
          ),

          // Metric Cards
          AppCardWithHeader(
            title: 'Metrics Dashboard',
            subtitle: 'Key performance indicators',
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
                  onTap: () =>
                      _showSnackBar(context, 'Success rate metric tapped'),
                ),
              ],
            ),
          ),

          // Instructions Card
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'How to Use This Template',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                _buildInstructionItem(
                  context,
                  '1',
                  'Import the PageTemplate',
                  'import \'../core/page_template.dart\';',
                ),
                _buildInstructionItem(
                  context,
                  '2',
                  'Use PageTemplate in your build method',
                  'return PageTemplate(header: AppHeader(...), content: MyContent(), footer: AppFooter());',
                ),
                _buildInstructionItem(
                  context,
                  '3',
                  'Add your content to the content parameter',
                  'Create your widgets and add them to the content area',
                ),
                _buildInstructionItem(
                  context,
                  '4',
                  'Customize header and footer as needed',
                  'Use AppHeader and AppFooter or create custom widgets',
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  /// Builds an instruction item
  Widget _buildInstructionItem(
    BuildContext context,
    String stepNumber,
    String title,
    String description,
  ) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 24,
            height: 24,
            decoration: BoxDecoration(
              color: Theme.of(context).primaryColor,
              shape: BoxShape.circle,
            ),
            child: Center(
              child: Text(
                stepNumber,
                style: const TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.bold,
                  fontSize: 12,
                ),
              ),
            ),
          ),
          const SizedBox(width: 12),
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
                const SizedBox(height: 4),
                Text(
                  description,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(
                      context,
                    ).textTheme.bodyMedium?.color?.withValues(alpha: 0.7),
                    fontFamily: 'monospace',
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
      SnackBar(content: Text(message), duration: const Duration(seconds: 2)),
    );
  }
}
