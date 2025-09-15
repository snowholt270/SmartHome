import 'package:flutter/material.dart';
import '../core/page_template.dart';
import '../widgets/app_button.dart';
import '../widgets/app_card.dart';

/// Mobile test page to demonstrate the sidebar functionality
/// This page shows how the sidebar works on mobile devices
class MobileTestPage extends StatelessWidget {
  const MobileTestPage({super.key});

  @override
  Widget build(BuildContext context) {
    return PageTemplate(
      content: _buildMainContent(context),
      sidebar: const AppSidebar(),
      footer: const AppFooter(),
    );
  }

  Widget _buildMainContent(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Mobile Instructions
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Mobile Sidebar Test',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  'Instructions for testing mobile sidebar:',
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 16),
                _buildInstructionItem(context, '1', 'Look for the menu button (☰) in the top-left corner of the header'),
                _buildInstructionItem(context, '2', 'Tap the menu button to open the sidebar'),
                _buildInstructionItem(context, '3', 'The sidebar will slide in from the left'),
                _buildInstructionItem(context, '4', 'Tap outside the sidebar or the menu button again to close it'),
                _buildInstructionItem(context, '5', 'On desktop/web, the sidebar is always visible'),
              ],
            ),
          ),

          // Test Buttons
          AppCardWithHeader(
            title: 'Test Actions',
            subtitle: 'Try these buttons to test the layout',
            child: Column(
              children: [
                AppButton(
                  text: 'Test Button 1',
                  type: AppButtonType.primary,
                  onPressed: () => _showSnackBar(context, 'Button 1 pressed!'),
                ),
                const SizedBox(height: 16),
                AppButton(
                  text: 'Test Button 2',
                  type: AppButtonType.secondary,
                  onPressed: () => _showSnackBar(context, 'Button 2 pressed!'),
                ),
                const SizedBox(height: 16),
                AppButton(
                  text: 'Test Button 3',
                  type: AppButtonType.outline,
                  onPressed: () => _showSnackBar(context, 'Button 3 pressed!'),
                ),
              ],
            ),
          ),

          // Screen Size Info
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Screen Information',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                _buildInfoRow(context, 'Screen Width', '${MediaQuery.of(context).size.width.toStringAsFixed(0)}px'),
                _buildInfoRow(context, 'Screen Height', '${MediaQuery.of(context).size.height.toStringAsFixed(0)}px'),
                _buildInfoRow(context, 'Device Type', MediaQuery.of(context).size.width < 768 ? 'Mobile' : 'Desktop/Tablet'),
                _buildInfoRow(context, 'Sidebar Width', '${(MediaQuery.of(context).size.width * 0.2).toStringAsFixed(0)}px'),
              ],
            ),
          ),

          // Layout Tips
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Layout Tips',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  '• On mobile devices, the sidebar is hidden by default',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: 8),
                Text(
                  '• Tap the menu button (☰) to show/hide the sidebar',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: 8),
                Text(
                  '• The sidebar overlays the content on mobile',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: 8),
                Text(
                  '• On desktop, the sidebar is always visible',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
                const SizedBox(height: 8),
                Text(
                  '• The layout automatically adapts to screen size',
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInstructionItem(BuildContext context, String number, String instruction) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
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
                number,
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
            child: Text(
              instruction,
              style: Theme.of(context).textTheme.bodyMedium,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInfoRow(BuildContext context, String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            label,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
              fontWeight: FontWeight.w500,
            ),
          ),
          Text(
            value,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
              color: Theme.of(context).primaryColor,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }

  void _showSnackBar(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        duration: const Duration(seconds: 2),
      ),
    );
  }
}
