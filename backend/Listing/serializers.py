from rest_framework import serializers
from core.models import Listing, Address, MapData, Office, Taxes, Timestamps, Commercial, Details, Lot, OpenHouse, Rooms, Agents, Images

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = '__all__'

class MapDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = MapData
        fields = '__all__'

class OfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Office
        fields = '__all__'

class TaxesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Taxes
        fields = '__all__'

class TimestampsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Timestamps
        fields = '__all__'

class CommercialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Commercial
        fields = '__all__'

class DetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Details
        fields = '__all__'

class LotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lot
        fields = '__all__'

class OpenHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = OpenHouse
        fields = '__all__'

class RoomsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rooms
        fields = '__all__'

class AgentsSerializer(serializers.ModelSerializer):
    office = OfficeSerializer(read_only=True)
    
    class Meta:
        model = Agents
        fields = '__all__'

class ImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Images
        fields = '__all__'

# Simple serializer for basic listing info
class ListingSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        fields = [
            'id', 'mls_number', 'status', 'property_class', 'type',
            'list_price', 'list_date', 'sold_price', 'sold_date',
            'photo_count', 'simple_days_on_market', 'standard_status'
        ]

class ListingSerializer(serializers.ModelSerializer):
    address = AddressSerializer(read_only=True)
    map_data = MapDataSerializer(read_only=True)
    office = OfficeSerializer(read_only=True)
    taxes = TaxesSerializer(read_only=True)
    timestamps = TimestampsSerializer(read_only=True)
    commercial = CommercialSerializer(read_only=True)
    details = DetailsSerializer(read_only=True)
    lot = LotSerializer(read_only=True)
    open_house = OpenHouseSerializer(read_only=True)
    rooms = RoomsSerializer(read_only=True)
    agents = AgentsSerializer(read_only=True)
    images = ImagesSerializer(many=True, read_only=True)
    
    class Meta:
        model = Listing
        fields = '__all__'

# Alternative detailed serializer with more control
class ListingDetailedSerializer(serializers.ModelSerializer):
    address = AddressSerializer(read_only=True)
    map_data = MapDataSerializer(read_only=True)
    office = OfficeSerializer(read_only=True)
    taxes = TaxesSerializer(read_only=True)
    timestamps = TimestampsSerializer(read_only=True)
    commercial = CommercialSerializer(read_only=True)
    details = DetailsSerializer(read_only=True)
    lot = LotSerializer(read_only=True)
    open_house = OpenHouseSerializer(read_only=True)
    rooms = RoomsSerializer(read_only=True)
    agents = AgentsSerializer(read_only=True)
    images = ImagesSerializer(many=True, read_only=True)
    
    class Meta:
        model = Listing
        fields = [
            'id', 'mls_number', 'resource', 'status', 'property_class', 'type',
            'list_price', 'list_date', 'last_status', 'sold_price', 'sold_date',
            'original_price', 'assignment', 'photo_count', 'occupancy', 'updated_on',
            'coop_compensation', 'board_id', 'simple_days_on_market', 'standard_status',
            'nearby_amenities', 'address', 'map_data', 'office', 'taxes', 'timestamps',
            'commercial', 'details', 'lot', 'open_house', 'rooms', 'agents', 'images'
        ]
        