import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

/// Service for sharing property information across different platforms
/// Provides sharing via clipboard, social media, and direct links
class PropertySharingService {
  static PropertySharingService? _instance;
  
  /// Singleton pattern for global access
  static PropertySharingService get instance {
    _instance ??= PropertySharingService._();
    return _instance!;
  }

  PropertySharingService._();

  /// Share property via system share dialog
  Future<bool> shareProperty(
    BuildContext context, 
    Map<String, dynamic> property, {
    String? customMessage,
  }) async {
    try {
      final shareText = _generateShareText(property, customMessage);
      
      // Copy to clipboard as fallback
      await Clipboard.setData(ClipboardData(text: shareText));
      
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text('Property details copied to clipboard'),
            action: SnackBarAction(
              label: 'Share More',
              onPressed: () => _showSharingOptions(context, property),
            ),
          ),
        );
      }
      
      return true;
    } catch (e) {
      debugPrint('Error sharing property: $e');
      return false;
    }
  }

  /// Copy property link to clipboard
  Future<bool> copyPropertyLink(
    BuildContext context, 
    Map<String, dynamic> property
  ) async {
    try {
      final propertyUrl = _generatePropertyUrl(property);
      await Clipboard.setData(ClipboardData(text: propertyUrl));
      
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Property link copied to clipboard'),
            backgroundColor: Colors.green,
          ),
        );
      }
      
      return true;
    } catch (e) {
      debugPrint('Error copying property link: $e');
      return false;
    }
  }

  /// Share property details as formatted text
  Future<bool> shareAsText(
    BuildContext context, 
    Map<String, dynamic> property
  ) async {
    try {
      final formattedText = _generateDetailedShareText(property);
      await Clipboard.setData(ClipboardData(text: formattedText));
      
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Detailed property info copied to clipboard'),
          ),
        );
      }
      
      return true;
    } catch (e) {
      debugPrint('Error sharing as text: $e');
      return false;
    }
  }

  /// Generate property comparison link for multiple properties
  Future<bool> sharePropertyComparison(
    BuildContext context,
    List<Map<String, dynamic>> properties
  ) async {
    try {
      final comparisonText = _generateComparisonText(properties);
      await Clipboard.setData(ClipboardData(text: comparisonText));
      
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Property comparison for ${properties.length} properties copied'),
          ),
        );
      }
      
      return true;
    } catch (e) {
      debugPrint('Error sharing comparison: $e');
      return false;
    }
  }

  /// Show sharing options modal
  void _showSharingOptions(BuildContext context, Map<String, dynamic> property) {
    showModalBottomSheet(
      context: context,
      builder: (context) => PropertySharingModal(property: property),
    );
  }

  /// Generate basic share text
  String _generateShareText(Map<String, dynamic> property, String? customMessage) {
    final address = property['address'] as Map<String, dynamic>? ?? {};
    final fullAddress = address['full_address'] ?? 'Address not available';
    final price = _formatPrice(property['list_price']);
    final propertyType = property['property_type'] ?? 'Property';
    
    final baseText = customMessage ?? 'Check out this property I found!';
    
    return '''$baseText

🏠 $propertyType - $price
📍 $fullAddress

${_generatePropertyUrl(property)}

#RealEstate #PropertySearch #SmartHome''';
  }

  /// Generate detailed share text with specifications
  String _generateDetailedShareText(Map<String, dynamic> property) {
    final address = property['address'] as Map<String, dynamic>? ?? {};
    final details = property['details'] as Map<String, dynamic>? ?? {};
    final fullAddress = address['full_address'] ?? 'Address not available';
    final price = _formatPrice(property['list_price']);
    final propertyType = property['property_type'] ?? 'Property';
    
    final bedrooms = details['num_bedrooms'] ?? 'N/A';
    final bathrooms = details['num_bathrooms'] ?? 'N/A';
    final sqft = details['sqft'] ?? 'N/A';
    final yearBuilt = details['year_built'] ?? 'N/A';
    
    return '''🏠 PROPERTY DETAILS

📋 Basic Information:
• Type: $propertyType
• Price: $price
• Status: ${property['status'] ?? 'Available'}

📐 Specifications:
• Bedrooms: $bedrooms
• Bathrooms: $bathrooms
• Square Feet: $sqft
• Year Built: $yearBuilt

📍 Location:
$fullAddress

🔗 Property Link:
${_generatePropertyUrl(property)}

Generated by SmartHome App''';
  }

  /// Generate comparison text for multiple properties
  String _generateComparisonText(List<Map<String, dynamic>> properties) {
    final buffer = StringBuffer();
    buffer.writeln('🏠 PROPERTY COMPARISON (${properties.length} Properties)');
    buffer.writeln('');
    
    for (int i = 0; i < properties.length; i++) {
      final property = properties[i];
      final address = property['address'] as Map<String, dynamic>? ?? {};
      final details = property['details'] as Map<String, dynamic>? ?? {};
      
      buffer.writeln('${i + 1}. ${property['property_type'] ?? 'Property'}');
      buffer.writeln('   💰 ${_formatPrice(property['list_price'])}');
      buffer.writeln('   📍 ${address['full_address'] ?? 'Address N/A'}');
      buffer.writeln('   🛏️ ${details['num_bedrooms'] ?? 'N/A'} bed | 🛁 ${details['num_bathrooms'] ?? 'N/A'} bath | 📐 ${details['sqft'] ?? 'N/A'} sqft');
      buffer.writeln('   🔗 ${_generatePropertyUrl(property)}');
      buffer.writeln('');
    }
    
    buffer.writeln('Generated by SmartHome App');
    return buffer.toString();
  }

  /// Generate property URL (placeholder for actual implementation)
  String _generatePropertyUrl(Map<String, dynamic> property) {
    final propertyId = property['id'] ?? 'unknown';
    // TODO: Replace with actual app deep link or web URL
    return 'https://smarthome.app/property/$propertyId';
  }

  /// Format price for display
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

  /// Generate shareable property data for deep linking
  Map<String, dynamic> generateShareableData(Map<String, dynamic> property) {
    return {
      'id': property['id'],
      'type': 'property_share',
      'property_type': property['property_type'],
      'price': property['list_price'],
      'address': property['address'],
      'basic_details': {
        'bedrooms': property['details']?['num_bedrooms'],
        'bathrooms': property['details']?['num_bathrooms'],
        'sqft': property['details']?['sqft'],
      },
      'shared_at': DateTime.now().toIso8601String(),
      'app_version': '1.0.0',
    };
  }

  /// Create QR code data for property sharing
  String generateQRCodeData(Map<String, dynamic> property) {
    final shareableData = generateShareableData(property);
    return jsonEncode(shareableData);
  }
}

/// Modal for showing various sharing options
class PropertySharingModal extends StatelessWidget {
  const PropertySharingModal({
    super.key,
    required this.property,
  });

  final Map<String, dynamic> property;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final sharingService = PropertySharingService.instance;
    
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Modal Handle
          Center(
            child: Container(
              margin: const EdgeInsets.only(bottom: 16),
              width: 40,
              height: 4,
              decoration: BoxDecoration(
                color: theme.colorScheme.onSurfaceVariant.withOpacity(0.4),
                borderRadius: BorderRadius.circular(2),
              ),
            ),
          ),
          
          Text(
            'Share Property',
            style: theme.textTheme.titleLarge?.copyWith(
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(height: 20),
          
          // Property preview
          _buildPropertyPreview(theme),
          const SizedBox(height: 20),
          
          // Sharing options
          _buildSharingOption(
            context,
            theme,
            Icons.link,
            'Copy Link',
            'Copy shareable link to clipboard',
            () => sharingService.copyPropertyLink(context, property),
          ),
          
          _buildSharingOption(
            context,
            theme,
            Icons.text_snippet,
            'Copy Details',
            'Copy detailed property information',
            () => sharingService.shareAsText(context, property),
          ),
          
          _buildSharingOption(
            context,
            theme,
            Icons.message,
            'Share via Message',
            'Share through messaging apps',
            () => _shareViaMessage(context, sharingService),
          ),
          
          _buildSharingOption(
            context,
            theme,
            Icons.email,
            'Share via Email',
            'Share through email',
            () => _shareViaEmail(context, sharingService),
          ),
          
          _buildSharingOption(
            context,
            theme,
            Icons.qr_code,
            'QR Code',
            'Generate QR code for property',
            () => _showQRCode(context, sharingService),
          ),
          
          const SizedBox(height: 20),
        ],
      ),
    );
  }

  Widget _buildPropertyPreview(ThemeData theme) {
    final address = property['address'] as Map<String, dynamic>? ?? {};
    final fullAddress = address['full_address'] ?? 'Address not available';
    final price = PropertySharingService.instance._formatPrice(property['list_price']);
    
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: theme.colorScheme.surfaceVariant.withOpacity(0.5),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        children: [
          Container(
            width: 60,
            height: 60,
            decoration: BoxDecoration(
              color: theme.colorScheme.primary.withOpacity(0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(
              Icons.home_outlined,
              color: theme.colorScheme.primary,
              size: 32,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  price,
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w600,
                    color: theme.colorScheme.primary,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  fullAddress,
                  style: theme.textTheme.bodySmall,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSharingOption(
    BuildContext context,
    ThemeData theme,
    IconData icon,
    String title,
    String subtitle,
    VoidCallback onTap,
  ) {
    return ListTile(
      leading: CircleAvatar(
        backgroundColor: theme.colorScheme.primaryContainer,
        child: Icon(
          icon,
          color: theme.colorScheme.onPrimaryContainer,
        ),
      ),
      title: Text(title),
      subtitle: Text(subtitle),
      onTap: () {
        Navigator.pop(context);
        onTap();
      },
    );
  }

  void _shareViaMessage(BuildContext context, PropertySharingService service) {
    // TODO: Implement messaging app integration
    service.shareProperty(
      context, 
      property, 
      customMessage: 'I found this property that might interest you!',
    );
  }

  void _shareViaEmail(BuildContext context, PropertySharingService service) {
    // TODO: Implement email sharing
    service.shareAsText(context, property);
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('Property details ready to paste in email'),
      ),
    );
  }

  void _showQRCode(BuildContext context, PropertySharingService service) {
    final qrData = service.generateQRCodeData(property);
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('QR Code'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // QR Code placeholder - would need qr_flutter package
            Container(
              width: 200,
              height: 200,
              decoration: BoxDecoration(
                color: Colors.grey[200],
                borderRadius: BorderRadius.circular(8),
              ),
              child: const Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.qr_code, size: 64),
                    SizedBox(height: 8),
                    Text('QR Code\nwould appear here'),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            const Text(
              'Scan this QR code to view property details',
              textAlign: TextAlign.center,
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Close'),
          ),
          FilledButton(
            onPressed: () {
              Clipboard.setData(ClipboardData(text: qrData));
              Navigator.pop(context);
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('QR code data copied to clipboard')),
              );
            },
            child: const Text('Copy Data'),
          ),
        ],
      ),
    );
  }
}