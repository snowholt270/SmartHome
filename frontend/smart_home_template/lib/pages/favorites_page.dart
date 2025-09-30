import 'package:flutter/material.dart';
import '../services/favorites_service.dart';
import '../widgets/property_cards_grid.dart';
import '../widgets/property_detail_modal.dart';

/// Favorites page displaying saved properties with filtering and management options
class FavoritesPage extends StatefulWidget {
  const FavoritesPage({super.key});

  @override
  State<FavoritesPage> createState() => _FavoritesPageState();
}

class _FavoritesPageState extends State<FavoritesPage> {
  late final FavoritesService _favoritesService;
  List<Map<String, dynamic>> _displayedFavorites = [];
  bool _isLoading = true;
  String _sortBy = 'recent'; // recent, price_low, price_high, bedrooms
  
  // Filter options
  double? _minPrice;
  double? _maxPrice;
  int? _minBedrooms;
  String? _selectedPropertyType;
  String? _selectedCity;

  @override
  void initState() {
    super.initState();
    _favoritesService = FavoritesService.instance;
    _initializeFavorites();
  }

  Future<void> _initializeFavorites() async {
    await _favoritesService.initialize();
    _updateDisplayedFavorites();
    
    // Listen to favorites changes
    _favoritesService.addListener(_updateDisplayedFavorites);
    
    if (mounted) {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  void dispose() {
    _favoritesService.removeListener(_updateDisplayedFavorites);
    super.dispose();
  }

  void _updateDisplayedFavorites() {
    if (!mounted) return;
    
    setState(() {
      // Apply filters
      _displayedFavorites = _favoritesService.getFavoritesFiltered(
        minPrice: _minPrice,
        maxPrice: _maxPrice,
        minBedrooms: _minBedrooms,
        propertyType: _selectedPropertyType,
        city: _selectedCity,
      );
      
      // Apply sorting
      _applySorting();
    });
  }

  void _applySorting() {
    switch (_sortBy) {
      case 'recent':
        _displayedFavorites.sort((a, b) {
          final aTime = DateTime.tryParse((a['favorited_at'] as String?) ?? '');
          final bTime = DateTime.tryParse((b['favorited_at'] as String?) ?? '');
          if (aTime == null || bTime == null) return 0;
          return bTime.compareTo(aTime);
        });
        break;
      case 'price_low':
        _displayedFavorites.sort((a, b) {
          final aPrice = double.tryParse(a['list_price']?.toString() ?? '0') ?? 0;
          final bPrice = double.tryParse(b['list_price']?.toString() ?? '0') ?? 0;
          return aPrice.compareTo(bPrice);
        });
        break;
      case 'price_high':
        _displayedFavorites.sort((a, b) {
          final aPrice = double.tryParse(a['list_price']?.toString() ?? '0') ?? 0;
          final bPrice = double.tryParse(b['list_price']?.toString() ?? '0') ?? 0;
          return bPrice.compareTo(aPrice);
        });
        break;
      case 'bedrooms':
        _displayedFavorites.sort((a, b) {
          final aDetails = a['details'] as Map<String, dynamic>? ?? {};
          final bDetails = b['details'] as Map<String, dynamic>? ?? {};
          final aBedrooms = int.tryParse(aDetails['num_bedrooms']?.toString() ?? '0') ?? 0;
          final bBedrooms = int.tryParse(bDetails['num_bedrooms']?.toString() ?? '0') ?? 0;
          return bBedrooms.compareTo(aBedrooms);
        });
        break;
    }
  }

  void _showFilterDialog() {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (context) => _FilterModal(
        minPrice: _minPrice,
        maxPrice: _maxPrice,
        minBedrooms: _minBedrooms,
        selectedPropertyType: _selectedPropertyType,
        selectedCity: _selectedCity,
        onApplyFilters: (filters) {
          setState(() {
            _minPrice = filters['minPrice'] as double?;
            _maxPrice = filters['maxPrice'] as double?;
            _minBedrooms = filters['minBedrooms'] as int?;
            _selectedPropertyType = filters['propertyType'] as String?;
            _selectedCity = filters['city'] as String?;
          });
          _updateDisplayedFavorites();
        },
      ),
    );
  }

  void _showSortDialog() {
    showModalBottomSheet(
      context: context,
      builder: (context) {
        return Container(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Sort By',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
              const SizedBox(height: 16),
              
              ListTile(
                leading: const Icon(Icons.access_time),
                title: const Text('Most Recent'),
                trailing: _sortBy == 'recent' ? const Icon(Icons.check) : null,
                onTap: () {
                  setState(() => _sortBy = 'recent');
                  _updateDisplayedFavorites();
                  Navigator.pop(context);
                },
              ),
              ListTile(
                leading: const Icon(Icons.arrow_upward),
                title: const Text('Price: Low to High'),
                trailing: _sortBy == 'price_low' ? const Icon(Icons.check) : null,
                onTap: () {
                  setState(() => _sortBy = 'price_low');
                  _updateDisplayedFavorites();
                  Navigator.pop(context);
                },
              ),
              ListTile(
                leading: const Icon(Icons.arrow_downward),
                title: const Text('Price: High to Low'),
                trailing: _sortBy == 'price_high' ? const Icon(Icons.check) : null,
                onTap: () {
                  setState(() => _sortBy = 'price_high');
                  _updateDisplayedFavorites();
                  Navigator.pop(context);
                },
              ),
              ListTile(
                leading: const Icon(Icons.bed),
                title: const Text('Bedrooms'),
                trailing: _sortBy == 'bedrooms' ? const Icon(Icons.check) : null,
                onTap: () {
                  setState(() => _sortBy = 'bedrooms');
                  _updateDisplayedFavorites();
                  Navigator.pop(context);
                },
              ),
            ],
          ),
        );
      },
    );
  }

  void _clearAllFavorites() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Clear All Favorites'),
        content: const Text('Are you sure you want to remove all favorite properties? This action cannot be undone.'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () async {
              await _favoritesService.clearAll();
              if (mounted) {
                Navigator.pop(context);
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('All favorites cleared')),
                );
              }
            },
            child: const Text('Clear All'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Scaffold(
      appBar: AppBar(
        title: const Text('Favorite Properties'),
        actions: [
          if (_displayedFavorites.isNotEmpty) ...[
            IconButton(
              onPressed: _showSortDialog,
              icon: const Icon(Icons.sort),
              tooltip: 'Sort',
            ),
            IconButton(
              onPressed: _showFilterDialog,
              icon: const Icon(Icons.filter_list),
              tooltip: 'Filter',
            ),
            PopupMenuButton(
              itemBuilder: (context) => [
                PopupMenuItem(
                  onTap: _clearAllFavorites,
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
      body: _isLoading 
          ? const Center(child: CircularProgressIndicator())
          : _buildContent(theme),
    );
  }

  Widget _buildContent(ThemeData theme) {
    if (_displayedFavorites.isEmpty) {
      return _buildEmptyState(theme);
    }

    return Column(
      children: [
        // Statistics header
        _buildStatisticsHeader(theme),
        
        // Favorites grid
        Expanded(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: PropertyCardsGrid(
              properties: _displayedFavorites,
              maxInitialItems: _displayedFavorites.length, // Show all favorites
                            onPropertyTap: (property) {\n                // Show property details\n                showModalBottomSheet<void>(\n                  context: context,\n                  isScrollControlled: true,\n                  backgroundColor: Colors.transparent,\n                  builder: (context) => Container(\n                    height: MediaQuery.of(context).size.height * 0.8,\n                    decoration: BoxDecoration(\n                      color: Theme.of(context).colorScheme.surface,\n                      borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),\n                    ),\n                    child: Center(\n                      child: Text('Property Details: \${property['mls_number'] ?? 'Unknown'}'),\n                    ),\n                  ),\n                );
              },
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildStatisticsHeader(ThemeData theme) {
    final stats = _favoritesService.getStatistics();
    final totalFavorites = _favoritesService.count;
    final displayedCount = _displayedFavorites.length;
    
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surfaceVariant.withOpacity(0.3),
        border: Border(
          bottom: BorderSide(
            color: theme.colorScheme.outlineVariant,
            width: 1,
          ),
        ),
      ),
      child: Row(
        children: [
          Expanded(
            child: Text(
              displayedCount == totalFavorites
                  ? '$totalFavorites favorite properties'
                  : '$displayedCount of $totalFavorites favorites',
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          if (stats['average_price'] > 0)
            Text(
              'Avg: ${_formatPrice(stats['average_price'])}',
              style: theme.textTheme.bodyMedium?.copyWith(
                color: theme.colorScheme.primary,
                fontWeight: FontWeight.w500,
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildEmptyState(ThemeData theme) {
    final hasFilters = _minPrice != null || 
                       _maxPrice != null || 
                       _minBedrooms != null || 
                       _selectedPropertyType != null || 
                       _selectedCity != null;

    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              hasFilters ? Icons.filter_list_off : Icons.favorite_outline,
              size: 64,
              color: theme.colorScheme.primary.withOpacity(0.5),
            ),
            const SizedBox(height: 16),
            Text(
              hasFilters 
                  ? 'No properties match your filters'
                  : 'No favorite properties yet',
              style: theme.textTheme.headlineSmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              hasFilters
                  ? 'Try adjusting your filters to see more properties.'
                  : 'Properties you save will appear here for easy access.',
              style: theme.textTheme.bodyMedium?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            if (hasFilters)
              OutlinedButton.icon(
                onPressed: () {
                  setState(() {
                    _minPrice = null;
                    _maxPrice = null;
                    _minBedrooms = null;
                    _selectedPropertyType = null;
                    _selectedCity = null;
                  });
                  _updateDisplayedFavorites();
                },
                icon: const Icon(Icons.clear_all),
                label: const Text('Clear Filters'),
              )
            else
              FilledButton.icon(
                onPressed: () {
                  Navigator.pop(context); // Go back to main app
                },
                icon: const Icon(Icons.search),
                label: const Text('Find Properties'),
              ),
          ],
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
}

/// Filter modal for favorites page
class _FilterModal extends StatefulWidget {
  const _FilterModal({
    this.minPrice,
    this.maxPrice,
    this.minBedrooms,
    this.selectedPropertyType,
    this.selectedCity,
    required this.onApplyFilters,
  });

  final double? minPrice;
  final double? maxPrice;
  final int? minBedrooms;
  final String? selectedPropertyType;
  final String? selectedCity;
  final Function(Map<String, dynamic>) onApplyFilters;

  @override
  State<_FilterModal> createState() => _FilterModalState();
}

class _FilterModalState extends State<_FilterModal> {
  late double? _minPrice;
  late double? _maxPrice;
  late int? _minBedrooms;
  late String? _selectedPropertyType;
  late String? _selectedCity;

  final _propertyTypes = ['House', 'Apartment', 'Condo', 'Townhouse'];
  final _bedroomOptions = [1, 2, 3, 4, 5];

  @override
  void initState() {
    super.initState();
    _minPrice = widget.minPrice;
    _maxPrice = widget.maxPrice;
    _minBedrooms = widget.minBedrooms;
    _selectedPropertyType = widget.selectedPropertyType;
    _selectedCity = widget.selectedCity;
  }

  void _clearFilters() {
    setState(() {
      _minPrice = null;
      _maxPrice = null;
      _minBedrooms = null;
      _selectedPropertyType = null;
      _selectedCity = null;
    });
  }

  void _applyFilters() {
    widget.onApplyFilters({
      'minPrice': _minPrice,
      'maxPrice': _maxPrice,
      'minBedrooms': _minBedrooms,
      'propertyType': _selectedPropertyType,
      'city': _selectedCity,
    });
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Container(
      height: MediaQuery.of(context).size.height * 0.8,
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: Column(
        children: [
          // Modal Handle
          Container(
            margin: const EdgeInsets.only(top: 12, bottom: 8),
            width: 40,
            height: 4,
            decoration: BoxDecoration(
              color: theme.colorScheme.onSurfaceVariant.withOpacity(0.4),
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          
          // Header
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    'Filter Favorites',
                    style: theme.textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
                TextButton(
                  onPressed: _clearFilters,
                  child: const Text('Clear All'),
                ),
              ],
            ),
          ),
          
          // Content
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Price Range
                  Text(
                    'Price Range',
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          decoration: const InputDecoration(
                            labelText: 'Min Price',
                            prefixText: '\$',
                            border: OutlineInputBorder(),
                          ),
                          keyboardType: TextInputType.number,
                          initialValue: _minPrice?.toStringAsFixed(0),
                          onChanged: (value) {
                            _minPrice = double.tryParse(value);
                          },
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: TextFormField(
                          decoration: const InputDecoration(
                            labelText: 'Max Price',
                            prefixText: '\$',
                            border: OutlineInputBorder(),
                          ),
                          keyboardType: TextInputType.number,
                          initialValue: _maxPrice?.toStringAsFixed(0),
                          onChanged: (value) {
                            _maxPrice = double.tryParse(value);
                          },
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  
                  // Bedrooms
                  Text(
                    'Minimum Bedrooms',
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    children: _bedroomOptions.map((bedrooms) {
                      return ChoiceChip(
                        label: Text('$bedrooms+'),
                        selected: _minBedrooms == bedrooms,
                        onSelected: (selected) {
                          setState(() {
                            _minBedrooms = selected ? bedrooms : null;
                          });
                        },
                      );
                    }).toList(),
                  ),
                  const SizedBox(height: 24),
                  
                  // Property Type
                  Text(
                    'Property Type',
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    children: _propertyTypes.map((type) {
                      return ChoiceChip(
                        label: Text(type),
                        selected: _selectedPropertyType == type,
                        onSelected: (selected) {
                          setState(() {
                            _selectedPropertyType = selected ? type : null;
                          });
                        },
                      );
                    }).toList(),
                  ),
                ],
              ),
            ),
          ),
          
          // Apply button
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              color: theme.colorScheme.surface,
              border: Border(
                top: BorderSide(
                  color: theme.colorScheme.outlineVariant,
                  width: 1,
                ),
              ),
            ),
            child: SizedBox(
              width: double.infinity,
              child: FilledButton(
                onPressed: _applyFilters,
                child: const Text('Apply Filters'),
              ),
            ),
          ),
        ],
      ),
    );
  }
}