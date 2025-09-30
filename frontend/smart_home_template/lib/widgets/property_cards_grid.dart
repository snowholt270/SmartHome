import 'package:flutter/material.dart';
import 'property_card.dart';

/// Grid container for displaying multiple property cards with responsive layout
class PropertyCardsGrid extends StatefulWidget {
  const PropertyCardsGrid({
    super.key,
    required this.properties,
    this.maxInitialItems = 6,
    this.onPropertyTap,
    this.showToggle = true,
  });

  final List<Map<String, dynamic>> properties;
  final int maxInitialItems;
  final Function(Map<String, dynamic>)? onPropertyTap;
  final bool showToggle;

  @override
  State<PropertyCardsGrid> createState() => _PropertyCardsGridState();
}

class _PropertyCardsGridState extends State<PropertyCardsGrid>
    with SingleTickerProviderStateMixin {
  bool _isExpanded = false;
  late AnimationController _animationController;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 300),
      vsync: this,
    );
    _animation = CurvedAnimation(
      parent: _animationController,
      curve: Curves.easeInOut,
    );
  }

  @override
  void dispose() {
    _animationController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (widget.properties.isEmpty) {
      return const SizedBox.shrink();
    }

    final displayProperties = _isExpanded 
        ? widget.properties 
        : widget.properties.take(widget.maxInitialItems).toList();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Properties Header
        if (widget.showToggle) _buildHeader(context),
        
        // Property Grid
        _buildPropertyGrid(context, displayProperties),
        
        // View More/Less Button
        if (widget.properties.length > widget.maxInitialItems && widget.showToggle)
          _buildToggleButton(context),
      ],
    );
  }

  Widget _buildHeader(BuildContext context) {
    final theme = Theme.of(context);
    
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        children: [
          Icon(
            Icons.home_outlined,
            size: 20,
            color: theme.colorScheme.primary,
          ),
          const SizedBox(width: 8),
          Text(
            '${widget.properties.length} Properties Found',
            style: theme.textTheme.titleSmall?.copyWith(
              fontWeight: FontWeight.w600,
              color: theme.colorScheme.primary,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPropertyGrid(BuildContext context, List<Map<String, dynamic>> properties) {
    final screenWidth = MediaQuery.of(context).size.width;
    final crossAxisCount = _getCrossAxisCount(screenWidth);
    
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: crossAxisCount,
        crossAxisSpacing: 12,
        mainAxisSpacing: 12,
        childAspectRatio: _getChildAspectRatio(screenWidth),
      ),
      itemCount: properties.length,
      itemBuilder: (context, index) {
        final property = properties[index];
        return PropertyCard(
          property: property,
          onTap: () => widget.onPropertyTap?.call(property),
        );
      },
    );
  }

  Widget _buildToggleButton(BuildContext context) {
    final theme = Theme.of(context);
    final remainingCount = widget.properties.length - widget.maxInitialItems;
    
    return Padding(
      padding: const EdgeInsets.only(top: 16),
      child: Center(
        child: AnimatedBuilder(
          animation: _animation,
          builder: (context, child) {
            return OutlinedButton.icon(
              onPressed: _toggleExpanded,
              icon: AnimatedRotation(
                turns: _isExpanded ? 0.5 : 0,
                duration: const Duration(milliseconds: 300),
                child: const Icon(Icons.expand_more),
              ),
              label: Text(
                _isExpanded 
                    ? 'Show Less' 
                    : 'View $remainingCount More Properties',
              ),
              style: OutlinedButton.styleFrom(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                side: BorderSide(color: theme.colorScheme.primary),
              ),
            );
          },
        ),
      ),
    );
  }

  void _toggleExpanded() {
    setState(() {
      _isExpanded = !_isExpanded;
    });
    
    if (_isExpanded) {
      _animationController.forward();
    } else {
      _animationController.reverse();
    }
  }

  int _getCrossAxisCount(double screenWidth) {
    // Responsive: 3 desktop, 2 tablet, 1 mobile
    if (screenWidth > 1200) return 3;
    if (screenWidth > 600) return 2;
    return 1;
  }

  double _getChildAspectRatio(double screenWidth) {
    // Adjust aspect ratio based on screen size for better proportions
    if (screenWidth > 1200) return 0.85; // Desktop
    if (screenWidth > 600) return 0.9;   // Tablet
    return 1.1;                          // Mobile
  }
}