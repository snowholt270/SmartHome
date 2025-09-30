import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Service for managing property favorites with local storage
/// Provides add/remove/check functionality for favorite properties
class FavoritesService extends ChangeNotifier {
  static const String _favoritesKey = 'property_favorites';
  static FavoritesService? _instance;
  
  List<Map<String, dynamic>> _favorites = [];
  bool _isLoaded = false;

  /// Singleton pattern for global access
  static FavoritesService get instance {
    _instance ??= FavoritesService._();
    return _instance!;
  }

  FavoritesService._();

  /// Get current favorites list
  List<Map<String, dynamic>> get favorites => List.unmodifiable(_favorites);

  /// Check if service has been loaded from storage
  bool get isLoaded => _isLoaded;

  /// Get count of favorite properties
  int get count => _favorites.length;

  /// Initialize service by loading favorites from storage
  Future<void> initialize() async {
    if (_isLoaded) return;
    
    try {
      final prefs = await SharedPreferences.getInstance();
      final favoritesJson = prefs.getString(_favoritesKey);
      
      if (favoritesJson != null) {
        final favoritesList = jsonDecode(favoritesJson) as List;
        _favorites = favoritesList.cast<Map<String, dynamic>>();
      }
      
      _isLoaded = true;
      notifyListeners();
    } catch (e) {
      debugPrint('Error loading favorites: $e');
      _favorites = [];
      _isLoaded = true;
    }
  }

  /// Add property to favorites
  Future<bool> addToFavorites(Map<String, dynamic> property) async {
    try {
      // Check if property already exists
      if (isFavorite(property)) {
        return false; // Already in favorites
      }

      // Add timestamp for sorting
      final favoriteProperty = Map<String, dynamic>.from(property);
      favoriteProperty['favorited_at'] = DateTime.now().toIso8601String();
      
      _favorites.add(favoriteProperty);
      await _saveFavorites();
      notifyListeners();
      
      debugPrint('Added property ${property['id']} to favorites');
      return true;
    } catch (e) {
      debugPrint('Error adding to favorites: $e');
      return false;
    }
  }

  /// Remove property from favorites
  Future<bool> removeFromFavorites(Map<String, dynamic> property) async {
    try {
      final propertyId = _getPropertyId(property);
      if (propertyId == null) return false;

      final initialLength = _favorites.length;
      _favorites.removeWhere((fav) => _getPropertyId(fav) == propertyId);
      
      if (_favorites.length != initialLength) {
        await _saveFavorites();
        notifyListeners();
        debugPrint('Removed property $propertyId from favorites');
        return true;
      }
      
      return false; // Property not found in favorites
    } catch (e) {
      debugPrint('Error removing from favorites: $e');
      return false;
    }
  }

  /// Toggle favorite status of a property
  Future<bool> toggleFavorite(Map<String, dynamic> property) async {
    if (isFavorite(property)) {
      return await removeFromFavorites(property);
    } else {
      return await addToFavorites(property);
    }
  }

  /// Check if property is in favorites
  bool isFavorite(Map<String, dynamic> property) {
    final propertyId = _getPropertyId(property);
    if (propertyId == null) return false;

    return _favorites.any((fav) => _getPropertyId(fav) == propertyId);
  }

  /// Get favorite properties sorted by most recently added
  List<Map<String, dynamic>> getFavoritesSorted() {
    final sortedFavorites = List<Map<String, dynamic>>.from(_favorites);
    
    sortedFavorites.sort((a, b) {
      final aTime = DateTime.tryParse((a['favorited_at'] as String?) ?? '');
      final bTime = DateTime.tryParse((b['favorited_at'] as String?) ?? '');
      
      if (aTime == null || bTime == null) return 0;
      return bTime.compareTo(aTime); // Most recent first
    });
    
    return sortedFavorites;
  }

  /// Get favorites filtered by criteria
  List<Map<String, dynamic>> getFavoritesFiltered({
    double? minPrice,
    double? maxPrice,
    int? minBedrooms,
    int? maxBedrooms,
    String? propertyType,
    String? city,
  }) {
    return _favorites.where((property) {
      // Price filtering
      if (minPrice != null || maxPrice != null) {
        final price = _getPropertyPrice(property);
        if (price != null) {
          if (minPrice != null && price < minPrice) return false;
          if (maxPrice != null && price > maxPrice) return false;
        }
      }

      // Bedrooms filtering
      if (minBedrooms != null || maxBedrooms != null) {
        final bedrooms = _getPropertyBedrooms(property);
        if (bedrooms != null) {
          if (minBedrooms != null && bedrooms < minBedrooms) return false;
          if (maxBedrooms != null && bedrooms > maxBedrooms) return false;
        }
      }

      // Property type filtering
      if (propertyType != null && propertyType.isNotEmpty) {
        final type = property['property_type']?.toString().toLowerCase();
        if (type != propertyType.toLowerCase()) return false;
      }

      // City filtering
      if (city != null && city.isNotEmpty) {
        final address = property['address'] as Map<String, dynamic>?;
        final city = address?['city']?.toString().toLowerCase() ?? '';
      final propertyCity = address?['city']?.toString().toLowerCase() ?? '';
        if (propertyCity != city.toLowerCase()) return false;
      }

      return true;
    }).toList();
  }

  /// Clear all favorites
  Future<void> clearAll() async {
    try {
      _favorites.clear();
      await _saveFavorites();
      notifyListeners();
      debugPrint('Cleared all favorites');
    } catch (e) {
      debugPrint('Error clearing favorites: $e');
    }
  }

  /// Get statistics about favorites
  Map<String, dynamic> getStatistics() {
    if (_favorites.isEmpty) {
      return {
        'total': 0,
        'average_price': 0.0,
        'property_types': <String, int>{},
        'cities': <String, int>{},
      };
    }

    final propertyTypes = <String, int>{};
    final cities = <String, int>{};
    double totalPrice = 0;
    int propertiesWithPrice = 0;

    for (final property in _favorites) {
      // Property types
      final type = property['property_type']?.toString() ?? 'Unknown';
      propertyTypes[type] = (propertyTypes[type] ?? 0) + 1;

      // Cities
      final address = property['address'] as Map<String, dynamic>?;
      final city = address?['city']?.toString() ?? 'Unknown';
      cities[city] = (cities[city] ?? 0) + 1;

      // Price calculation
      final price = _getPropertyPrice(property);
      if (price != null) {
        totalPrice += price;
        propertiesWithPrice++;
      }
    }

    return {
      'total': _favorites.length,
      'average_price': propertiesWithPrice > 0 ? totalPrice / propertiesWithPrice : 0.0,
      'property_types': propertyTypes,
      'cities': cities,
    };
  }

  /// Save favorites to local storage
  Future<void> _saveFavorites() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final favoritesJson = jsonEncode(_favorites);
      await prefs.setString(_favoritesKey, favoritesJson);
    } catch (e) {
      debugPrint('Error saving favorites: $e');
    }
  }

  /// Extract property ID from property data
  dynamic _getPropertyId(Map<String, dynamic> property) {
    return property['id'] ?? property['property_id'];
  }

  /// Extract property price from property data
  double? _getPropertyPrice(Map<String, dynamic> property) {
    final price = property['list_price'];
    if (price == null) return null;
    return double.tryParse(price.toString());
  }

  /// Extract bedrooms count from property data
  int? _getPropertyBedrooms(Map<String, dynamic> property) {
    final details = property['details'] as Map<String, dynamic>?;
    final bedrooms = details?['num_bedrooms'];
    if (bedrooms == null) return null;
    return int.tryParse(bedrooms.toString());
  }

  /// Export favorites data (for backup/sharing)
  String exportFavorites() {
    return jsonEncode({
      'export_date': DateTime.now().toIso8601String(),
      'version': '1.0',
      'favorites': _favorites,
    });
  }

  /// Import favorites data (from backup/sharing)
  Future<bool> importFavorites(String data, {bool merge = false}) async {
    try {
      final importData = jsonDecode(data) as Map<String, dynamic>;
      final importedFavorites = importData['favorites'] as List;
      
      if (!merge) {
        _favorites.clear();
      }

      for (final favorite in importedFavorites) {
        final property = favorite as Map<String, dynamic>;
        if (!isFavorite(property)) {
          _favorites.add(property);
        }
      }

      await _saveFavorites();
      notifyListeners();
      return true;
    } catch (e) {
      debugPrint('Error importing favorites: $e');
      return false;
    }
  }
}