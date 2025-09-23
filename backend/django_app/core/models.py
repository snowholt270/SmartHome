# from backend.externapitest.placeapitest import place_id
from django.db import models

# Create your models here.
class Commercial(models.Model):
    amps = models.CharField(max_length=50,null=True, blank=True)
    area_influences = models.JSONField(null=True, blank=True)
    bay_size = models.JSONField(null=True, blank=True)
    expenses = models.JSONField(null=True, blank=True)
    business_type = models.CharField(max_length=200, null=True, blank=True)
    ceiling_height_inches = models.CharField(max_length=50, null=True, blank=True)
    ceiling_height_feet = models.CharField(max_length=50, null=True, blank=True)
    freestanding = models.CharField(max_length=10, null=True, blank=True)
    industrial_area_code = models.CharField(max_length=50, null=True, blank=True)
    lot_code = models.CharField(max_length=50, null=True, blank=True)
    list_price_code = models.CharField(max_length=50, null=True, blank=True)
    min_lease_term_months = models.CharField(max_length=50, null=True, blank=True)
    retail_area = models.CharField(max_length=50, null=True, blank=True)
    retail_area_code = models.CharField(max_length=50, null=True, blank=True)
    shipping_doors = models.JSONField(null=True, blank=True)
    max_lease_term_months = models.CharField(max_length=50, null=True, blank=True)
    total_area_code = models.CharField(max_length=50, null=True, blank=True)
    tax_type = models.CharField(max_length=50, null=True, blank=True)
    utilities = models.CharField(max_length=50, null=True, blank=True)
    seller_property_info_statement = models.CharField(max_length=10, null=True, blank=True)
    water = models.CharField(max_length=50, null=True, blank=True)
    zoning = models.CharField(max_length=50, null=True, blank=True)



class Address(models.Model):
    area = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    district = models.CharField(max_length=100, null=True, blank=True)
    major_intersection = models.CharField(max_length=200, null=True, blank=True)
    neighborhood = models.CharField(max_length=200, null=True, blank=True)
    street_direction = models.CharField(max_length=10, null=True, blank=True)
    street_name = models.CharField(max_length=100, null=True, blank=True)
    street_number = models.CharField(max_length=10, null=True, blank=True)
    street_suffix = models.CharField(max_length=10, null=True, blank=True)
    unit_number = models.CharField(max_length=20, null=True, blank=True)
    zip_code = models.CharField(max_length=20, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    community_code = models.CharField(max_length=50, null=True, blank=True)
    street_direction_prefix = models.CharField(max_length=10, null=True, blank=True)
    address_key = models.CharField(max_length=200, null=True, blank=True)


class MapData(models.Model):
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    point = models.CharField(max_length=200, null=True, blank=True)
    place_id = models.CharField(max_length=200, null=True, blank=True)
    
    def __str__(self):
        return f"MapData: {self.latitude}, {self.longitude}"


class Office(models.Model):
    brokerage_name = models.CharField(max_length=200, null=True, blank=True)


class Taxes(models.Model):
    annual_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    assessment_year = models.IntegerField(null=True, blank=True)


class Timestamps(models.Model):
    idx_updated = models.DateTimeField(null=True, blank=True)
    listing_updated = models.DateTimeField(null=True, blank=True)
    photos_updated = models.DateTimeField(null=True, blank=True)
    conditional_expiry_date = models.DateTimeField(null=True, blank=True)
    terminated_date = models.DateTimeField(null=True, blank=True)
    suspended_date = models.DateTimeField(null=True, blank=True)
    listing_entry_date = models.DateTimeField()
    closed_date = models.DateTimeField(null=True, blank=True)
    unavailable_date = models.DateTimeField(null=True, blank=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    extension_entry_date = models.DateTimeField(null=True, blank=True)
    possession_date = models.CharField(max_length=100, null=True, blank=True)
    repliers_updated_on = models.CharField(max_length=100, null=True, blank=True)


class Permissions(models.Model):
    display_address_on_internet = models.BooleanField(default=True)
    display_public = models.BooleanField(default=True)
    display_internet_entire_listing = models.BooleanField(default=True)

    def __str__(self):
        return f"Permissions: Address on Internet={self.display_address_on_internet}"



    
class Details(models.Model):
    air_conditioning = models.CharField(max_length=10, null=True, blank=True)
    basement1 = models.CharField(max_length=50, null=True, blank=True)
    basement2 = models.CharField(max_length=50, null=True, blank=True)
    central_vac = models.CharField(max_length=10, null=True, blank=True)
    den = models.CharField(max_length=10, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    garage = models.CharField(max_length=50, null=True, blank=True)
    heating = models.CharField(max_length=100, null=True, blank=True)
    num_bathrooms = models.IntegerField(null=True, blank=True)
    property_type = models.CharField(max_length=100, null=True, blank=True)
    sqft = models.CharField(max_length=50, null=True, blank=True)
    style = models.CharField(max_length=50, null=True, blank=True)
    year_built = models.CharField(max_length=50, null=True, blank=True)
    zoning = models.CharField(max_length=50, null=True, blank=True)
    water_source = models.CharField(max_length=50, null=True, blank=True)
    bathrooms = models.JSONField(null=True, blank=True)  # list of bathrooms
    elevator = models.BooleanField(null=True, blank=True)
    exterior_construction1 = models.CharField(max_length=100, null=True, blank=True)
    exterior_construction2 = models.CharField(max_length=100, null=True, blank=True)    
    extras = models.JSONField(null=True, blank=True)  # list of extra features
    furnished = models.BooleanField(null=True, blank=True)
    numbath_rooms_Plus = models.IntegerField(null=True, blank=True)
    num_bedrooms = models.IntegerField(null=True, blank=True)
    num_bedrooms_plus = models.IntegerField(null=True, blank=True)
    num_fireplaces = models.IntegerField(null=True, blank=True)
    num_arage_spaces = models.IntegerField(null=True, blank=True)
    num_parking_spaces = models.IntegerField(null=True, blank=True)
    num_rooms = models.IntegerField(null=True, blank=True)
    num_rooms_plus = models.IntegerField(null=True, blank=True)
    patio = models.CharField(max_length=50, null=True, blank=True)
    swimming_pool = models.BooleanField(null=True, blank=True)
    virtual_tourUrl = models.CharField(max_length=500, null=True, blank=True)
    land_access_type = models.CharField(max_length=50, null=True, blank=True)
    # land_sewer_type = models.CharField(max_length=100, null=True, blank=True)
    view_type = models.CharField(max_length=50, null=True, blank=True)
    zoning_description = models.CharField(max_length=200, null=True, blank=True)
    analytics_clicks = models.IntegerField(default=0)
    more_information_link = models.CharField(max_length=500, null=True, blank=True)
    alternate_URL_ideo_link = models.CharField(max_length=500, null=True, blank=True)
    flooring_type = models.JSONField(null=True, blank=True)
    foundation_type = models.CharField(max_length=100, null=True, blank=True)
    landscape_features = models.JSONField(null=True, blank=True)  # list of landscape features
    fire_protection = models.JSONField(null=True, blank=True)
    roof_materials = models.JSONField(null=True, blank=True)
    farm_type = models.CharField(max_length=100, null=True, blank=True)
    zoning_type = models.CharField(max_length=100, null=True, blank=True)
    business_type = models.CharField(max_length=100, null=True, blank=True)
    business_sub_type = models.CharField(max_length=100, null=True, blank=True)
    land_disposition = models.CharField(max_length=100, null=True, blank=True)
    storage_type = models.CharField(max_length=100, null=True, blank=True)
    construction_style_splitLevel = models.CharField(max_length=100, null=True, blank=True)
    construction_status = models.CharField(max_length=100, null=True, blank=True)
    loading_type = models.CharField(max_length=100, null=True, blank=True)
    ceiling_type = models.CharField(max_length=100, null=True, blank=True)
    live_streamEventURL = models.CharField(max_length=500, null=True, blank=True)
    energuide_rating = models.CharField(max_length=50, null=True, blank=True)
    amperage = models.CharField(max_length=50, null=True, blank=True)
    sewer_type = models.CharField(max_length=100, null=True, blank=True)
    family_room = models.BooleanField(null=True, blank=True)
    driveway = models.CharField(max_length=50, null=True, blank=True)
    lease_terms = models.CharField(max_length=100, null=True, blank=True)
    central_airConditioning = models.BooleanField(null=True, blank=True)
    certification_level = models.CharField(max_length=100, null=True, blank=True)
    energy_certification = models.CharField(max_length=100, null=True, blank=True)
    park_costMonthly = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    common_elements_included = models.BooleanField(null=True, blank=True)
    green_property_information_statement = models.CharField(max_length=100, null=True, blank=True)
    handicapped_equipped = models.BooleanField(null=True, blank=True)
    laundry_level = models.CharField(max_length=50, null=True, blank=True)
    numkitchens = models.IntegerField(null=True, blank=True)
    num_kitchens_plus = models.IntegerField(null=True, blank=True)
    sqft_range = models.CharField(max_length=50, null=True, blank=True)
    num_driveway_spaces = models.IntegerField(null=True, blank=True)
    HOAFee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    HOAFee2 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    HOAFee3 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    water_front = models.BooleanField(null=True, blank=True)
    num_bathrooms_half = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"Details: {self.property_type}, {self.sqft} sqft"


class Lot(models.Model):
    acres = models.CharField(max_length=50, null=True, blank=True)
    depth = models.CharField(max_length=50, null=True, blank=True)
    legal_description = models.TextField(null=True, blank=True)
    measurement = models.CharField(max_length=50, null=True, blank=True)
    width = models.CharField(max_length=50, null=True, blank=True)
    size = models.CharField(max_length=50, null=True, blank=True)
    source = models.CharField(max_length=100, null=True, blank=True)
    irregular = models.BooleanField(default=False)
    dimensions_source = models.CharField(max_length=100, null=True, blank=True)
    dimensions = models.CharField(max_length=100, null=True, blank=True)
    square_feet = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    features = models.JSONField(null=True, blank=True)  # list of lot features
    taxLot = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"Lot: {self.width}x{self.depth}"


class OpenHouse(models.Model):
    date = models.DateTimeField(null=True, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    type = models.CharField(max_length=50, null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)
    timezone = models.CharField(max_length=10, null=True, blank=True)

    def __str__(self):
        return f"OpenHouse: {self.date} {self.start_time}-{self.end_time}"


class Rooms(models.Model):
    rooms = models.JSONField()  # list of rooms with details

    def __str__(self):
        return f"Rooms (count: {len(self.rooms) if self.rooms else 0})"


class Agents(models.Model): # list of agent details
    agent_number = models.CharField(max_length=10, unique=True, null=True, blank=True)
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100, null=True, blank=True)
    middle_name = models.CharField(max_length=200, null=True, blank=True)
    office = models.ForeignKey(Office, on_delete=models.CASCADE, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    photo_url = models.CharField(max_length=500, null=True, blank=True)
    social_media = models.JSONField(null=True, blank=True)  # list of social media links
    display_on_internet = models.BooleanField(default=True)
    
    def __str__(self):
        full_name = f"{self.first_name or ''} {self.last_name or ''}".strip()
        return f"Agent: {full_name} ({self.agent_number or 'No Number'})"


class Listing(models.Model):
    mls_number = models.CharField(max_length=20, unique=True)
    resource = models.CharField(max_length=50, null=True, blank=True)
    status = models.CharField(max_length=20, null=True, blank=True)
    property_class = models.CharField(max_length=50, null=True, blank=True)
    type = models.CharField(max_length=20, null=True, blank=True)
    list_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    list_date = models.DateTimeField(null=True, blank=True)
    last_status = models.CharField(max_length=20, null=True, blank=True)
    sold_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    sold_date = models.DateTimeField(null=True, blank=True)
    original_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    assignment = models.TextField(null=True, blank=True)
    address = models.OneToOneField(Address, on_delete=models.CASCADE, null=True, blank=True)
    map_data = models.OneToOneField(MapData, on_delete=models.CASCADE, null=True, blank=True)
    office = models.ForeignKey(Office, on_delete=models.CASCADE, null=True, blank=True)
    taxes = models.OneToOneField(Taxes, on_delete=models.CASCADE, null=True, blank=True)
    timestamps = models.OneToOneField(Timestamps, on_delete=models.CASCADE, null=True, blank=True)
    commercial = models.OneToOneField(Commercial, on_delete=models.CASCADE, null=True, blank=True)
    photo_count = models.IntegerField(null=True, blank=True)
    occupancy = models.CharField(max_length=50, null=True, blank=True)
    updated_on = models.DateTimeField(null=True, blank=True)
    coop_compensation = models.TextField(null=True, blank=True)
    board_id = models.IntegerField(null=True, blank=True)
    simple_days_on_market = models.IntegerField(null=True, blank=True)
    standard_status = models.CharField(max_length=50, null=True, blank=True)
    permissions = models.OneToOneField('core.Permissions', on_delete=models.CASCADE, null=True, blank=True)
    # images = models.OneToOneField('core.Images', on_delete=models.CASCADE, null=True, blank=True)
    details = models.OneToOneField('core.Details', on_delete=models.CASCADE, null=True, blank=True)
    lot = models.OneToOneField('core.Lot', on_delete=models.CASCADE, null=True, blank=True)
    nearby_amenities = models.CharField(max_length=500, null=True, blank=True)
    open_house = models.OneToOneField('core.OpenHouse', on_delete=models.CASCADE, null=True, blank=True)
    rooms = models.OneToOneField('core.Rooms', on_delete=models.CASCADE, null=True, blank=True)
    agents = models.ForeignKey('core.Agents', on_delete=models.CASCADE, null=True, blank=True)


class Images(models.Model):
    
    image_url = models.CharField(max_length=500, null=True, blank=True)
    listing = models.ForeignKey('Listing', related_name='images', on_delete=models.CASCADE, null=True, blank=True)



class Commercial_Center(models.Model):
    """Model for commercial centers and shopping areas"""
    name = models.CharField(max_length=200, null=True, blank=True)
    commercial_type = models.CharField(max_length=100, null=True, blank=True)
    center_type = models.CharField(max_length=100, null=True, blank=True)  # mall, plaza, shopping center, etc.
    place_id = models.CharField(max_length=200, null=True, blank=True, unique=True)
    website = models.CharField(max_length=500, null=True, blank=True)
    
    # Commercial center details
    categories = models.JSONField(null=True, blank=True)  # Store center categories
    opening_hours = models.CharField(max_length=200, null=True, blank=True)
    contact_phone = models.CharField(max_length=50, null=True, blank=True)
    brand = models.CharField(max_length=200, null=True, blank=True)
    operator = models.CharField(max_length=200, null=True, blank=True)
    
    # Relationships
    map_data = models.OneToOneField(MapData, on_delete=models.CASCADE, null=True, blank=True)
    address = models.OneToOneField(Address, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"CommercialCenter: {self.name or 'Unknown'} ({self.commercial_type or 'Unknown Type'})"


class TransportCenter(models.Model):
    """Model for public transport centers and stops"""
    name = models.CharField(max_length=200, null=True, blank=True)
    transport_type = models.CharField(max_length=100, null=True, blank=True)  # bus, train, subway, etc.
    stop_ref = models.CharField(max_length=50, null=True, blank=True)  # Reference number for the stop
    place_id = models.CharField(max_length=200, null=True, blank=True, unique=True)
    website = models.CharField(max_length=500, null=True, blank=True)
    
    # Transport details
    categories = models.JSONField(null=True, blank=True)  # Store transport categories
    operator = models.CharField(max_length=200, null=True, blank=True)
    network = models.CharField(max_length=200, null=True, blank=True)
    route_ref = models.CharField(max_length=200, null=True, blank=True)  # Bus route numbers
    
    # Amenities
    has_bench = models.BooleanField(null=True, blank=True)
    has_shelter = models.BooleanField(null=True, blank=True)
    has_lighting = models.BooleanField(null=True, blank=True)
    has_bin = models.BooleanField(null=True, blank=True)
    has_tactile_paving = models.BooleanField(null=True, blank=True)
    has_departures_board = models.BooleanField(null=True, blank=True)
    
    # Relationships - Changed from OneToOneField to ForeignKey to allow multiple stops at same address
    map_data = models.OneToOneField(MapData, on_delete=models.CASCADE, null=True, blank=True)
    address = models.ForeignKey(Address, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"TransportCenter: {self.name or 'Unknown'} ({self.transport_type or 'Unknown Type'})"


class EducationCenter(models.Model):
    """Model for education centers and institutions"""
    name = models.CharField(max_length=200, null=True, blank=True)
    education_type = models.CharField(max_length=100, null=True, blank=True)  # school, university, library, etc.
    institution_level = models.CharField(max_length=100, null=True, blank=True)  # primary, secondary, post-secondary, etc.
    place_id = models.CharField(max_length=200, null=True, blank=True, unique=True)
    website = models.CharField(max_length=500, null=True, blank=True)
    
    # Education details
    categories = models.JSONField(null=True, blank=True)  # Store education categories
    operator = models.CharField(max_length=200, null=True, blank=True)  # Public, Private, Catholic, etc.
    facilities = models.JSONField(null=True, blank=True)  # Store facility information like internet_access, wheelchair, etc.
    
    # Academic information
    academic_focus = models.CharField(max_length=200, null=True, blank=True)  # STEM, Arts, Business, etc.
    student_capacity = models.IntegerField(null=True, blank=True)
    year_established = models.IntegerField(null=True, blank=True)
    
    # Contact and operational details
    contact_phone = models.CharField(max_length=50, null=True, blank=True)
    contact_email = models.EmailField(null=True, blank=True)
    opening_hours = models.CharField(max_length=200, null=True, blank=True)
    
    # Relationships
    map_data = models.OneToOneField(MapData, on_delete=models.CASCADE, null=True, blank=True)
    address = models.ForeignKey(Address, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"EducationCenter: {self.name or 'Unknown'} ({self.education_type or 'Unknown Type'})"


class LeisureCenter(models.Model):
    """Model for leisure centers and recreational facilities"""
    name = models.CharField(max_length=200, null=True, blank=True)
    leisure_type = models.CharField(max_length=100, null=True, blank=True)  # park, sports_centre, playground, etc.
    facility_category = models.CharField(max_length=100, null=True, blank=True)  # outdoor, indoor, mixed, etc.
    place_id = models.CharField(max_length=200, null=True, blank=True, unique=True)
    website = models.CharField(max_length=500, null=True, blank=True)
    
    # Leisure details
    categories = models.JSONField(null=True, blank=True)  # Store leisure categories
    operator = models.CharField(max_length=200, null=True, blank=True)  # Public, Private, Municipal, etc.
    facilities = models.JSONField(null=True, blank=True)  # Store facility information like equipment, amenities, etc.
    
    # Recreational information
    activities = models.JSONField(null=True, blank=True)  # List of available activities
    age_groups = models.CharField(max_length=100, null=True, blank=True)  # All ages, children, adults, seniors, etc.
    accessibility_features = models.JSONField(null=True, blank=True)  # wheelchair, ramps, etc.
    
    # Operational details
    contact_phone = models.CharField(max_length=50, null=True, blank=True)
    contact_email = models.EmailField(null=True, blank=True)
    opening_hours = models.CharField(max_length=200, null=True, blank=True)
    seasonal_availability = models.CharField(max_length=100, null=True, blank=True)  # year-round, seasonal, etc.
    
    # Physical characteristics
    size_acres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    has_parking = models.BooleanField(null=True, blank=True)
    has_restrooms = models.BooleanField(null=True, blank=True)
    has_lighting = models.BooleanField(null=True, blank=True)
    
    # Relationships
    map_data = models.OneToOneField(MapData, on_delete=models.CASCADE, null=True, blank=True)
    address = models.ForeignKey(Address, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"LeisureCenter: {self.name or 'Unknown'} ({self.leisure_type or 'Unknown Type'})"


class HealthcareCenter(models.Model):
    """Model for healthcare centers and medical facilities"""
    name = models.CharField(max_length=200, null=True, blank=True)
    healthcare_type = models.CharField(max_length=100, null=True, blank=True)  # hospital, clinic, pharmacy, dentist, etc.
    facility_category = models.CharField(max_length=100, null=True, blank=True)  # primary_care, emergency, specialized, etc.
    place_id = models.CharField(max_length=200, null=True, blank=True, unique=True)
    website = models.CharField(max_length=500, null=True, blank=True)
    
    # Healthcare details
    categories = models.JSONField(null=True, blank=True)  # Store healthcare categories
    operator = models.CharField(max_length=200, null=True, blank=True)  # Public, Private, Government, etc.
    facilities = models.JSONField(null=True, blank=True)  # Store facility information like equipment, services, etc.
    
    # Medical services
    services = models.JSONField(null=True, blank=True)  # List of available medical services
    specialties = models.JSONField(null=True, blank=True)  # Medical specialties offered
    insurance_accepted = models.JSONField(null=True, blank=True)  # Types of insurance accepted
    
    # Operational details
    contact_phone = models.CharField(max_length=50, null=True, blank=True)
    contact_email = models.EmailField(null=True, blank=True)
    opening_hours = models.CharField(max_length=200, null=True, blank=True)
    emergency_services = models.BooleanField(null=True, blank=True)  # 24/7 emergency care
    appointment_required = models.BooleanField(null=True, blank=True)  # Walk-in vs appointment only
    
    # Medical staff and capacity
    doctor_count = models.IntegerField(null=True, blank=True)  # Number of doctors
    nurse_count = models.IntegerField(null=True, blank=True)  # Number of nurses
    patient_capacity = models.IntegerField(null=True, blank=True)  # Maximum patient capacity
    
    # Accreditation and licensing
    accreditation = models.CharField(max_length=200, null=True, blank=True)  # Medical board accreditation
    license_number = models.CharField(max_length=100, null=True, blank=True)  # Medical license number
    
    # Physical characteristics
    has_parking = models.BooleanField(null=True, blank=True)
    has_restrooms = models.BooleanField(null=True, blank=True)
    has_wheelchair_access = models.BooleanField(null=True, blank=True)
    has_ambulance_access = models.BooleanField(null=True, blank=True)
    
    # Relationships
    map_data = models.OneToOneField(MapData, on_delete=models.CASCADE, null=True, blank=True)
    address = models.ForeignKey(Address, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"HealthcareCenter: {self.name or 'Unknown'} ({self.healthcare_type or 'Unknown Type'})"


