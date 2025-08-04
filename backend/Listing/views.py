from rest_framework import viewsets, filters
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from core.models import Listing
from .serializers import ListingSerializer, ListingDetailedSerializer, ListingSimpleSerializer
from .filters import ListingFilter

class ListingViewSet(viewsets.ModelViewSet):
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
