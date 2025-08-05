import django_filters
from django_filters import rest_framework as filters
from django.db.models import Q
from django.db.models.functions import Sqrt, Power
from core.models import Listing

class ListingFilter(filters.FilterSet):
    # ===== ADDRESS FILTERS =====
    # Area filter
    area = filters.CharFilter(field_name="address__area", lookup_expr='icontains')
    
    # City filter
    city = filters.CharFilter(field_name="address__city", lookup_expr='icontains')
    city_exact = filters.CharFilter(field_name="address__city", lookup_expr='exact')
    
    # Country filter
    country = filters.CharFilter(field_name="address__country", lookup_expr='icontains')
    country_exact = filters.CharFilter(field_name="address__country", lookup_expr='exact')
    
    # Neighborhood filter
    neighborhood = filters.CharFilter(field_name="address__neighborhood", lookup_expr='icontains')
    
    # Street name filter
    street_name = filters.CharFilter(field_name="address__street_name", lookup_expr='icontains')
    
    # Partial zip code filter (first 2-3 characters)
    zip_code_prefix = filters.CharFilter(method='filter_zip_code_prefix')
    zip_code = filters.CharFilter(field_name="address__zip_code", lookup_expr='icontains')
    
    # State filter
    state = filters.CharFilter(field_name="address__state", lookup_expr='icontains')
    state_exact = filters.CharFilter(field_name="address__state", lookup_expr='exact')
    
    # ===== MAP DATA FILTERS =====
    # Radius search around a point
    latitude = filters.NumberFilter(method='filter_by_location')
    longitude = filters.NumberFilter(method='filter_by_location')
    radius_km = filters.NumberFilter(method='filter_by_location')
    
    # ===== PRICE FILTERS =====
    min_price = filters.NumberFilter(field_name="list_price", lookup_expr='gte')
    max_price = filters.NumberFilter(field_name="list_price", lookup_expr='lte')
    price_range = filters.CharFilter(method='filter_price_range')
    
    # ===== TYPE FILTERS =====
    type = filters.CharFilter(field_name="type", lookup_expr='icontains')
    type_exact = filters.CharFilter(field_name="type", lookup_expr='exact')
    property_class = filters.CharFilter(field_name="property_class", lookup_expr='icontains')
    property_class_exact = filters.CharFilter(field_name="property_class", lookup_expr='exact')
    
    # ===== DETAILS FILTERS =====
    # Property type
    property_type = filters.CharFilter(field_name="details__property_type", lookup_expr='icontains')
    property_type_exact = filters.CharFilter(field_name="details__property_type", lookup_expr='exact')
    
    # Bedrooms and bathrooms
    min_bedrooms = filters.NumberFilter(field_name="details__num_bedrooms", lookup_expr='gte')
    max_bedrooms = filters.NumberFilter(field_name="details__num_bedrooms", lookup_expr='lte')
    min_bathrooms = filters.NumberFilter(field_name="details__num_bathrooms_half", lookup_expr='gte')
    max_bathrooms = filters.NumberFilter(field_name="details__num_bathrooms_half", lookup_expr='lte')
    
    # Square footage
    min_sqft = filters.NumberFilter(field_name="details__sqft", lookup_expr='gte')
    max_sqft = filters.NumberFilter(field_name="details__sqft", lookup_expr='lte')
    
    # Year built
    year_built_from = filters.NumberFilter(field_name="details__year_built", lookup_expr='gte')
    year_built_to = filters.NumberFilter(field_name="details__year_built", lookup_expr='lte')
    
    # Air conditioning
    air_conditioning = filters.CharFilter(field_name="details__air_conditioning", lookup_expr='icontains')
    has_air_conditioning = filters.BooleanFilter(field_name="details__air_conditioning", lookup_expr='isnull', exclude=True)
    
    # Heating
    heating = filters.CharFilter(field_name="details__heating", lookup_expr='icontains')
    
    # Garage
    garage = filters.CharFilter(field_name="details__garage", lookup_expr='icontains')
    has_garage = filters.BooleanFilter(field_name="details__garage", lookup_expr='isnull', exclude=True)
    
    # Style
    style = filters.CharFilter(field_name="details__style", lookup_expr='icontains')
    
    # Zoning
    zoning = filters.CharFilter(field_name="details__zoning", lookup_expr='icontains')
    
    # Water source
    water_source = filters.CharFilter(field_name="details__water_source", lookup_expr='icontains')
    
    # Boolean features
    has_pool = filters.BooleanFilter(field_name="details__swimming_pool")
    has_fireplace = filters.NumberFilter(field_name="details__num_fireplaces", lookup_expr='gte')
    has_elevator = filters.BooleanFilter(field_name="details__elevator")
    has_furnished = filters.BooleanFilter(field_name="details__furnished")
    has_family_room = filters.BooleanFilter(field_name="details__family_room")
    has_waterfront = filters.BooleanFilter(field_name="details__water_front")
    has_central_air = filters.BooleanFilter(field_name="details__central_airConditioning")
    
    # Number of features
    min_fireplaces = filters.NumberFilter(field_name="details__num_fireplaces", lookup_expr='gte')
    max_fireplaces = filters.NumberFilter(field_name="details__num_fireplaces", lookup_expr='lte')
    
    min_garage_spaces = filters.NumberFilter(field_name="details__num_arage_spaces", lookup_expr='gte')
    max_garage_spaces = filters.NumberFilter(field_name="details__num_arage_spaces", lookup_expr='lte')
    
    min_parking_spaces = filters.NumberFilter(field_name="details__num_parking_spaces", lookup_expr='gte')
    max_parking_spaces = filters.NumberFilter(field_name="details__num_parking_spaces", lookup_expr='lte')
    
    min_rooms = filters.NumberFilter(field_name="details__num_rooms", lookup_expr='gte')
    max_rooms = filters.NumberFilter(field_name="details__num_rooms", lookup_expr='lte')
    
    min_kitchens = filters.NumberFilter(field_name="details__numkitchens", lookup_expr='gte')
    max_kitchens = filters.NumberFilter(field_name="details__numkitchens", lookup_expr='lte')
    
    # Foundation and construction
    foundation_type = filters.CharFilter(field_name="details__foundation_type", lookup_expr='icontains')
    exterior_construction1 = filters.CharFilter(field_name="details__exterior_construction1", lookup_expr='icontains')
    exterior_construction2 = filters.CharFilter(field_name="details__exterior_construction2", lookup_expr='icontains')
    
    # Construction status
    construction_status = filters.CharFilter(field_name="details__construction_status", lookup_expr='icontains')
    
    # Business type (for commercial properties)
    business_type = filters.CharFilter(field_name="details__business_type", lookup_expr='icontains')
    
    # ===== EXISTING FILTERS =====
    # Date range filters
    list_date_from = filters.DateFilter(field_name="list_date", lookup_expr='gte')
    list_date_to = filters.DateFilter(field_name="list_date", lookup_expr='lte')
    sold_date_from = filters.DateFilter(field_name="sold_date", lookup_expr='gte')
    sold_date_to = filters.DateFilter(field_name="sold_date", lookup_expr='lte')
    
    # Days on market filters
    min_days_on_market = filters.NumberFilter(field_name="simple_days_on_market", lookup_expr='gte')
    max_days_on_market = filters.NumberFilter(field_name="simple_days_on_market", lookup_expr='lte')
    
    # Photo count filters
    min_photos = filters.NumberFilter(field_name="photo_count", lookup_expr='gte')
    max_photos = filters.NumberFilter(field_name="photo_count", lookup_expr='lte')
    
    # Agent filters
    agent_first_name = filters.CharFilter(field_name="agents__first_name", lookup_expr='icontains')
    agent_last_name = filters.CharFilter(field_name="agents__last_name", lookup_expr='icontains')
    brokerage = filters.CharFilter(field_name="office__brokerage_name", lookup_expr='icontains')
    
    # MLS number filter
    mls_number = filters.CharFilter(field_name="mls_number", lookup_expr='icontains')
    
    # Status filters
    status = filters.CharFilter(field_name="status", lookup_expr='icontains')
    status_exact = filters.CharFilter(field_name="status", lookup_expr='exact')
    
    # ===== CUSTOM FILTER METHODS =====
    
    def filter_zip_code_prefix(self, queryset, name, value):
        """Filter by zip code prefix (first 2-3 characters)"""
        if value:
            return queryset.filter(address__zip_code__startswith=value)
        return queryset
    
    def filter_by_location(self, queryset, name, value):
        """Filter by location radius using simple distance calculation"""
        latitude = self.data.get('latitude')
        longitude = self.data.get('longitude')
        radius_km = self.data.get('radius_km', 10)
        
        if latitude and longitude:
            try:
                lat = float(latitude)
                lng = float(longitude)
                radius = float(radius_km) if radius_km else 10
                
                # Simple bounding box filter (approximate)
                # This is a simplified version that doesn't use extra()
                # For more accurate results, consider using GeoDjango or a spatial database
                lat_range = radius / 111.0  # Approximate km per degree latitude
                lng_range = radius / (111.0 * abs(lat / 90.0))  # Approximate km per degree longitude
                
                return queryset.filter(
                    map_data__latitude__isnull=False,
                    map_data__longitude__isnull=False,
                    map_data__latitude__gte=lat - lat_range,
                    map_data__latitude__lte=lat + lat_range,
                    map_data__longitude__gte=lng - lng_range,
                    map_data__longitude__lte=lng + lng_range
                )
            except (ValueError, TypeError):
                return queryset
        return queryset
    
    def filter_price_range(self, queryset, name, value):
        """Filter by price range in format 'min-max'"""
        if value and '-' in value:
            try:
                min_price, max_price = value.split('-')
                min_price = float(min_price.strip())
                max_price = float(max_price.strip())
                return queryset.filter(list_price__gte=min_price, list_price__lte=max_price)
            except (ValueError, TypeError):
                return queryset
        return queryset

    class Meta:
        model = Listing
        fields = {
            'status': ['exact', 'in'],
            'property_class': ['exact', 'in'],
            'type': ['exact', 'in'],
            'list_price': ['exact', 'gte', 'lte'],
            'sold_price': ['exact', 'gte', 'lte'],
            'photo_count': ['exact', 'gte', 'lte'],
            'simple_days_on_market': ['exact', 'gte', 'lte'],
            'standard_status': ['exact', 'in'],
            'occupancy': ['exact', 'in'],
            'board_id': ['exact'],
            'address__city': ['exact', 'icontains'],
            'address__state': ['exact', 'icontains'],
            'address__zip_code': ['exact', 'icontains'],
            'address__area': ['exact', 'icontains'],
            'address__country': ['exact', 'icontains'],
            'address__neighborhood': ['exact', 'icontains'],
            'address__street_name': ['exact', 'icontains'],
            'details__num_bedrooms': ['exact', 'gte', 'lte'],
            'details__num_bathrooms_half': ['exact', 'gte', 'lte'],
            'details__sqft': ['exact', 'gte', 'lte'],
            'details__year_built': ['exact', 'gte', 'lte'],
            'details__property_type': ['exact', 'icontains'],
            'details__air_conditioning': ['exact', 'icontains'],
            'details__heating': ['exact', 'icontains'],
            'details__garage': ['exact', 'icontains'],
            'details__style': ['exact', 'icontains'],
            'details__zoning': ['exact', 'icontains'],
            'details__water_source': ['exact', 'icontains'],
            'details__foundation_type': ['exact', 'icontains'],
            'details__exterior_construction1': ['exact', 'icontains'],
            'details__exterior_construction2': ['exact', 'icontains'],
            'details__construction_status': ['exact', 'icontains'],
            'details__business_type': ['exact', 'icontains'],
            'agents__first_name': ['exact', 'icontains'],
            'agents__last_name': ['exact', 'icontains'],
            'office__brokerage_name': ['exact', 'icontains'],
        } 