from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg, Min, Max
from core.models import Listing, TransportCenter, Commercial_Center, EducationCenter, LeisureCenter, HealthcareCenter, Address, MapData
from .serializers import ListingSerializer, ListingDetailedSerializer, ListingSimpleSerializer
from .filters import ListingFilter
import math
from rest_framework import serializers
import django_filters

class ServicePagination(PageNumberPagination):
    """Custom pagination for services"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

class ServiceSerializer(serializers.Serializer):
    """Simple serializer for services to enable DRF interface"""
    id = serializers.IntegerField()
    name = serializers.CharField()
    service_type = serializers.CharField(required=False)
    transport_type = serializers.CharField(required=False)
    commercial_type = serializers.CharField(required=False)
    center_type = serializers.CharField(required=False)
    education_type = serializers.CharField(required=False)
    institution_level = serializers.CharField(required=False)
    leisure_type = serializers.CharField(required=False)
    facility_category = serializers.CharField(required=False)
    healthcare_type = serializers.CharField(required=False)
    service_category = serializers.CharField(required=False)
    address = serializers.DictField(required=False)
    coordinates = serializers.DictField(required=False)
    distance_km = serializers.FloatField(required=False)
    place_id = serializers.CharField(required=False)
    website = serializers.CharField(required=False)
    categories = serializers.CharField(required=False)
    operator = serializers.CharField(required=False)

class ServiceFilter(django_filters.FilterSet):
    """Custom filter for ServiceSearchViewSet"""
    neighborhood = django_filters.CharFilter(
        field_name='address__neighborhood',
        lookup_expr='icontains',
        label='Neighborhood'
    )
    street_name = django_filters.CharFilter(
        field_name='address__street_name',
        lookup_expr='icontains',
        label='Street Name'
    )
    city = django_filters.CharFilter(
        field_name='address__city',
        lookup_expr='icontains',
        label='City'
    )
    state = django_filters.CharFilter(
        field_name='address__state',
        lookup_expr='icontains',
        label='State'
    )
    zip_code = django_filters.CharFilter(
        field_name='address__zip_code',
        lookup_expr='icontains',
        label='Zip Code'
    )
    service_type = django_filters.CharFilter(
        field_name='transport_type',
        lookup_expr='icontains',
        label='Service Type'
    )
    name = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Name'
    )
    place_id = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Place ID'
    )
    website = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Website'
    )
    operator = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Operator'
    )
    latitude = django_filters.NumberFilter(
        field_name='map_data__latitude',
        lookup_expr='exact',
        label='Latitude'
    )
    longitude = django_filters.NumberFilter(
        field_name='map_data__longitude',
        lookup_expr='exact',
        label='Longitude'
    )
    radius_km = django_filters.NumberFilter(
        label='Radius (km)',
        help_text='Search radius in kilometers'
    )
    max_distance = django_filters.NumberFilter(
        label='Max Distance (km)',
        help_text='Maximum distance in kilometers'
    )
    
    class Meta:
        model = TransportCenter
        fields = []

class ListingViewSet(viewsets.ModelViewSet):
    """
    Enhanced Listing ViewSet with comprehensive filtering capabilities
    
    Supports filtering by:
    - Address: area, city, country, neighborhood, street_name, zip_code_prefix
    - Map Data: latitude/longitude radius search
    - Details: all property details fields
    - Price: min/max price range
    - Type: property type and class
    """
    serializer_class = ListingSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ListingFilter
    
    # Enhanced search fields
    search_fields = [
        'mls_number',
        'address__street_name',
        'address__city',
        'address__neighborhood',
        'address__major_intersection',
        'details__description',
        'details__property_type',
        'agents__first_name',
        'agents__last_name',
        'office__brokerage_name',
    ]
    
    # Ordering fields
    ordering_fields = [
        'list_price',
        'sold_price',
        'list_date',
        'sold_date',
        'photo_count',
        'simple_days_on_market',
        'updated_on',
        'address__city',
        'details__num_bedrooms',
        'details__sqft',
    ]
    
    # Default ordering
    ordering = ['-list_date']

    def get_queryset(self):
        return Listing.objects.select_related(
            'address',
            'map_data', 
            'office',
            'taxes',
            'timestamps',
            'commercial',
            'details',
            'lot',
            'open_house',
            'rooms',
            'agents',
            'agents__office'
        ).prefetch_related('images')

    def get_serializer_class(self):
        # Allow different serializers based on query parameters
        detail_level = self.request.query_params.get('detail', 'full')
        
        if detail_level == 'simple':
            return ListingSimpleSerializer
        elif detail_level == 'detailed':
            return ListingDetailedSerializer
        else:
            return ListingSerializer

    @action(detail=False, methods=['get'])
    def filter_summary(self, request):
        """
        Get summary statistics for current filtered results
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        summary = {
            'total_listings': queryset.count(),
            'price_stats': {
                'min_price': queryset.aggregate(Min('list_price'))['list_price__min'],
                'max_price': queryset.aggregate(Max('list_price'))['list_price__max'],
                'avg_price': queryset.aggregate(Avg('list_price'))['list_price__avg'],
            },
            'bedroom_stats': {
                'min_bedrooms': queryset.aggregate(Min('details__num_bedrooms'))['details__num_bedrooms__min'],
                'max_bedrooms': queryset.aggregate(Max('details__num_bedrooms'))['details__num_bedrooms__max'],
                'avg_bedrooms': queryset.aggregate(Avg('details__num_bedrooms'))['details__num_bedrooms__avg'],
            },
            'bathroom_stats': {
                'min_bathrooms': queryset.aggregate(Min('details__num_bathrooms_half'))['details__num_bathrooms_half__min'],
                'max_bathrooms': queryset.aggregate(Max('details__num_bathrooms_half'))['details__num_bathrooms_half__max'],
                'avg_bathrooms': queryset.aggregate(Avg('details__num_bathrooms_half'))['details__num_bathrooms_half__avg'],
            },
            'sqft_stats': {
                'min_sqft': queryset.aggregate(Min('details__sqft'))['details__sqft__min'],
                'max_sqft': queryset.aggregate(Max('details__sqft'))['details__sqft__max'],
                'avg_sqft': queryset.aggregate(Avg('details__sqft'))['details__sqft__avg'],
            },
            'cities': list(queryset.values_list('address__city', flat=True).distinct()),
            'property_types': list(queryset.values_list('details__property_type', flat=True).distinct()),
        }
        
        return Response(summary)

    @action(detail=False, methods=['get'])
    def nearby_search(self, request):
        """
        Search for listings near a specific location
        Required parameters: latitude, longitude, radius_km (optional, default 10)
        """
        latitude = request.query_params.get('latitude')
        longitude = request.query_params.get('longitude')
        radius_km = request.query_params.get('radius_km', 10)
        
        if not latitude or not longitude:
            return Response(
                {'error': 'latitude and longitude are required parameters'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            lat = float(latitude)
            lng = float(longitude)
            radius = float(radius_km)
        except ValueError:
            return Response(
                {'error': 'Invalid latitude, longitude, or radius values'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Use the filter method from ListingFilter
        filter_instance = ListingFilter(request.query_params, queryset=self.get_queryset())
        queryset = filter_instance.filter_by_location(filter_instance.qs, 'latitude', lat)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'radius_km': radius,
            'center': {'latitude': lat, 'longitude': lng},
            'results': serializer.data
        })

    @action(detail=False, methods=['get'])
    def price_range_search(self, request):
        """
        Search for listings within a specific price range
        Parameters: min_price, max_price
        """
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        
        if not min_price and not max_price:
            return Response(
                {'error': 'At least min_price or max_price is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset()
        
        if min_price:
            try:
                min_price = float(min_price)
                queryset = queryset.filter(list_price__gte=min_price)
            except ValueError:
                return Response(
                    {'error': 'Invalid min_price value'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        if max_price:
            try:
                max_price = float(max_price)
                queryset = queryset.filter(list_price__lte=max_price)
            except ValueError:
                return Response(
                    {'error': 'Invalid max_price value'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'price_range': {
                'min_price': min_price if min_price else None,
                'max_price': max_price if max_price else None
            },
            'results': serializer.data
        })

    @action(detail=False, methods=['get'])
    def address_search(self, request):
        """
        Search for listings by address criteria
        Parameters: city, state, zip_code_prefix, neighborhood, area, country
        """
        city = request.query_params.get('city')
        state = request.query_params.get('state')
        zip_code_prefix = request.query_params.get('zip_code_prefix')
        neighborhood = request.query_params.get('neighborhood')
        area = request.query_params.get('area')
        country = request.query_params.get('country')
        
        if not any([city, state, zip_code_prefix, neighborhood, area, country]):
            return Response(
                {'error': 'At least one address parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset()
        
        if city:
            queryset = queryset.filter(address__city__icontains=city)
        if state:
            queryset = queryset.filter(address__state__icontains=state)
        if zip_code_prefix:
            queryset = queryset.filter(address__zip_code__startswith=zip_code_prefix)
        if neighborhood:
            queryset = queryset.filter(address__neighborhood__icontains=neighborhood)
        if area:
            queryset = queryset.filter(address__area__icontains=area)
        if country:
            queryset = queryset.filter(address__country__icontains=country)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'filters_applied': {
                'city': city,
                'state': state,
                'zip_code_prefix': zip_code_prefix,
                'neighborhood': neighborhood,
                'area': area,
                'country': country
            },
            'results': serializer.data
        })

    @action(detail=False, methods=['get'])
    def property_details_search(self, request):
        """
        Search for listings by property details
        Parameters: property_type, min_bedrooms, max_bedrooms, min_bathrooms, max_bathrooms,
                   min_sqft, max_sqft, year_built_from, year_built_to, style, etc.
        """
        queryset = self.get_queryset()
        
        # Property type
        property_type = request.query_params.get('property_type')
        if property_type:
            queryset = queryset.filter(details__property_type__icontains=property_type)
        
        # Bedrooms
        min_bedrooms = request.query_params.get('min_bedrooms')
        max_bedrooms = request.query_params.get('max_bedrooms')
        if min_bedrooms:
            try:
                queryset = queryset.filter(details__num_bedrooms__gte=int(min_bedrooms))
            except ValueError:
                pass
        if max_bedrooms:
            try:
                queryset = queryset.filter(details__num_bedrooms__lte=int(max_bedrooms))
            except ValueError:
                pass
        
        # Bathrooms
        min_bathrooms = request.query_params.get('min_bathrooms')
        max_bathrooms = request.query_params.get('max_bathrooms')
        if min_bathrooms:
            try:
                queryset = queryset.filter(details__num_bathrooms_half__gte=int(min_bathrooms))
            except ValueError:
                pass
        if max_bathrooms:
            try:
                queryset = queryset.filter(details__num_bathrooms_half__lte=int(max_bathrooms))
            except ValueError:
                pass
        
        # Square footage
        min_sqft = request.query_params.get('min_sqft')
        max_sqft = request.query_params.get('max_sqft')
        if min_sqft:
            try:
                queryset = queryset.filter(details__sqft__gte=int(min_sqft))
            except ValueError:
                pass
        if max_sqft:
            try:
                queryset = queryset.filter(details__sqft__lte=int(max_sqft))
            except ValueError:
                pass
        
        # Year built
        year_built_from = request.query_params.get('year_built_from')
        year_built_to = request.query_params.get('year_built_to')
        if year_built_from:
            try:
                queryset = queryset.filter(details__year_built__gte=int(year_built_from))
            except ValueError:
                pass
        if year_built_to:
            try:
                queryset = queryset.filter(details__year_built__lte=int(year_built_to))
            except ValueError:
                pass
        
        # Style
        style = request.query_params.get('style')
        if style:
            queryset = queryset.filter(details__style__icontains=style)
        
        # Boolean features
        has_pool = request.query_params.get('has_pool')
        if has_pool is not None:
            queryset = queryset.filter(details__swimming_pool=has_pool.lower() == 'true')
        
        has_garage = request.query_params.get('has_garage')
        if has_garage is not None:
            if has_garage.lower() == 'true':
                queryset = queryset.filter(details__garage__isnull=False).exclude(details__garage='')
            else:
                queryset = queryset.filter(Q(details__garage__isnull=True) | Q(details__garage=''))
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'filters_applied': request.query_params.dict(),
            'results': serializer.data
        })

    @action(detail=False, methods=['get'])
    def search_examples(self, request):
        """
        Provide example search queries for the API
        """
        examples = {
            'price_range': {
                'description': 'Search for listings within a price range',
                'url': '/listing/listings/?min_price=200000&max_price=500000',
                'parameters': {
                    'min_price': 'Minimum price (number)',
                    'max_price': 'Maximum price (number)'
                }
            },
            'location_search': {
                'description': 'Search for listings near a specific location',
                'url': '/listing/listings/nearby_search/?latitude=40.7128&longitude=-74.0060&radius_km=10',
                'parameters': {
                    'latitude': 'Latitude coordinate (number)',
                    'longitude': 'Longitude coordinate (number)',
                    'radius_km': 'Search radius in kilometers (number, default 10)'
                }
            },
            'address_search': {
                'description': 'Search by address criteria',
                'url': '/listing/listings/address_search/?city=New York&state=NY&zip_code_prefix=100',
                'parameters': {
                    'city': 'City name (string)',
                    'state': 'State name (string)',
                    'zip_code_prefix': 'First 2-3 digits of zip code (string)',
                    'neighborhood': 'Neighborhood name (string)',
                    'area': 'Area name (string)',
                    'country': 'Country name (string)'
                }
            },
            'property_details': {
                'description': 'Search by property details',
                'url': '/listing/listings/property_details_search/?min_bedrooms=3&max_bedrooms=5&min_bathrooms=2&property_type=House',
                'parameters': {
                    'property_type': 'Type of property (string)',
                    'min_bedrooms': 'Minimum bedrooms (number)',
                    'max_bedrooms': 'Maximum bedrooms (number)',
                    'min_bathrooms': 'Minimum bathrooms (number)',
                    'max_bathrooms': 'Maximum bathrooms (number)',
                    'min_sqft': 'Minimum square footage (number)',
                    'max_sqft': 'Maximum square footage (number)',
                    'year_built_from': 'Year built from (number)',
                    'year_built_to': 'Year built to (number)',
                    'style': 'Property style (string)',
                    'has_pool': 'Has swimming pool (true/false)',
                    'has_garage': 'Has garage (true/false)'
                }
            },
            'combined_search': {
                'description': 'Combine multiple filters',
                'url': '/listing/listings/?city=New York&min_price=300000&max_price=800000&min_bedrooms=2&property_type=Apartment',
                'parameters': 'All filters can be combined in a single request'
            }
        }
        
        return Response(examples)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=201)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=204)

class ServiceSearchViewSet(viewsets.ViewSet):
    """
    Service Search ViewSet for finding nearby services
    
    All parameters are optional filters:
    - Neighborhood name (filter by neighborhood)
    - Street name (filter by street)
    - Map coordinates (filter by radius from point)
    - Service type filtering
    - Distance-based filtering
    - Address-based filtering
    """
    
    # Simple filter backend setup to enable the filter interface
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ServiceFilter
    serializer_class = ServiceSerializer
    pagination_class = ServicePagination
    
    # Define search and ordering fields
    search_fields = ['name', 'transport_type', 'commercial_type', 'education_type', 'leisure_type', 'healthcare_type']
    ordering_fields = ['name', 'id']
    ordering = ['name']
    
    def get_queryset(self):
        """Return a queryset for filtering - this enables the filter interface"""
        # Return a combined queryset of all service types for filtering purposes
        # The actual filtering logic is handled in the list method
        return TransportCenter.objects.all().select_related('address', 'map_data')
    
    def filter_queryset(self, queryset):
        """Filter the queryset - this enables the filter interface"""
        # Apply filters from the request
        for backend in self.filter_backends:
            queryset = backend().filter_queryset(self.request, queryset, self)
        return queryset
    
    def get_paginator(self):
        """Get the paginator instance"""
        if not hasattr(self, '_paginator'):
            if self.pagination_class:
                self._paginator = self.pagination_class()
            else:
                self._paginator = None
        return self._paginator
    
    @property
    def paginator(self):
        """Get the paginator instance"""
        return self.get_paginator()
    
    def list(self, request):
        """
        Filter services based on optional parameters
        No input required - all parameters are filters
        """
        # Get filter parameters
        neighborhood = request.query_params.get('neighborhood', '').strip()
        street_name = request.query_params.get('street_name', '').strip()
        latitude = request.query_params.get('latitude')
        longitude = request.query_params.get('longitude')
        radius_km = float(request.query_params.get('radius_km', 5.0)) if request.query_params.get('radius_km') else None
        service_type = request.query_params.get('service_type', '').strip()
        max_distance = request.query_params.get('max_distance')
        city = request.query_params.get('city', '').strip()
        state = request.query_params.get('state', '').strip()
        zip_code = request.query_params.get('zip_code', '').strip()
        
        # Initialize results
        services = {
            'transport_centers': [],
            'commercial_centers': [],
            'education_centers': [],
            'leisure_centers': [],
            'healthcare_centers': []
        }
        
        # If no filters specified, return all services
        if not any([neighborhood, street_name, latitude, longitude, city, state, zip_code, service_type]):
            # Return all services without any filtering
            services['transport_centers'] = self._get_all_transport_centers()
            services['commercial_centers'] = self._get_all_commercial_centers()
            services['education_centers'] = self._get_all_education_centers()
            services['leisure_centers'] = self._get_all_leisure_centers()
            services['healthcare_centers'] = self._get_all_healthcare_centers()
        else:
            # Apply filters based on what's provided
            
            # Filter by address criteria (neighborhood, street, city, state, zip)
            if any([neighborhood, street_name, city, state, zip_code]):
                address_filters = Q()
                if neighborhood:
                    address_filters |= Q(neighborhood__icontains=neighborhood)
                if street_name:
                    address_filters |= Q(street_name__icontains=street_name)
                if city:
                    address_filters &= Q(city__icontains=city)
                if state:
                    address_filters &= Q(state__icontains=state)
                if zip_code:
                    address_filters &= Q(zip_code__icontains=zip_code)
                
                # Get addresses matching the criteria
                matching_addresses = Address.objects.filter(address_filters)
                address_ids = list(matching_addresses.values_list('id', flat=True))
                
                # Search for services at these addresses
                services['transport_centers'] = self._get_transport_centers_by_addresses(address_ids, service_type)
                services['commercial_centers'] = self._get_commercial_centers_by_addresses(address_ids, service_type)
                services['education_centers'] = self._get_education_centers_by_addresses(address_ids, service_type)
                services['leisure_centers'] = self._get_leisure_centers_by_addresses(address_ids, service_type)
                services['healthcare_centers'] = self._get_healthcare_centers_by_addresses(address_ids, service_type)
            
            # Filter by coordinates (radius search)
            if latitude and longitude:
                try:
                    lat = float(latitude)
                    lon = float(longitude)
                    radius = radius_km if radius_km else 5.0
                    
                    # Get services within radius
                    services['transport_centers'].extend(self._get_services_by_coordinates(TransportCenter, lat, lon, radius, service_type))
                    services['commercial_centers'].extend(self._get_services_by_coordinates(Commercial_Center, lat, lon, radius, service_type))
                    services['education_centers'].extend(self._get_services_by_coordinates(EducationCenter, lat, lon, radius, service_type))
                    services['leisure_centers'].extend(self._get_services_by_coordinates(LeisureCenter, lat, lon, radius, service_type))
                    services['healthcare_centers'].extend(self._get_services_by_coordinates(HealthcareCenter, lat, lon, radius, service_type))
                    
                except ValueError:
                    return Response({
                        'error': 'Invalid latitude or longitude values'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            # If only service_type filter is provided (no location filters)
            elif service_type and not any([neighborhood, street_name, latitude, longitude, city, state, zip_code]):
                services['transport_centers'] = self._get_transport_centers_by_service_type(service_type)
                services['commercial_centers'] = self._get_commercial_centers_by_service_type(service_type)
                services['education_centers'] = self._get_education_centers_by_service_type(service_type)
                services['leisure_centers'] = self._get_leisure_centers_by_service_type(service_type)
                services['healthcare_centers'] = self._get_healthcare_centers_by_service_type(service_type)
            
            # Remove duplicates if both address and coordinate filters were used
            if any([neighborhood, street_name, city, state, zip_code]) and (latitude and longitude):
                for service_type_key in services:
                    seen_ids = set()
                    unique_services = []
                    for service in services[service_type_key]:
                        if service.get('place_id') not in seen_ids:
                            seen_ids.add(service.get('place_id'))
                            unique_services.append(service)
                    services[service_type_key] = unique_services
        
        # Apply distance filtering if max_distance is specified and coordinates were used
        if max_distance and (latitude and longitude):
            try:
                max_dist = float(max_distance)
                for service_type_key in services:
                    services[service_type_key] = [
                        service for service in services[service_type_key]
                        if service.get('distance_km', 0) <= max_dist
                    ]
            except ValueError:
                return Response({
                    'error': 'Invalid max_distance value'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Add summary statistics
        summary = {
            'total_services': sum(len(services[service_type_key]) for service_type_key in services),
            'transport_centers_count': len(services['transport_centers']),
            'commercial_centers_count': len(services['commercial_centers']),
            'education_centers_count': len(services['education_centers']),
            'leisure_centers_count': len(services['leisure_centers']),
            'healthcare_centers_count': len(services['healthcare_centers']),
            'filters_applied': {
                'neighborhood': neighborhood,
                'street_name': street_name,
                'latitude': latitude,
                'longitude': longitude,
                'radius_km': radius_km,
                'service_type': service_type,
                'max_distance': max_distance,
                'city': city,
                'state': state,
                'zip_code': zip_code
            }
        }
        
        # Prepare response data
        response_data = {
            'summary': summary,
            'services': services
        }
        
        # Handle pagination if enabled
        if self.paginator:
            # Convert services to a flat list for pagination
            all_services = []
            for service_type, service_list in services.items():
                for service in service_list:
                    # Add service category for identification
                    service['service_category'] = service_type.replace('_', ' ').title()
                    all_services.append(service)
            
            # Paginate the results
            page = self.paginate_queryset(all_services)
            if page is not None:
                # Serialize the paginated data
                serializer = self.get_serializer(page, many=True)
                # Add summary to paginated response
                paginated_response = self.get_paginated_response(serializer.data)
                paginated_response.data['summary'] = summary
                return paginated_response
        
        return Response(response_data)
    
    def get_paginated_response(self, data):
        """Return paginated response"""
        return self.paginator.get_paginated_response(data)
    
    def get_serializer(self, *args, **kwargs):
        """Get the serializer instance"""
        return self.serializer_class(*args, **kwargs)
    
    def get_serializer_context(self):
        """Get the serializer context"""
        return {
            'request': self.request,
            'format': self.format_kwarg,
            'view': self
        }
    
    def paginate_queryset(self, queryset):
        """Paginate the queryset"""
        if self.paginator:
            return self.paginator.paginate_queryset(queryset, self.request, view=self)
        return None
    
    def _get_all_transport_centers(self):
        """Get all transport centers without filtering"""
        centers = TransportCenter.objects.all().select_related('address', 'map_data')
        return [self._format_transport_center(center) for center in centers]
    
    def _get_all_commercial_centers(self):
        """Get all commercial centers without filtering"""
        centers = Commercial_Center.objects.all().select_related('address', 'map_data')
        return [self._format_commercial_center(center) for center in centers]
    
    def _get_all_education_centers(self):
        """Get all education centers without filtering"""
        centers = EducationCenter.objects.all().select_related('address', 'map_data')
        return [self._format_education_center(center) for center in centers]
    
    def _get_all_leisure_centers(self):
        """Get all leisure centers without filtering"""
        centers = LeisureCenter.objects.all().select_related('address', 'map_data')
        return [self._format_leisure_center(center) for center in centers]
    
    def _get_all_healthcare_centers(self):
        """Get all healthcare centers without filtering"""
        centers = HealthcareCenter.objects.all().select_related('address', 'map_data')
        return [self._format_healthcare_center(center) for center in centers]
    
    def _get_transport_centers_by_service_type(self, service_type_filter):
        """Get transport centers filtered only by service type"""
        centers = TransportCenter.objects.filter(
            transport_type__icontains=service_type_filter
        ).select_related('address', 'map_data')
        return [self._format_transport_center(center) for center in centers]
    
    def _get_commercial_centers_by_service_type(self, service_type_filter):
        """Get commercial centers filtered only by service type"""
        centers = Commercial_Center.objects.filter(
            Q(commercial_type__icontains=service_type_filter) |
            Q(center_type__icontains=service_type_filter)
        ).select_related('address', 'map_data')
        return [self._format_commercial_center(center) for center in centers]
    
    def _get_education_centers_by_service_type(self, service_type_filter):
        """Get education centers filtered only by service type"""
        centers = EducationCenter.objects.filter(
            Q(education_type__icontains=service_type_filter) |
            Q(institution_level__icontains=service_type_filter)
        ).select_related('address', 'map_data')
        return [self._format_education_center(center) for center in centers]
    
    def _get_leisure_centers_by_service_type(self, service_type_filter):
        """Get leisure centers filtered only by service type"""
        centers = LeisureCenter.objects.filter(
            Q(leisure_type__icontains=service_type_filter) |
            Q(facility_category__icontains=service_type_filter)
        ).select_related('address', 'map_data')
        return [self._format_leisure_center(center) for center in centers]
    
    def _get_healthcare_centers_by_service_type(self, service_type_filter):
        """Get healthcare centers filtered only by service type"""
        centers = HealthcareCenter.objects.filter(
            Q(healthcare_type__icontains=service_type_filter) |
            Q(facility_category__icontains=service_type_filter)
        ).select_related('address', 'map_data')
        return [self._format_healthcare_center(center) for center in centers]
    
    def _get_transport_centers_by_addresses(self, address_ids, service_type_filter=''):
        """Get transport centers by address IDs with optional service type filtering"""
        if not address_ids:
            return []
        
        centers = TransportCenter.objects.filter(
            address_id__in=address_ids
        ).select_related('address', 'map_data')
        
        # Apply service type filter if specified
        if service_type_filter:
            centers = centers.filter(transport_type__icontains=service_type_filter)
        
        return [{
            'id': center.id,
            'name': center.name,
            'transport_type': center.transport_type,
            'stop_ref': center.stop_ref,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'network': center.network,
            'route_ref': center.route_ref,
            'amenities': {
                'has_bench': center.has_bench,
                'has_shelter': center.has_shelter,
                'has_lighting': center.has_lighting,
                'has_bin': center.has_bin,
                'has_tactile_paving': center.has_tactile_paving,
                'has_departures_board': center.has_departures_board,
            },
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        } for center in centers]
    
    def _get_commercial_centers_by_addresses(self, address_ids, service_type_filter=''):
        """Get commercial centers by address IDs with optional service type filtering"""
        if not address_ids:
            return []
        
        centers = Commercial_Center.objects.filter(
            address_id__in=address_ids
        ).select_related('address', 'map_data')
        
        # Apply service type filter if specified
        if service_type_filter:
            centers = centers.filter(
                Q(commercial_type__icontains=service_type_filter) |
                Q(center_type__icontains=service_type_filter)
            )
        
        return [{
            'id': center.id,
            'name': center.name,
            'commercial_type': center.commercial_type,
            'center_type': center.center_type,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'opening_hours': center.opening_hours,
            'contact_phone': center.contact_phone,
            'brand': center.brand,
            'operator': center.operator,
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        } for center in centers]
    
    def _get_education_centers_by_addresses(self, address_ids, service_type_filter=''):
        """Get education centers by address IDs with optional service type filtering"""
        if not address_ids:
            return []
        
        centers = EducationCenter.objects.filter(
            address_id__in=address_ids
        ).select_related('address', 'map_data')
        
        # Apply service type filter if specified
        if service_type_filter:
            centers = centers.filter(
                Q(education_type__icontains=service_type_filter) |
                Q(institution_level__icontains=service_type_filter)
            )
        
        return [{
            'id': center.id,
            'name': center.name,
            'education_type': center.education_type,
            'institution_level': center.institution_level,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'facilities': center.facilities,
            'academic_focus': center.academic_focus,
            'student_capacity': center.student_capacity,
            'year_established': center.year_established,
            'contact_phone': center.contact_phone,
            'contact_email': center.contact_email,
            'opening_hours': center.opening_hours,
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        } for center in centers]
    
    def _get_leisure_centers_by_addresses(self, address_ids, service_type_filter=''):
        """Get leisure centers by address IDs with optional service type filtering"""
        if not address_ids:
            return []
        
        centers = LeisureCenter.objects.filter(
            address_id__in=address_ids
        ).select_related('address', 'map_data')
        
        # Apply service type filter if specified
        if service_type_filter:
            centers = centers.filter(
                Q(leisure_type__icontains=service_type_filter) |
                Q(facility_category__icontains=service_type_filter)
            )
        
        return [{
            'id': center.id,
            'name': center.name,
            'leisure_type': center.leisure_type,
            'facility_category': center.facility_category,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'facilities': center.facilities,
            'activities': center.activities,
            'age_groups': center.age_groups,
            'accessibility_features': center.accessibility_features,
            'contact_phone': center.contact_phone,
            'contact_email': center.contact_email,
            'opening_hours': center.opening_hours,
            'seasonal_availability': center.seasonal_availability,
            'size_acres': center.size_acres,
            'amenities': {
                'has_parking': center.has_parking,
                'has_restrooms': center.has_restrooms,
                'has_lighting': center.has_lighting,
            },
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        } for center in centers]
    
    def _get_healthcare_centers_by_addresses(self, address_ids, service_type_filter=''):
        """Get healthcare centers by address IDs with optional service type filtering"""
        if not address_ids:
            return []
        
        centers = HealthcareCenter.objects.filter(
            address_id__in=address_ids
        ).select_related('address', 'map_data')
        
        # Apply service type filter if specified
        if service_type_filter:
            centers = centers.filter(
                Q(healthcare_type__icontains=service_type_filter) |
                Q(facility_category__icontains=service_type_filter)
            )
        
        return [{
            'id': center.id,
            'name': center.name,
            'healthcare_type': center.healthcare_type,
            'facility_category': center.facility_category,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'facilities': center.facilities,
            'services': center.services,
            'specialties': center.specialties,
            'insurance_accepted': center.insurance_accepted,
            'contact_phone': center.contact_phone,
            'contact_email': center.contact_email,
            'opening_hours': center.opening_hours,
            'emergency_services': center.emergency_services,
            'appointment_required': center.appointment_required,
            'staff': {
                'doctor_count': center.doctor_count,
                'nurse_count': center.nurse_count,
                'patient_capacity': center.patient_capacity,
            },
            'accreditation': center.accreditation,
            'license_number': center.license_number,
            'amenities': {
                'has_parking': center.has_parking,
                'has_restrooms': center.has_restrooms,
                'has_wheelchair_access': center.has_wheelchair_access,
                'has_ambulance_access': center.has_ambulance_access,
            },
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        } for center in centers]
    
    def _get_services_by_coordinates(self, model_class, lat, lon, radius_km, service_type_filter=''):
        """Get services within radius of coordinates with optional service type filtering"""
        services = []
        
        # Get all services with map data
        all_services = model_class.objects.filter(
            map_data__isnull=False
        ).select_related('address', 'map_data')
        
        # Apply service type filter if specified
        if service_type_filter:
            if model_class == TransportCenter:
                all_services = all_services.filter(transport_type__icontains=service_type_filter)
            elif model_class == Commercial_Center:
                all_services = all_services.filter(
                    Q(commercial_type__icontains=service_type_filter) |
                    Q(center_type__icontains=service_type_filter)
                )
            elif model_class == EducationCenter:
                all_services = all_services.filter(
                    Q(education_type__icontains=service_type_filter) |
                    Q(institution_level__icontains=service_type_filter)
                )
            elif model_class == LeisureCenter:
                all_services = all_services.filter(
                    Q(leisure_type__icontains=service_type_filter) |
                    Q(facility_category__icontains=service_type_filter)
                )
            elif model_class == HealthcareCenter:
                all_services = all_services.filter(
                    Q(healthcare_type__icontains=service_type_filter) |
                    Q(facility_category__icontains=service_type_filter)
                )
        
        for service in all_services:
            if service.map_data and service.map_data.latitude and service.map_data.longitude:
                distance = self._calculate_distance(
                    lat, lon, 
                    service.map_data.latitude, 
                    service.map_data.longitude
                )
                
                if distance <= radius_km:
                    # Format service data based on model type
                    if model_class == TransportCenter:
                        service_data = self._format_transport_center(service)
                    elif model_class == Commercial_Center:
                        service_data = self._format_commercial_center(service)
                    elif model_class == EducationCenter:
                        service_data = self._format_education_center(service)
                    elif model_class == LeisureCenter:
                        service_data = self._format_leisure_center(service)
                    elif model_class == HealthcareCenter:
                        service_data = self._format_healthcare_center(service)
                    else:
                        continue
                    
                    service_data['distance_km'] = round(distance, 2)
                    services.append(service_data)
        
        return services
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates using Haversine formula"""
        R = 6371  # Earth's radius in kilometers
        
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def _format_address(self, address):
        """Format address object"""
        if not address:
            return None
        
        return {
            'street_number': address.street_number,
            'street_name': address.street_name,
            'street_suffix': address.street_suffix,
            'street_direction': address.street_direction,
            'unit_number': address.unit_number,
            'neighborhood': address.neighborhood,
            'district': address.district,
            'city': address.city,
            'state': address.state,
            'zip_code': address.zip_code,
            'country': address.country,
            'area': address.area,
            'major_intersection': address.major_intersection,
        }
    
    def _format_coordinates(self, map_data):
        """Format coordinates object"""
        if not map_data:
            return None
        
        return {
            'latitude': map_data.latitude,
            'longitude': map_data.longitude,
            'point': map_data.point,
            'place_id': map_data.place_id,
        }
    
    def _format_transport_center(self, center):
        """Format transport center for coordinate search"""
        return {
            'id': center.id,
            'name': center.name,
            'transport_type': center.transport_type,
            'stop_ref': center.stop_ref,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'network': center.network,
            'route_ref': center.route_ref,
            'amenities': {
                'has_bench': center.has_bench,
                'has_shelter': center.has_shelter,
                'has_lighting': center.has_lighting,
                'has_bin': center.has_bin,
                'has_tactile_paving': center.has_tactile_paving,
                'has_departures_board': center.has_departures_board,
            },
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        }
    
    def _format_commercial_center(self, center):
        """Format commercial center for coordinate search"""
        return {
            'id': center.id,
            'name': center.name,
            'commercial_type': center.commercial_type,
            'center_type': center.center_type,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'opening_hours': center.opening_hours,
            'contact_phone': center.contact_phone,
            'brand': center.brand,
            'operator': center.operator,
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        }
    
    def _format_education_center(self, center):
        """Format education center for coordinate search"""
        return {
            'id': center.id,
            'name': center.name,
            'education_type': center.education_type,
            'institution_level': center.institution_level,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'facilities': center.facilities,
            'academic_focus': center.academic_focus,
            'student_capacity': center.student_capacity,
            'year_established': center.year_established,
            'contact_phone': center.contact_phone,
            'contact_email': center.contact_email,
            'opening_hours': center.opening_hours,
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        }
    
    def _format_leisure_center(self, center):
        """Format leisure center for coordinate search"""
        return {
            'id': center.id,
            'name': center.name,
            'leisure_type': center.leisure_type,
            'facility_category': center.facility_category,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'facilities': center.facilities,
            'activities': center.activities,
            'age_groups': center.age_groups,
            'accessibility_features': center.accessibility_features,
            'contact_phone': center.contact_phone,
            'contact_email': center.contact_email,
            'opening_hours': center.opening_hours,
            'seasonal_availability': center.seasonal_availability,
            'size_acres': center.size_acres,
            'amenities': {
                'has_parking': center.has_parking,
                'has_restrooms': center.has_restrooms,
                'has_lighting': center.has_lighting,
            },
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        }
    
    def _format_healthcare_center(self, center):
        """Format healthcare center for coordinate search"""
        return {
            'id': center.id,
            'name': center.name,
            'healthcare_type': center.healthcare_type,
            'facility_category': center.facility_category,
            'place_id': center.place_id,
            'website': center.website,
            'categories': center.categories,
            'operator': center.operator,
            'facilities': center.facilities,
            'services': center.services,
            'specialties': center.specialties,
            'insurance_accepted': center.insurance_accepted,
            'contact_phone': center.contact_phone,
            'contact_email': center.contact_email,
            'opening_hours': center.opening_hours,
            'emergency_services': center.emergency_services,
            'appointment_required': center.appointment_required,
            'staff': {
                'doctor_count': center.doctor_count,
                'nurse_count': center.nurse_count,
                'patient_capacity': center.patient_capacity,
            },
            'accreditation': center.accreditation,
            'license_number': center.license_number,
            'amenities': {
                'has_parking': center.has_parking,
                'has_restrooms': center.has_restrooms,
                'has_wheelchair_access': center.has_wheelchair_access,
                'has_ambulance_access': center.has_ambulance_access,
            },
            'address': self._format_address(center.address),
            'coordinates': self._format_coordinates(center.map_data)
        }
