import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../providers/app_providers.dart';
import '../state/auth_controller.dart';
import '../pages/login_page.dart';
import '../pages/profile_page.dart';
import 'responsive/page_layout_metrics.dart';

/// ChatGPT-style layout template for all pages in the application
/// This class provides a consistent three-section layout structure
///
/// Features:
/// - Top header bar (narrow)
/// - Left sidebar (1/5 screen width - hidden on mobile, visible on web)
/// - Main content area
/// - Bottom footer bar with links and information
/// - Responsive design for all platforms
class PageTemplate extends StatefulWidget {
  /// The main content widget to display in the center area
  final Widget content;

  /// Optional header widget (defaults to AppHeader)
  final Widget? header;

  /// Optional footer widget (defaults to AppFooter)
  final Widget? footer;

  /// Optional sidebar widget (defaults to AppSidebar)
  final Widget? sidebar;

  /// Background color for the page
  final Color? backgroundColor;

  /// Padding around the content
  final EdgeInsetsGeometry? padding;

  const PageTemplate({
    super.key,
    required this.content,
    this.header,
    this.footer,
    this.sidebar,
    this.backgroundColor,
    this.padding,
  });

  @override
  State<PageTemplate> createState() => _PageTemplateState();
}

class _PageTemplateState extends State<PageTemplate> {
  bool _isSidebarOpen = false;

  @override
  Widget build(BuildContext context) {
    final layout = context.pageLayoutMetrics;
    final showOverlaySidebar = layout.hasOverlaySidebar;

    if (!showOverlaySidebar && _isSidebarOpen) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) {
          setState(() => _isSidebarOpen = false);
        }
      });
    }

    return Scaffold(
      backgroundColor:
          widget.backgroundColor ?? Theme.of(context).scaffoldBackgroundColor,
      body: Column(
        children: [
          // Top Header Bar (narrow)
          SizedBox(
            width: double.infinity,
            height: layout.headerHeight,
            child:
                widget.header ??
                AppHeader(
                  title: 'Smart Home Template',
                  onMenuPressed: showOverlaySidebar
                      ? () => setState(() => _isSidebarOpen = !_isSidebarOpen)
                      : null,
                ),
          ),

          // Main Content Area with Sidebar
          Expanded(
            child: Stack(
              children: [
                // Main Content Area
                Row(
                  children: [
                    // Left Sidebar (Web only)
                    if (layout.hasPersistentSidebar)
                      SizedBox(
                        width: layout.persistentSidebarWidth,
                        child: widget.sidebar ?? const AppSidebar(),
                      ),

                    // Main Content Area
                    Expanded(
                      child: Container(
                        padding: widget.padding ?? layout.contentPadding,
                        alignment: Alignment.topCenter,
                        child: ConstrainedBox(
                          constraints: BoxConstraints(
                            maxWidth: layout.contentMaxWidth,
                          ),
                          child: widget.content,
                        ),
                      ),
                    ),
                  ],
                ),

                // Mobile Sidebar Overlay
                if (showOverlaySidebar && _isSidebarOpen)
                  Positioned(
                    left: 0,
                    top: 0,
                    bottom: 0,
                    width: layout.overlaySidebarWidth,
                    child: Container(
                      color: Theme.of(context).colorScheme.surface,
                      child: widget.sidebar ?? const AppSidebar(),
                    ),
                  ),

                // Mobile Overlay Background
                if (showOverlaySidebar && _isSidebarOpen)
                  Positioned.fill(
                    child: GestureDetector(
                      key: const ValueKey('sidebar-overlay-dismiss'),
                      onTap: () => setState(() => _isSidebarOpen = false),
                      child: Container(
                        color: Colors.black.withValues(alpha: 0.45),
                      ),
                    ),
                  ),
              ],
            ),
          ),

          // Bottom Footer Bar
          SizedBox(
            width: double.infinity,
            height: layout.isMobile ? null : layout.footerHeight,
            child: widget.footer ?? const AppFooter(),
          ),
        ],
      ),
    );
  }
}

/// Default header widget for pages
/// Contains navigation and branding elements
class AppHeader extends ConsumerWidget {
  /// Title text for the header
  final String? title;

  /// Optional leading widget (back button, menu, etc.)
  final Widget? leading;

  /// Optional actions widget (search, settings, etc.)
  final Widget? actions;

  /// Callback for menu button press (for mobile)
  final VoidCallback? onMenuPressed;

  const AppHeader({
    super.key,
    this.title,
    this.leading,
    this.actions,
    this.onMenuPressed,
  });

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final metrics = context.pageLayoutMetrics;
    final themeState = ref.watch(themeControllerProvider);
    final themeController = ref.read(themeControllerProvider.notifier);
    final authState = ref.watch(authControllerProvider);

    return Container(
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        border: Border(
          bottom: BorderSide(color: Theme.of(context).dividerColor, width: 1),
        ),
        boxShadow: [
          BoxShadow(
            color: Theme.of(context).shadowColor.withValues(alpha: 0.05),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: SafeArea(
        child: Padding(
          padding: metrics.headerPadding,
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              // Leading widget or menu button
              if (leading != null)
                leading!
              else if (onMenuPressed != null)
                IconButton(
                  onPressed: onMenuPressed,
                  icon: Icon(
                    Icons.menu,
                    color: Theme.of(context).iconTheme.color,
                  ),
                )
              else
                const SizedBox(width: 48),

              // Title
              if (title != null)
                Expanded(
                  child: Center(
                    child: Text(
                      title!,
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: Theme.of(context).colorScheme.onSurface,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ),

              // Actions
              if (actions != null)
                actions!
              else
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    // Theme Toggle Button
                    IconButton(
                      onPressed: () => themeController.toggleTheme(),
                      icon: Icon(
                        themeState.isDarkMode
                            ? Icons.light_mode_outlined
                            : Icons.dark_mode_outlined,
                        color: Theme.of(context).iconTheme.color,
                      ),
                      tooltip: themeState.isDarkMode
                          ? 'Switch to Light Mode'
                          : 'Switch to Dark Mode',
                    ),
                    IconButton(
                      onPressed: () {},
                      icon: Icon(
                        Icons.notifications_outlined,
                        color: Theme.of(context).iconTheme.color,
                      ),
                    ),
                    IconButton(
                      onPressed: () => _handleAccountButton(context, authState),
                      icon: Icon(
                        Icons.account_circle_outlined,
                        color: Theme.of(context).iconTheme.color,
                      ),
                    ),
                  ],
                ),
            ],
          ),
        ),
      ),
    );
  }

  /// Handle account button press - navigate to login or profile
  void _handleAccountButton(BuildContext context, AuthState authState) {
    if (authState.isLoggedIn) {
      // User is logged in, navigate to profile page
      Navigator.of(
        context,
    ).push(MaterialPageRoute<void>(
      builder: (context) => const ProfilePage()));
    } else {
      // User is not logged in, navigate to login page
      Navigator.of(
        context,
    ).push(MaterialPageRoute<void>(
      builder: (context) => const LoginPage()));
    }
  }
}

/// Default footer widget for pages
/// Contains links and information at the bottom
class AppFooter extends StatelessWidget {
  /// Footer content widget
  final Widget? child;

  /// Footer height
  final double? height;

  const AppFooter({super.key, this.child, this.height});

  @override
  Widget build(BuildContext context) {
    final metrics = context.pageLayoutMetrics;
    final resolvedHeight =
        height ?? (metrics.isMobile ? null : metrics.footerHeight);
    final resolvedChild = child ?? _buildFooterContent(context, metrics);

    return Container(
      height: resolvedHeight,
      width: double.infinity,
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        border: Border(
          top: BorderSide(color: Theme.of(context).dividerColor, width: 1.0),
        ),
      ),
      child: Padding(padding: metrics.footerPadding, child: resolvedChild),
    );
  }

  Widget _buildFooterContent(BuildContext context, PageLayoutMetrics metrics) {
    final linkItems = [
      _buildFooterLink(context, 'About Us', () {}),
      _buildFooterLink(context, 'Contact', () {}),
      _buildFooterLink(context, 'Website', () {}),
    ];

    final links = Wrap(
      spacing: 16,
      runSpacing: 8,
      alignment: metrics.isMobile ? WrapAlignment.start : WrapAlignment.end,
      children: linkItems,
    );

    final copyright = Text(
      '© 2024 Smart Home Template',
      style: Theme.of(context).textTheme.bodySmall?.copyWith(
        color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.6),
      ),
    );

    if (metrics.isMobile) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisAlignment: MainAxisAlignment.center,
        mainAxisSize: MainAxisSize.min,
        children: [copyright, const SizedBox(height: 12), links],
      );
    }

    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [copyright, links],
    );
  }

  Widget _buildFooterLink(
    BuildContext context,
    String text,
    VoidCallback onTap,
  ) {
    return GestureDetector(
      onTap: onTap,
      child: Text(
        text,
        style: Theme.of(context).textTheme.bodySmall?.copyWith(
          color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.6),
          decoration: TextDecoration.underline,
        ),
      ),
    );
  }
}

/// Default sidebar widget for pages
/// Contains navigation menu and options
class AppSidebar extends StatelessWidget {
  /// Sidebar content widget
  final Widget? child;

  /// Background color
  final Color? backgroundColor;

  const AppSidebar({super.key, this.child, this.backgroundColor});

  @override
  Widget build(BuildContext context) {
    final metrics = context.pageLayoutMetrics;
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        color: backgroundColor ?? Theme.of(context).colorScheme.surface,
        border: Border(
          right: BorderSide(color: Theme.of(context).dividerColor, width: 1.0),
        ),
      ),
      child: child ?? _buildDefaultSidebar(context, metrics),
    );
  }

  Widget _buildDefaultSidebar(BuildContext context, PageLayoutMetrics metrics) {
    return Column(
      children: [
        // Fixed header
        Padding(
          padding: metrics.contentPadding,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Logo/Title
              Padding(
                padding: const EdgeInsets.only(bottom: 24.0),
                child: Text(
                  'Smart Home',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: Theme.of(context).primaryColor,
                  ),
                ),
              ),

              // Navigation Items
              _buildSidebarItem(context, Icons.home, 'Home', () {}),
              _buildSidebarItem(context, Icons.dashboard, 'Dashboard', () {}),
              _buildSidebarItem(context, Icons.settings, 'Settings', () {}),
              _buildSidebarItem(context, Icons.help, 'Help', () {}),

              const SizedBox(height: 24),

              // Property Buying Process Section
              Text(
                'Property Buying Process',
                style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w600,
                  color: Theme.of(
                    context,
                  ).colorScheme.onSurface.withValues(alpha: 0.8),
                ),
              ),
              const SizedBox(height: 12),
            ],
          ),
        ),

        // Scrollable content
        Expanded(
          child: SingleChildScrollView(
            padding: EdgeInsets.symmetric(
              horizontal: metrics.contentPadding.horizontal / 2,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // 10 Property Buying Process Steps (Display Only)
                _buildDisabledSidebarItem(
                  context,
                  Icons.account_balance_wallet_outlined,
                  'Set Your Budget & Get Pre-approval',
                  'Step 1',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.checklist_outlined,
                  'Define Your Needs',
                  'Step 2',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.search_outlined,
                  'Search for Properties',
                  'Step 3',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.favorite_outline,
                  'Choose the Right Property',
                  'Step 4',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.calendar_today_outlined,
                  'Schedule Viewings',
                  'Step 5',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.handshake_outlined,
                  'Make an Offer',
                  'Step 6',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.verified_outlined,
                  'Choose the Right',
                  'Step 7',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.home_work_outlined,
                  'Inspection & Appraisal',
                  'Step 8',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.assessment_outlined,
                  'Review Statistical Reports',
                  'Step 9',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.description_outlined,
                  'Finalize the Contract',
                  'Step 10',
                ),
                _buildDisabledSidebarItem(
                  context,
                  Icons.home_outlined,
                  'Closing & Move-in',
                  'Step 11',
                ),

                const SizedBox(height: 24),
              ],
            ),
          ),
        ),

        // Fixed footer
        Padding(
          padding: metrics.contentPadding,
          child: Container(
            padding: const EdgeInsets.all(12.0),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.surfaceContainerHighest,
              borderRadius: BorderRadius.circular(8.0),
            ),
            child: Row(
              children: [
                CircleAvatar(
                  radius: 16,
                  backgroundColor: Theme.of(context).colorScheme.primary,
                  child: Icon(
                    Icons.person,
                    size: 20,
                    color: Theme.of(context).colorScheme.onPrimary,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'User Name',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          fontWeight: FontWeight.w600,
                          color: Theme.of(context).colorScheme.onSurfaceVariant,
                        ),
                      ),
                      Text(
                        'user@example.com',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: Theme.of(
                            context,
                          ).colorScheme.onSurfaceVariant.withValues(alpha: 0.7),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildSidebarItem(
    BuildContext context,
    IconData icon,
    String text,
    VoidCallback onTap,
  ) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8.0),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(8.0),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8.0),
          child: Row(
            children: [
              Icon(
                icon,
                size: 20,
                color: Theme.of(
                  context,
                ).colorScheme.onSurface.withValues(alpha: 0.7),
              ),
              const SizedBox(width: 12),
              Text(
                text,
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  color: Theme.of(context).colorScheme.onSurface,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  /// Build a disabled sidebar item that shows as coming soon
  Widget _buildDisabledSidebarItem(
    BuildContext context,
    IconData icon,
    String text,
    String status,
  ) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8.0),
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(8.0),
          color: Theme.of(
            context,
          ).colorScheme.surfaceContainerHighest.withValues(alpha: 0.2),
          border: Border.all(
            color: Theme.of(context).colorScheme.outline.withValues(alpha: 0.1),
            width: 1.0,
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 10.0),
          child: Row(
            children: [
              // Step number and icon
              Container(
                width: 32,
                height: 32,
                decoration: BoxDecoration(
                  color: Theme.of(
                    context,
                  ).colorScheme.primary.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(16.0),
                  border: Border.all(
                    color: Theme.of(
                      context,
                    ).colorScheme.primary.withValues(alpha: 0.3),
                    width: 1.0,
                  ),
                ),
                child: Center(
                  child: Text(
                    status.split(' ')[1], // Extract step number
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: Theme.of(context).colorScheme.primary,
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 12),
              // Icon
              Container(
                padding: const EdgeInsets.all(6.0),
                decoration: BoxDecoration(
                  color: Theme.of(
                    context,
                  ).colorScheme.onSurface.withValues(alpha: 0.05),
                  borderRadius: BorderRadius.circular(6.0),
                ),
                child: Icon(
                  icon,
                  size: 18,
                  color: Theme.of(
                    context,
                  ).colorScheme.onSurface.withValues(alpha: 0.5),
                ),
              ),
              const SizedBox(width: 12),
              // Text content
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      text,
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: Theme.of(
                          context,
                        ).colorScheme.onSurface.withValues(alpha: 0.8),
                        fontWeight: FontWeight.w500,
                        fontSize: 13,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      status,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: Theme.of(
                          context,
                        ).colorScheme.primary.withValues(alpha: 0.8),
                        fontSize: 11,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
              // Status indicator
              Container(
                width: 8,
                height: 8,
                decoration: BoxDecoration(
                  color: Theme.of(
                    context,
                  ).colorScheme.primary.withValues(alpha: 0.3),
                  borderRadius: BorderRadius.circular(4.0),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
