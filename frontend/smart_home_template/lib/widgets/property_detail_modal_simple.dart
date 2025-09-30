import 'package:flutter/material.dart';

/// Simplified Property Detail Modal for displaying property information
class PropertyDetailModal extends StatelessWidget {
  const PropertyDetailModal({
    super.key,
    required this.property,
  });

  final Map<String, dynamic> property;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Container(
      height: MediaQuery.of(context).size.height * 0.8,
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),
      ),
      child: Column(
        children: [
          // Handle
          Container(
            width: 40,
            height: 4,
            margin: const EdgeInsets.symmetric(vertical: 12),
            decoration: BoxDecoration(
              color: theme.colorScheme.outline.withOpacity(0.3),
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          
          // Content
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Title
                  Text(
                    'Property Details',
                    style: theme.textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 16),
                  
                  // Price
                  _buildPrice(theme),
                  const SizedBox(height: 16),
                  
                  // Property Type
                  _buildPropertyType(theme),
                  const SizedBox(height: 16),
                  
                  // Location
                  _buildLocation(theme),
                  const SizedBox(height: 16),
                  
                  // Specifications
                  _buildSpecs(theme),
                  const SizedBox(height: 16),
                  
                  // MLS Number
                  _buildMLSNumber(theme),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPrice(ThemeData theme) {
    final price = property['list_price'] ?? 0;
    final formattedPrice = _formatPrice(price);
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Price',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          formattedPrice,
          style: theme.textTheme.headlineSmall?.copyWith(
            color: theme.colorScheme.primary,
            fontWeight: FontWeight.bold,
          ),
        ),
      ],
    );
  }

  Widget _buildPropertyType(ThemeData theme) {
    final propertyType = (property['property_type'] as String?) ?? 'Property';
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Property Type',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 4),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
          decoration: BoxDecoration(
            color: theme.colorScheme.secondaryContainer,
            borderRadius: BorderRadius.circular(8),
          ),
          child: Text(
            propertyType,
            style: theme.textTheme.bodyMedium?.copyWith(
              color: theme.colorScheme.onSecondaryContainer,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildLocation(ThemeData theme) {
    final address = property['address'] as Map<String, dynamic>? ?? {};
    final fullAddress = (address['full_address'] as String?) ?? 'Location not available';
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Location',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 4),
        Row(
          children: [
            Icon(Icons.location_on_outlined, size: 16, color: theme.colorScheme.primary),
            const SizedBox(width: 4),
            Expanded(
              child: Text(
                fullAddress,
                style: theme.textTheme.bodyMedium,
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildSpecs(ThemeData theme) {
    final details = property['details'] as Map<String, dynamic>? ?? {};
    final bedrooms = details['num_bedrooms'] ?? 0;
    final bathrooms = details['num_bathrooms'] ?? 0;
    final sqft = details['sqft'] ?? 0;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Specifications',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 8),
        Row(
          children: [
            _buildSpecItem(Icons.bed_outlined, '$bedrooms', 'Bedrooms', theme),
            const SizedBox(width: 16),
            _buildSpecItem(Icons.bathtub_outlined, '$bathrooms', 'Bathrooms', theme),
            const SizedBox(width: 16),
            _buildSpecItem(Icons.square_foot_outlined, _formatSqft(sqft), 'Sq Ft', theme),
          ],
        ),
      ],
    );
  }

  Widget _buildSpecItem(IconData icon, String value, String label, ThemeData theme) {
    return Column(
      children: [
        Icon(icon, size: 24, color: theme.colorScheme.primary),
        const SizedBox(height: 4),
        Text(
          value,
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        Text(
          label,
          style: theme.textTheme.bodySmall?.copyWith(
            color: theme.colorScheme.onSurface.withOpacity(0.7),
          ),
        ),
      ],
    );
  }

  Widget _buildMLSNumber(ThemeData theme) {
    final mlsNumber = (property['mls_number'] as String?) ?? 'Not available';
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'MLS Number',
          style: theme.textTheme.titleMedium?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          mlsNumber,
          style: theme.textTheme.bodyMedium?.copyWith(
            fontFamily: 'monospace',
          ),
        ),
      ],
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
    return numSqft.toStringAsFixed(0);
  }

  static void show(BuildContext context, Map<String, dynamic> property) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (context) => PropertyDetailModal(property: property),
    );
  }
}