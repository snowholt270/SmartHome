import 'package:flutter/material.dart';
import 'property_detail_modal.dart';
import '../services/property_comparison_service.dart';

/// Individual property card widget for displaying property information
/// Used within PropertyCardsGrid for responsive property display
class PropertyCard extends StatelessWidget {
  const PropertyCard({
    super.key,
    required this.property,
    this.onTap,
  });

  final Map<String, dynamic> property;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Card(
      elevation: 2,
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: InkWell(
        onTap: onTap ?? () {
          showModalBottomSheet(
            context: context,
            isScrollControlled: true,
            backgroundColor: Colors.transparent,
            builder: (context) => PropertyDetailModal(property: property),
          );
        },
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Property Image
            _buildPropertyImage(context),
            
            // Property Information
            Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Price
                  _buildPrice(theme),
                  const SizedBox(height: 8),
                  
                  // Specifications (Bed/Bath/Sqft)
                  _buildSpecs(theme),
                  const SizedBox(height: 8),
                  
                  // Location
                  _buildLocation(theme),
                  const SizedBox(height: 8),
                  
                  // Property Type Badge
                  _buildPropertyTypeBadge(theme),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPropertyImage(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final imageHeight = 140.0;
    
    return SizedBox(
      height: imageHeight,
      width: double.infinity,
      child: Container(
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.surfaceVariant,
        ),
        child: Stack(
          children: [
            // Placeholder for now - will be enhanced with actual images
            Container(
              width: double.infinity,
              height: imageHeight,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [
                    Theme.of(context).colorScheme.primary.withOpacity(0.1),
                    Theme.of(context).colorScheme.secondary.withOpacity(0.1),
                  ],
                ),
              ),
              child: Icon(
                Icons.home_outlined,
                size: 48,
                color: Theme.of(context).colorScheme.primary.withOpacity(0.3),
              ),
            ),
            
            // Property Status Badge (if available)
            if (property['status'] != null)
              Positioned(
                top: 8,
                right: 8,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: _getStatusColor(property['status']?.toString() ?? 'unknown'),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    (property['status']?.toString() ?? 'unknown').toUpperCase(),
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 10,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ),
            
            // Comparison button
            Positioned(
              top: 8,
              left: 8,
              child: ListenableBuilder(
                listenable: PropertyComparisonService.instance,
                builder: (context, child) {
                  final comparisonService = PropertyComparisonService.instance;
                  final isInComparison = comparisonService.isInComparison(property);
                  final canAdd = comparisonService.count < PropertyComparisonService.maxComparisonItems;
                  
                  return GestureDetector(
                    onTap: () {
                      final success = comparisonService.toggleComparison(property);
                      if (!success && !isInComparison) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text('Maximum ${PropertyComparisonService.maxComparisonItems} properties can be compared'),
                          ),
                        );
                      } else if (success) {
                        final message = isInComparison 
                            ? 'Removed from comparison'
                            : 'Added to comparison';
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text(message),
                            action: SnackBarAction(
                              label: 'View',
                              onPressed: () {
                                Navigator.of(context).push(
                                  MaterialPageRoute(
                                    builder: (context) => const PropertyComparisonPage(),
                                  ),
                                );
                              },
                            ),
                          ),
                        );
                      }
                    },
                    child: Container(
                      padding: const EdgeInsets.all(6),
                      decoration: BoxDecoration(
                        color: isInComparison 
                            ? Theme.of(context).colorScheme.primary
                            : Theme.of(context).colorScheme.surface.withOpacity(0.9),
                        borderRadius: BorderRadius.circular(8),
                        border: Border.all(
                          color: Theme.of(context).colorScheme.outline.withOpacity(0.2),
                          width: 1,
                        ),
                      ),
                      child: Icon(
                        isInComparison ? Icons.compare_arrows : Icons.add_circle_outline,
                        size: 20,
                        color: isInComparison 
                            ? Theme.of(context).colorScheme.onPrimary
                            : (canAdd || isInComparison) 
                                ? Theme.of(context).colorScheme.primary
                                : Theme.of(context).colorScheme.onSurfaceVariant,
                      ),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPrice(ThemeData theme) {
    final price = property['list_price'] ?? 0;
    final formattedPrice = _formatPrice(price);
    
    return Text(
      formattedPrice,
      style: theme.textTheme.titleMedium?.copyWith(
        fontWeight: FontWeight.w700,
        color: theme.colorScheme.primary,
      ),
    );
  }

  Widget _buildSpecs(ThemeData theme) {
    final details = property['details'] as Map<String, dynamic>? ?? {};
    final bedrooms = details['num_bedrooms'] ?? 0;
    final bathrooms = details['num_bathrooms'] ?? 0;
    final sqft = details['sqft'] ?? 0;

    return Row(
      children: [
        _buildSpecItem(Icons.bed_outlined, '$bedrooms', 'Bed'),
        const SizedBox(width: 12),
        _buildSpecItem(Icons.bathtub_outlined, '$bathrooms', 'Bath'),
        const SizedBox(width: 12),
        _buildSpecItem(Icons.square_foot_outlined, _formatSqft(sqft), 'Sqft'),
      ],
    );
  }

  Widget _buildSpecItem(IconData icon, String value, String label) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 16, color: Colors.grey[600]),
        const SizedBox(width: 4),
        Text(
          '$value $label',
          style: TextStyle(
            fontSize: 12,
            color: Colors.grey[600],
            fontWeight: FontWeight.w500,
          ),
        ),
      ],
    );
  }

  Widget _buildLocation(ThemeData theme) {
    final address = property['address'] as Map<String, dynamic>? ?? {};
    final fullAddress = (address['full_address'] ?? 'Location not available').toString();
    
    return Row(
      children: [
        Icon(Icons.location_on_outlined, size: 14, color: Colors.grey[600]),
        const SizedBox(width: 4),
        Expanded(
          child: Text(
            fullAddress,
            style: theme.textTheme.bodySmall?.copyWith(
              color: Colors.grey[600],
            ),
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
          ),
        ),
      ],
    );
  }

  Widget _buildPropertyTypeBadge(ThemeData theme) {
    final propertyType = (property['property_type'] ?? 'Property').toString();
    
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: theme.colorScheme.secondaryContainer,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Text(
        propertyType,
        style: theme.textTheme.labelSmall?.copyWith(
          color: theme.colorScheme.onSecondaryContainer,
          fontWeight: FontWeight.w600,
        ),
      ),
    );
  }

  String _formatPrice(dynamic price) {
    if (price == null || price == 0) return 'Price on request';
    
    final numPrice = double.tryParse(price.toString()) ?? 0;
    
    if (numPrice >= 1000000) {
      return '\$${(numPrice / 1000000).toStringAsFixed(1)}M';
    } else if (numPrice >= 1000) {
      return '\$${(numPrice / 1000).toStringAsFixed(0)}K';
    } else {
      return '\$${numPrice.toStringAsFixed(0)}';
    }
  }

  String _formatSqft(dynamic sqft) {
    if (sqft == null || sqft == 0) return '0';
    
    final numSqft = double.tryParse(sqft.toString()) ?? 0;
    if (numSqft >= 1000) {
      return '${(numSqft / 1000).toStringAsFixed(1)}K';
    }
    return numSqft.toStringAsFixed(0);
  }

  Color _getStatusColor(String status) {
    switch (status.toLowerCase()) {
      case 'active':
      case 'available':
        return Colors.green;
      case 'pending':
        return Colors.orange;
      case 'sold':
      case 'rented':
        return Colors.red;
      default:
        return Colors.blue;
    }
  }
}