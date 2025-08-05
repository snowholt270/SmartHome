from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg, Min, Max
from core.models import Listing
from .serializers import ListingSerializer, ListingDetailedSerializer, ListingSimpleSerializer
from .filters import ListingFilter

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
