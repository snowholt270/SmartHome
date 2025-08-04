import django_filters
from django_filters import rest_framework as filters
from core.models import Listing

class ListingFilter(filters.FilterSet):
    # Price range filters
    min_price = filters.NumberFilter(field_name="list_price", lookup_expr='gte')
    max_price = filters.NumberFilter(field_name="list_price", lookup_expr='lte')
    min_sold_price = filters.NumberFilter(field_name="sold_price", lookup_expr='gte')
    max_sold_price = filters.NumberFilter(field_name="sold_price", lookup_expr='lte')
    
    # Date range filters
    list_date_from = filters.DateFilter(field_name="list_date", lookup_expr='gte')
    list_date_to = filters.DateFilter(field_name="list_date", lookup_expr='lte')
    sold_date_from = filters.DateFilter(field_name="sold_date", lookup_expr='gte')
    sold_date_to = filters.DateFilter(field_name="sold_date", lookup_expr='lte')
    
    # Bedroom and bathroom filters
    min_bedrooms = filters.NumberFilter(field_name="details__num_bedrooms", lookup_expr='gte')
    max_bedrooms = filters.NumberFilter(field_name="details__num_bedrooms", lookup_expr='lte')
    min_bathrooms = filters.NumberFilter(field_name="details__num_bathrooms_half", lookup_expr='gte')
    max_bathrooms = filters.NumberFilter(field_name="details__num_bathrooms_half", lookup_expr='lte')
    
    # Square footage filters
    min_sqft = filters.NumberFilter(field_name="details__sqft", lookup_expr='gte')
    max_sqft = filters.NumberFilter(field_name="details__sqft", lookup_expr='lte')
    
    # Year built filters
    year_built_from = filters.NumberFilter(field_name="details__year_built", lookup_expr='gte')
    year_built_to = filters.NumberFilter(field_name="details__year_built", lookup_expr='lte')
    
    # Days on market filters
    min_days_on_market = filters.NumberFilter(field_name="simple_days_on_market", lookup_expr='gte')
    max_days_on_market = filters.NumberFilter(field_name="simple_days_on_market", lookup_expr='lte')
    
    # Photo count filters
    min_photos = filters.NumberFilter(field_name="photo_count", lookup_expr='gte')
    max_photos = filters.NumberFilter(field_name="photo_count", lookup_expr='lte')
    
    # City and state filters (case insensitive)
    city = filters.CharFilter(field_name="address__city", lookup_expr='icontains')
    state = filters.CharFilter(field_name="address__state", lookup_expr='icontains')
    zip_code = filters.CharFilter(field_name="address__zip_code", lookup_expr='icontains')
    
    # Property type and status filters
    property_type = filters.CharFilter(field_name="details__property_type", lookup_expr='icontains')
    status = filters.CharFilter(field_name="status", lookup_expr='icontains')
    
    # Agent filters
    agent_first_name = filters.CharFilter(field_name="agents__first_name", lookup_expr='icontains')
    agent_last_name = filters.CharFilter(field_name="agents__last_name", lookup_expr='icontains')
    brokerage = filters.CharFilter(field_name="office__brokerage_name", lookup_expr='icontains')
    
    # MLS number filter
    mls_number = filters.CharFilter(field_name="mls_number", lookup_expr='icontains')
    
    # Has specific features
    has_air_conditioning = filters.BooleanFilter(field_name="details__air_conditioning", lookup_expr='isnull', exclude=True)
    has_garage = filters.BooleanFilter(field_name="details__garage", lookup_expr='isnull', exclude=True)
    has_pool = filters.BooleanFilter(field_name="details__swimming_pool")
    has_fireplace = filters.NumberFilter(field_name="details__num_fireplaces", lookup_expr='gte')
    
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
            'details__num_bedrooms': ['exact', 'gte', 'lte'],
            'details__num_bathrooms_half': ['exact', 'gte', 'lte'],
            'details__sqft': ['exact', 'gte', 'lte'],
            'details__year_built': ['exact', 'gte', 'lte'],
            'details__property_type': ['exact', 'icontains'],
            'agents__first_name': ['exact', 'icontains'],
            'agents__last_name': ['exact', 'icontains'],
            'office__brokerage_name': ['exact', 'icontains'],
        } 