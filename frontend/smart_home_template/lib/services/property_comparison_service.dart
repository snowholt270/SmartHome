import 'package:flutter/material.dart';
import '../services/property_sharing_service.dart';

/// Service for comparing multiple properties side by side
/// Provides comparison functionality with detailed analysis
class PropertyComparisonService extends ChangeNotifier {
  static PropertyComparisonService? _instance;
  
  /// Singleton pattern for global access
  static PropertyComparisonService get instance {
    _instance ??= PropertyComparisonService._();
    return _instance!;
  }

  PropertyComparisonService._();

  final List<Map<String, dynamic>> _comparisonList = [];

  /// Get current comparison list
  List<Map<String, dynamic>> get comparisonList => List.unmodifiable(_comparisonList);

  /// Get count of properties in comparison
  int get count => _comparisonList.length;

  /// Maximum properties allowed in comparison
  static const int maxComparisonItems = 4;

  /// Check if property is in comparison list
  bool isInComparison(Map<String, dynamic> property) {
    final propertyId = _getPropertyId(property);
    if (propertyId == null) return false;
    
    return _comparisonList.any((item) => _getPropertyId(item) == propertyId);
  }

  /// Add property to comparison list
  bool addToComparison(Map<String, dynamic> property) {
    if (_comparisonList.length >= maxComparisonItems) {
      return false; // Maximum reached
    }
    
    if (isInComparison(property)) {
      return false; // Already in comparison
    }

    _comparisonList.add(property);
    notifyListeners();
    return true;
  }

  /// Remove property from comparison list
  bool removeFromComparison(Map<String, dynamic> property) {
    final propertyId = _getPropertyId(property);
    if (propertyId == null) return false;

    final initialLength = _comparisonList.length;
    _comparisonList.removeWhere((item) => _getPropertyId(item) == propertyId);
    
    if (_comparisonList.length != initialLength) {
      notifyListeners();
      return true;
    }
    
    return false;
  }

  /// Toggle property in comparison list
  bool toggleComparison(Map<String, dynamic> property) {
    if (isInComparison(property)) {
      return removeFromComparison(property);
    } else {
      return addToComparison(property);
    }
  }

  /// Clear all properties from comparison
  void clearComparison() {
    _comparisonList.clear();
    notifyListeners();
  }

  /// Get comparison analysis
  Map<String, dynamic> getComparisonAnalysis() {
    if (_comparisonList.isEmpty) {
      return {
        'price_analysis': {},
        'feature_comparison': {},
        'location_analysis': {},
        'recommendations': [],
      };
    }

    return {
      'price_analysis': _analyzePrices(),
      'feature_comparison': _compareFeatures(),
      'location_analysis': _analyzeLocations(),
      'recommendations': _generateRecommendations(),
    };
  }

  /// Analyze price differences and statistics
  Map<String, dynamic> _analyzePrices() {
    final prices = _comparisonList
        .map((property) => _getPropertyPrice(property))
        .where((price) => price != null)
        .cast<double>()
        .toList();

    if (prices.isEmpty) {
      return {
        'min_price': 0.0,
        'max_price': 0.0,
        'average_price': 0.0,
        'price_range': 0.0,
        'price_distribution': <String, int>{},
      };
    }

    prices.sort();
    final minPrice = prices.first;
    final maxPrice = prices.last;
    final avgPrice = prices.reduce((a, b) => a + b) / prices.length;
    final priceRange = maxPrice - minPrice;

    // Price distribution by ranges
    final priceDistribution = <String, int>{};
    for (final price in prices) {
      String range;
      if (price < 300000) {
        range = '<\$300K';
      } else if (price < 500000) {
        range = '\$300K-\$500K';
      } else if (price < 750000) {
        range = '\$500K-\$750K';
      } else if (price < 1000000) {
        range = '\$750K-\$1M';
      } else {
        range = '>\$1M';
      }
      priceDistribution[range] = (priceDistribution[range] ?? 0) + 1;
    }

    return {
      'min_price': minPrice,
      'max_price': maxPrice,
      'average_price': avgPrice,
      'price_range': priceRange,
      'price_distribution': priceDistribution,
    };
  }

  /// Compare features across properties
  Map<String, dynamic> _compareFeatures() {
    final bedroomCounts = <int, int>{};
    final bathroomCounts = <int, int>{};
    final propertyTypes = <String, int>{};
    final yearBuiltRanges = <String, int>{};

    for (final property in _comparisonList) {
      final details = property['details'] as Map<String, dynamic>? ?? {};
      
      // Bedrooms
      final bedrooms = int.tryParse(details['num_bedrooms']?.toString() ?? '0') ?? 0;
      bedroomCounts[bedrooms] = (bedroomCounts[bedrooms] ?? 0) + 1;
      
      // Bathrooms
      final bathrooms = int.tryParse(details['num_bathrooms']?.toString() ?? '0') ?? 0;
      bathroomCounts[bathrooms] = (bathroomCounts[bathrooms] ?? 0) + 1;
      
      // Property types
      final type = property['property_type']?.toString() ?? 'Unknown';
      propertyTypes[type] = (propertyTypes[type] ?? 0) + 1;
      
      // Year built ranges
      final yearBuilt = int.tryParse(details['year_built']?.toString() ?? '0') ?? 0;
      String yearRange;
      if (yearBuilt == 0) {
        yearRange = 'Unknown';
      } else if (yearBuilt < 1980) {
        yearRange = 'Before 1980';
      } else if (yearBuilt < 2000) {
        yearRange = '1980-1999';
      } else if (yearBuilt < 2010) {
        yearRange = '2000-2009';
      } else {
        yearRange = '2010+';
      }
      yearBuiltRanges[yearRange] = (yearBuiltRanges[yearRange] ?? 0) + 1;
    }

    return {
      'bedroom_distribution': bedroomCounts,
      'bathroom_distribution': bathroomCounts,
      'property_type_distribution': propertyTypes,
      'year_built_distribution': yearBuiltRanges,
    };
  }

  /// Analyze location patterns
  Map<String, dynamic> _analyzeLocations() {
    final cities = <String, int>{};
    final states = <String, int>{};

    for (final property in _comparisonList) {
      final address = property['address'] as Map<String, dynamic>? ?? {};
      
      final city = address['city']?.toString() ?? 'Unknown';
      cities[city] = (cities[city] ?? 0) + 1;
      
      final state = address['state']?.toString() ?? 'Unknown';
      states[state] = (states[state] ?? 0) + 1;
    }

    return {
      'city_distribution': cities,
      'state_distribution': states,
    };
  }

  /// Generate recommendations based on comparison
  List<String> _generateRecommendations() {
    final recommendations = <String>[];
    
    if (_comparisonList.length < 2) {
      recommendations.add('Add more properties to get meaningful comparisons');
      return recommendations;
    }

    final priceAnalysis = _analyzePrices();
    final featureComparison = _compareFeatures();

    // Price recommendations
    final priceRange = priceAnalysis['price_range'] as double;
    if (priceRange > 200000) {
      recommendations.add('Consider your budget carefully - there\'s a \$${(priceRange / 1000).toStringAsFixed(0)}K price difference');
    }

    // Feature recommendations
    final bedroomDist = featureComparison['bedroom_distribution'] as Map<int, int>;
    if (bedroomDist.length > 2) {
      recommendations.add('You\'re comparing properties with different bedroom counts - prioritize your space needs');
    }

    final propertyTypeDist = featureComparison['property_type_distribution'] as Map<String, int>;
    if (propertyTypeDist.length > 1) {
      recommendations.add('Mixed property types in comparison - consider maintenance and lifestyle differences');
    }

    // Location recommendations
    final locationAnalysis = _analyzeLocations();
    final cityDist = locationAnalysis['city_distribution'] as Map<String, int>;
    if (cityDist.length > 1) {
      recommendations.add('Properties in different cities - factor in commute times and local amenities');
    }

    // Value recommendations
    final avgPrice = priceAnalysis['average_price'] as double;
    for (final property in _comparisonList) {
      final price = _getPropertyPrice(property) ?? 0;
      final details = property['details'] as Map<String, dynamic>? ?? {};
      final sqft = double.tryParse(details['sqft']?.toString() ?? '0') ?? 0;
      
      if (price > 0 && sqft > 0) {
        final pricePerSqft = price / sqft;
        if (price < avgPrice * 0.9 && pricePerSqft < 200) {
          final address = property['address'] as Map<String, dynamic>? ?? {};
          final city = address['city'] ?? 'this property';
          recommendations.add('$city property offers good value at \$${pricePerSqft.toStringAsFixed(0)}/sqft');
        }
      }
    }

    if (recommendations.isEmpty) {
      recommendations.add('All properties look well-matched for comparison');
    }

    return recommendations;
  }

  /// Share comparison results
  Future<bool> shareComparison(BuildContext context) async {
    if (_comparisonList.isEmpty) return false;
    
    return await PropertySharingService.instance.sharePropertyComparison(
      context, 
      _comparisonList,
    );
  }

  /// Export comparison data
  Map<String, dynamic> exportComparisonData() {
    return {
      'properties': _comparisonList,
      'analysis': getComparisonAnalysis(),
      'exported_at': DateTime.now().toIso8601String(),
      'property_count': _comparisonList.length,
    };
  }

  /// Get property ID from property data
  dynamic _getPropertyId(Map<String, dynamic> property) {
    return property['id'] ?? property['property_id'];
  }

  /// Get property price from property data
  double? _getPropertyPrice(Map<String, dynamic> property) {
    final price = property['list_price'];
    if (price == null) return null;
    return double.tryParse(price.toString());
  }
}

/// Floating Action Button for property comparison
class PropertyComparisonFAB extends StatelessWidget {
  const PropertyComparisonFAB({super.key});

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: PropertyComparisonService.instance,
      builder: (context, child) {
        final comparisonService = PropertyComparisonService.instance;
        final count = comparisonService.count;
        
        if (count == 0) {
          return const SizedBox.shrink();
        }

        return Stack(
          children: [
            FloatingActionButton(
              onPressed: () => _showComparisonPage(context),
              child: const Icon(Icons.compare_arrows),
            ),
            
            // Comparison count badge
            Positioned(
              right: 0,
              top: 0,
              child: Container(
                padding: const EdgeInsets.all(2),
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.error,
                  borderRadius: BorderRadius.circular(12),
                ),
                constraints: const BoxConstraints(
                  minWidth: 20,
                  minHeight: 20,
                ),
                child: Text(
                  count.toString(),
                  style: TextStyle(
                    color: Theme.of(context).colorScheme.onError,
                    fontSize: 12,
                    fontWeight: FontWeight.bold,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
            ),
          ],
        );
      },
    );
  }

  void _showComparisonPage(BuildContext context) {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (context) => const PropertyComparisonPage(),
      ),
    );
  }
}

/// Full-screen property comparison page
class PropertyComparisonPage extends StatefulWidget {
  const PropertyComparisonPage({super.key});

  @override
  State<PropertyComparisonPage> createState() => _PropertyComparisonPageState();
}

class _PropertyComparisonPageState extends State<PropertyComparisonPage> {
  late final PropertyComparisonService _comparisonService;
  Map<String, dynamic>? _analysisData;

  @override
  void initState() {
    super.initState();
    _comparisonService = PropertyComparisonService.instance;
    _updateAnalysis();
    _comparisonService.addListener(_updateAnalysis);
  }

  @override
  void dispose() {
    _comparisonService.removeListener(_updateAnalysis);
    super.dispose();
  }

  void _updateAnalysis() {
    if (mounted) {
      setState(() {
        _analysisData = _comparisonService.getComparisonAnalysis();
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final properties = _comparisonService.comparisonList;
    
    return Scaffold(
      appBar: AppBar(
        title: Text('Compare Properties (${properties.length})'),
        actions: [
          if (properties.isNotEmpty) ...[
            IconButton(
              onPressed: () => _comparisonService.shareComparison(context),
              icon: const Icon(Icons.share),
              tooltip: 'Share Comparison',
            ),
            PopupMenuButton(
              itemBuilder: (context) => [
                PopupMenuItem(
                  onTap: () {
                    _comparisonService.clearComparison();
                    Navigator.pop(context);
                  },
                  child: const Row(
                    children: [
                      Icon(Icons.clear_all),
                      SizedBox(width: 8),
                      Text('Clear All'),
                    ],
                  ),
                ),
              ],
            ),
          ],
        ],
      ),
      body: properties.isEmpty
          ? _buildEmptyState(theme)
          : _buildComparisonContent(theme, properties),
    );
  }

  Widget _buildEmptyState(ThemeData theme) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.compare_arrows,
              size: 64,
              color: theme.colorScheme.primary.withOpacity(0.5),
            ),
            const SizedBox(height: 16),
            Text(
              'No Properties to Compare',
              style: theme.textTheme.headlineSmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Add properties to comparison from property cards to see side-by-side analysis.',
              style: theme.textTheme.bodyMedium?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            FilledButton.icon(
              onPressed: () => Navigator.pop(context),
              icon: const Icon(Icons.search),
              label: const Text('Find Properties'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildComparisonContent(ThemeData theme, List<Map<String, dynamic>> properties) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Property cards grid
          _buildPropertyGrid(theme, properties),
          const SizedBox(height: 24),
          
          // Analysis sections
          if (_analysisData != null) ...[
            _buildPriceAnalysis(theme),
            const SizedBox(height: 20),
            _buildFeatureComparison(theme),
            const SizedBox(height: 20),
            _buildRecommendations(theme),
          ],
        ],
      ),
    );
  }

  Widget _buildPropertyGrid(ThemeData theme, List<Map<String, dynamic>> properties) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Properties in Comparison',
          style: theme.textTheme.titleLarge?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 12),
        
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            crossAxisSpacing: 12,
            mainAxisSpacing: 12,
            childAspectRatio: 0.8,
          ),
          itemCount: properties.length,
          itemBuilder: (context, index) {
            final property = properties[index];
            return _buildComparisonCard(theme, property, index + 1);
          },
        ),
      ],
    );
  }

  Widget _buildComparisonCard(ThemeData theme, Map<String, dynamic> property, int index) {
    final address = property['address'] as Map<String, dynamic>? ?? {};
    final details = property['details'] as Map<String, dynamic>? ?? {};
    final price = _formatPrice(property['list_price']);
    final bedrooms = details['num_bedrooms'] ?? 'N/A';
    final bathrooms = details['num_bathrooms'] ?? 'N/A';
    final sqft = details['sqft'] ?? 'N/A';
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header with remove button
            Row(
              children: [
                CircleAvatar(
                  radius: 12,
                  backgroundColor: theme.colorScheme.primary,
                  child: Text(
                    index.toString(),
                    style: TextStyle(
                      color: theme.colorScheme.onPrimary,
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
                const Spacer(),
                IconButton.filled(
                  onPressed: () => _comparisonService.removeFromComparison(property),
                  icon: const Icon(Icons.close, size: 16),
                  style: IconButton.styleFrom(
                    minimumSize: const Size(32, 32),
                    backgroundColor: theme.colorScheme.errorContainer,
                    foregroundColor: theme.colorScheme.onErrorContainer,
                  ),
                ),
              ],
            ),
            
            const SizedBox(height: 8),
            
            // Price
            Text(
              price,
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
                color: theme.colorScheme.primary,
              ),
            ),
            
            const SizedBox(height: 4),
            
            // Address
            Text(
              address['full_address'] ?? 'Address N/A',
              style: theme.textTheme.bodySmall,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
            
            const SizedBox(height: 8),
            
            // Specs
            Text(
              '$bedrooms bed • $bathrooms bath',
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
            ),
            Text(
              '$sqft sqft',
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPriceAnalysis(ThemeData theme) {
    final priceAnalysis = _analysisData!['price_analysis'] as Map<String, dynamic>;
    final minPrice = priceAnalysis['min_price'] as double;
    final maxPrice = priceAnalysis['max_price'] as double;
    final avgPrice = priceAnalysis['average_price'] as double;
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Price Analysis',
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 12),
            
            Row(
              children: [
                Expanded(
                  child: _buildStatCard(theme, 'Lowest', _formatPrice(minPrice), Icons.trending_down),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: _buildStatCard(theme, 'Average', _formatPrice(avgPrice), Icons.analytics),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: _buildStatCard(theme, 'Highest', _formatPrice(maxPrice), Icons.trending_up),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFeatureComparison(ThemeData theme) {
    final featureComparison = _analysisData!['feature_comparison'] as Map<String, dynamic>;
    final bedroomDist = featureComparison['bedroom_distribution'] as Map<int, int>;
    final propertyTypeDist = featureComparison['property_type_distribution'] as Map<String, int>;
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Feature Comparison',
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 12),
            
            if (bedroomDist.isNotEmpty) ...[
              Text(
                'Bedrooms',
                style: theme.textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.w500,
                ),
              ),
              const SizedBox(height: 4),
              Wrap(
                spacing: 8,
                children: bedroomDist.entries.map((entry) {
                  return Chip(
                    label: Text('${entry.key} bed (${entry.value})'),
                    backgroundColor: theme.colorScheme.primaryContainer,
                  );
                }).toList(),
              ),
              const SizedBox(height: 12),
            ],
            
            if (propertyTypeDist.isNotEmpty) ...[
              Text(
                'Property Types',
                style: theme.textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.w500,
                ),
              ),
              const SizedBox(height: 4),
              Wrap(
                spacing: 8,
                children: propertyTypeDist.entries.map((entry) {
                  return Chip(
                    label: Text('${entry.key} (${entry.value})'),
                    backgroundColor: theme.colorScheme.secondaryContainer,
                  );
                }).toList(),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildRecommendations(ThemeData theme) {
    final recommendations = _analysisData!['recommendations'] as List<String>;
    
    if (recommendations.isEmpty) return const SizedBox.shrink();
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(
                  Icons.lightbulb_outline,
                  color: theme.colorScheme.primary,
                ),
                const SizedBox(width: 8),
                Text(
                  'Recommendations',
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            
            ...recommendations.map((recommendation) {
              return Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      margin: const EdgeInsets.only(top: 6),
                      width: 4,
                      height: 4,
                      decoration: BoxDecoration(
                        color: theme.colorScheme.primary,
                        shape: BoxShape.circle,
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        recommendation,
                        style: theme.textTheme.bodyMedium,
                      ),
                    ),
                  ],
                ),
              );
            }).toList(),
          ],
        ),
      ),
    );
  }

  Widget _buildStatCard(ThemeData theme, String label, String value, IconData icon) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: theme.colorScheme.surfaceVariant.withOpacity(0.5),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        children: [
          Icon(icon, size: 20, color: theme.colorScheme.primary),
          const SizedBox(height: 4),
          Text(
            value,
            style: theme.textTheme.titleSmall?.copyWith(
              fontWeight: FontWeight.w600,
            ),
          ),
          Text(
            label,
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
        ],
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
}