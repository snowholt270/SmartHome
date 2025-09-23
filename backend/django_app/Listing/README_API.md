# Listing API Documentation

## Overview
The Listing API now supports nested serialization to include related data in responses. You can choose different levels of detail based on your needs.

## API Endpoints

### Base URL
```
/api/listings/
```

## Response Formats

### 1. Full Response (Default)
Includes all listing data with complete nested related objects.

**URL:** `GET /api/listings/` or `GET /api/listings/?detail=full`

**Response includes:**
- All listing fields
- Complete address information
- Map data (latitude, longitude, etc.)
- Office information
- Tax details
- Timestamps
- Commercial property details
- Property details (bedrooms, bathrooms, etc.)
- Lot information
- Open house details
- Room details
- Agent information (with nested office data)
- All images

### 2. Detailed Response
Includes all listing data with nested related objects, but with controlled field selection.

**URL:** `GET /api/listings/?detail=detailed`

**Response includes:**
- Selected listing fields
- All related nested objects (same as full response but with controlled main fields)

### 3. Simple Response
Basic listing information without nested data.

**URL:** `GET /api/listings/?detail=simple`

**Response includes:**
- Basic listing fields only (id, mls_number, status, price, etc.)
- No nested related data

## Advanced Filtering

### Price Filters
```bash
# Price range
GET /api/listings/?min_price=500000&max_price=1000000

# Sold price range
GET /api/listings/?min_sold_price=400000&max_sold_price=800000
```

### Date Filters
```bash
# Listed date range
GET /api/listings/?list_date_from=2024-01-01&list_date_to=2024-12-31

# Sold date range
GET /api/listings/?sold_date_from=2024-01-01&sold_date_to=2024-12-31
```

### Property Features
```bash
# Bedroom range
GET /api/listings/?min_bedrooms=2&max_bedrooms=4

# Bathroom range
GET /api/listings/?min_bathrooms=1&max_bathrooms=3

# Square footage range
GET /api/listings/?min_sqft=1000&max_sqft=3000

# Year built range
GET /api/listings/?year_built_from=2010&year_built_to=2020
```

### Location Filters
```bash
# By city (case insensitive)
GET /api/listings/?city=toronto

# By state
GET /api/listings/?state=ON

# By zip code
GET /api/listings/?zip_code=M5V
```

### Property Type and Status
```bash
# By property type
GET /api/listings/?property_type=condo

# By status
GET /api/listings/?status=active

# Multiple statuses
GET /api/listings/?status=active&status=sold
```

### Agent and Brokerage
```bash
# By agent name
GET /api/listings/?agent_first_name=john&agent_last_name=doe

# By brokerage
GET /api/listings/?brokerage=royal lepage
```

### Property Features
```bash
# Has air conditioning
GET /api/listings/?has_air_conditioning=true

# Has garage
GET /api/listings/?has_garage=true

# Has pool
GET /api/listings/?has_pool=true

# Has fireplace
GET /api/listings/?has_fireplace=1
```

### Market Data
```bash
# Days on market range
GET /api/listings/?min_days_on_market=30&max_days_on_market=90

# Photo count range
GET /api/listings/?min_photos=5&max_photos=20
```

### MLS Number
```bash
# Search by MLS number
GET /api/listings/?mls_number=E1234567
```

## Search Functionality

### Global Search
Search across multiple fields with one query:
```bash
GET /api/listings/?search=modern condo downtown
```

This searches in:
- MLS number
- Street name
- City
- Neighborhood
- Major intersection
- Property description
- Property type
- Agent names
- Brokerage name

## Ordering

### Available Ordering Fields
```bash
# Price ordering
GET /api/listings/?ordering=list_price          # Lowest to highest
GET /api/listings/?ordering=-list_price         # Highest to lowest

# Date ordering
GET /api/listings/?ordering=list_date           # Oldest first
GET /api/listings/?ordering=-list_date          # Newest first

# Property features
GET /api/listings/?ordering=details__num_bedrooms
GET /api/listings/?ordering=details__sqft

# Market data
GET /api/listings/?ordering=simple_days_on_market
GET /api/listings/?ordering=photo_count

# Location
GET /api/listings/?ordering=address__city
```

## Combined Examples

### Complex Search with Filters
```bash
# Modern condos in Toronto with 2+ bedrooms, $500k-$1M, listed in 2024
GET /api/listings/?search=modern condo&city=toronto&min_bedrooms=2&min_price=500000&max_price=1000000&list_date_from=2024-01-01&ordering=-list_date&detail=simple
```

### Active listings with specific features
```bash
# Active listings with pool, air conditioning, 3+ bedrooms, $750k+
GET /api/listings/?status=active&has_pool=true&has_air_conditioning=true&min_bedrooms=3&min_price=750000&ordering=list_price
```

### Recently sold properties
```bash
# Properties sold in last 6 months, $400k-$800k
GET /api/listings/?sold_date_from=2024-01-01&min_sold_price=400000&max_sold_price=800000&ordering=-sold_date
```

## Example Usage

### Get all listings with full details
```bash
GET /api/listings/
```

### Get all listings with simple details
```bash
GET /api/listings/?detail=simple
```

### Get a specific listing with full details
```bash
GET /api/listings/1/
```

### Search listings with full details
```bash
GET /api/listings/?search=modern
```

### Filter by price range with simple details
```bash
GET /api/listings/?detail=simple&min_price=500000&max_price=1000000
```

## Response Examples

### Simple Response
```json
{
  "id": 1,
  "mls_number": "E1234567",
  "status": "Active",
  "property_class": "Residential",
  "type": "Single Family",
  "list_price": "750000.00",
  "list_date": "2024-01-15T10:30:00Z",
  "sold_price": null,
  "sold_date": null,
  "photo_count": 15,
  "simple_days_on_market": 45,
  "standard_status": "Active"
}
```

### Full Response (Partial Example)
```json
{
  "id": 1,
  "mls_number": "E1234567",
  "status": "Active",
  "property_class": "Residential",
  "type": "Single Family",
  "list_price": "750000.00",
  "address": {
    "id": 1,
    "area": "Downtown",
    "city": "Toronto",
    "country": "Canada",
    "district": "Downtown",
    "major_intersection": "Yonge & Bloor",
    "neighborhood": "Yorkville",
    "street_direction": "N",
    "street_name": "Yonge",
    "street_number": "123",
    "street_suffix": "St",
    "unit_number": "1001",
    "zip_code": "M5V 3A8",
    "state": "ON"
  },
  "map_data": {
    "id": 1,
    "latitude": 43.6532,
    "longitude": -79.3832,
    "point": "POINT(-79.3832 43.6532)",
    "place_id": "ChIJpTvG15DL1IkRd8SreKl6xZk"
  },
  "details": {
    "id": 1,
    "description": "Beautiful modern condo in the heart of downtown...",
    "num_bedrooms": 2,
    "num_bathrooms_half": 1,
    "sqft": "1200",
    "year_built": "2015",
    "heating": "Forced Air",
    "air_conditioning": "Central"
  },
  "agents": {
    "id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "phone": "416-555-0123",
    "email": "john.doe@example.com",
    "office": {
      "id": 1,
      "brokerage_name": "Royal LePage"
    }
  },
  "images": [
    {
      "id": 1,
      "image_url": "https://example.com/image1.jpg"
    },
    {
      "id": 2,
      "image_url": "https://example.com/image2.jpg"
    }
  ]
}
```

## Performance Notes

- The API uses `select_related()` and `prefetch_related()` to optimize database queries
- Full responses will be larger but include all related data
- Simple responses are faster and use less bandwidth
- Use the appropriate detail level based on your application needs
- Complex filters are optimized for performance

## Available Filters Summary

### Price & Financial
- `min_price`, `max_price` - List price range
- `min_sold_price`, `max_sold_price` - Sold price range

### Dates
- `list_date_from`, `list_date_to` - Listed date range
- `sold_date_from`, `sold_date_to` - Sold date range

### Property Features
- `min_bedrooms`, `max_bedrooms` - Bedroom count
- `min_bathrooms`, `max_bathrooms` - Bathroom count
- `min_sqft`, `max_sqft` - Square footage
- `year_built_from`, `year_built_to` - Year built
- `has_air_conditioning` - Has AC (boolean)
- `has_garage` - Has garage (boolean)
- `has_pool` - Has pool (boolean)
- `has_fireplace` - Has fireplace (number)

### Location
- `city` - City name (case insensitive)
- `state` - State/province (case insensitive)
- `zip_code` - ZIP/Postal code

### Market Data
- `min_days_on_market`, `max_days_on_market` - Days on market
- `min_photos`, `max_photos` - Photo count
- `status` - Listing status
- `property_type` - Property type

### Agents & Brokerage
- `agent_first_name`, `agent_last_name` - Agent names
- `brokerage` - Brokerage name
- `mls_number` - MLS number

### Search
- `search` - Global search across multiple fields

### Ordering
- `ordering` - Sort by any available field (prefix with `-` for descending)

## Error Handling

The API returns standard HTTP status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 404: Not Found
- 500: Server Error 

## Service Search API

The Service Search API allows you to filter all types of services with optional parameters. **No input is required** - all parameters are filters that can be combined as needed.

### Supported Service Types
- **Transport Centers**: Bus stops, train stations, subway stations
- **Commercial Centers**: Shopping malls, plazas, retail centers
- **Education Centers**: Schools, universities, libraries
- **Leisure Centers**: Parks, sports centers, playgrounds
- **Healthcare Centers**: Hospitals, clinics, pharmacies

### Filtering Options

#### 1. No Filters - Get All Services
```
GET /listing/services/
```
Returns all services in the database without any filtering.

#### 2. Service Type Filtering
Filter services by specific type or category:
```
GET /listing/services/?service_type=hospital
GET /listing/services/?service_type=bus
GET /listing/services/?service_type=school
GET /listing/services/?service_type=shopping
```

#### 3. Location-Based Filtering
Filter by neighborhood, street, city, state, or zip code:
```
GET /listing/services/?neighborhood=Downtown
GET /listing/services/?street_name=Main Street
GET /listing/services/?city=Toronto
GET /listing/services/?state=ON
GET /listing/services/?zip_code=12345
```

#### 4. Coordinate-Based Filtering
Filter services within a radius of specific coordinates:
```
GET /listing/services/?latitude=43.6532&longitude=-79.3832&radius_km=5
GET /listing/services/?latitude=43.6532&longitude=-79.3832&max_distance=2
```

#### 5. Combined Filtering
Combine multiple filters for precise results:
```
GET /listing/services/?neighborhood=Downtown&service_type=hospital
GET /listing/services/?city=Toronto&state=ON&service_type=school
GET /listing/services/?latitude=43.6532&longitude=-79.3832&service_type=shopping&max_distance=3
```

### Query Parameters

| Parameter | Type | Required | Description | Default |
|-----------|------|----------|-------------|---------|
| `neighborhood` | string | No | Filter by neighborhood name | - |
| `street_name` | string | No | Filter by street name | - |
| `latitude` | float | No | Latitude coordinate for radius search | - |
| `longitude` | float | No | Longitude coordinate for radius search | - |
| `radius_km` | float | No | Search radius in kilometers | 5.0 |
| `service_type` | string | No | Filter by service type/category | - |
| `max_distance` | float | No | Maximum distance filter (km) | - |
| `city` | string | No | Filter by city name | - |
| `state` | string | No | Filter by state/province | - |
| `zip_code` | string | No | Filter by postal code | - |

**Note**: All parameters are optional. If no parameters are provided, all services are returned.

### Filtering Examples

#### Get all services (no filters)
```
GET /listing/services/
```

#### Filter by service type only
```
GET /listing/services/?service_type=hospital
```

#### Filter by location only
```
GET /listing/services/?neighborhood=Downtown
GET /listing/services/?city=Toronto&state=ON
```

#### Filter by coordinates only
```
GET /listing/services/?latitude=43.6532&longitude=-79.3832&radius_km=3
```

#### Combined filters
```
GET /listing/services/?neighborhood=Downtown&service_type=hospital&city=Toronto
GET /listing/services/?latitude=43.6532&longitude=-79.3832&service_type=bus&max_distance=2
GET /listing/services/?city=Toronto&service_type=school&state=ON
```

### Response Format

```json
{
  "summary": {
    "total_services": 25,
    "transport_centers_count": 8,
    "commercial_centers_count": 6,
    "education_centers_count": 4,
    "leisure_centers_count": 4,
    "healthcare_centers_count": 3,
    "filters_applied": {
      "neighborhood": "Downtown",
      "street_name": "",
      "latitude": "43.6532",
      "longitude": "-79.3832",
      "radius_km": 5.0,
      "service_type": "hospital",
      "max_distance": "2",
      "city": "Toronto",
      "state": "ON",
      "zip_code": ""
    }
  },
  "services": {
    "transport_centers": [...],
    "commercial_centers": [...],
    "education_centers": [...],
    "leisure_centers": [...],
    "healthcare_centers": [...]
  }
}
```

### Service Data Fields

#### Transport Centers
- Basic info: name, transport_type, stop_ref, place_id, website
- Categories, operator, network, route references
- Amenities: bench, shelter, lighting, bin, tactile paving, departures board
- Address and coordinates

#### Commercial Centers
- Basic info: name, commercial_type, center_type, place_id, website
- Categories, opening hours, contact information
- Brand and operator details
- Address and coordinates

#### Education Centers
- Basic info: name, education_type, institution_level, place_id, website
- Categories, operator, facilities
- Academic focus, student capacity, year established
- Contact information and opening hours
- Address and coordinates

#### Leisure Centers
- Basic info: name, leisure_type, facility_category, place_id, website
- Categories, operator, facilities, activities
- Age groups, accessibility features
- Contact information, opening hours, seasonal availability
- Physical characteristics (size, parking, restrooms, lighting)
- Address and coordinates

#### Healthcare Centers
- Basic info: name, healthcare_type, facility_category, place_id, website
- Categories, operator, facilities, services, specialties
- Insurance accepted, contact information, opening hours
- Emergency services, appointment requirements
- Staff counts and patient capacity
- Accreditation and licensing
- Physical amenities (parking, restrooms, wheelchair access, ambulance access)
- Address and coordinates

### Error Responses

#### 400 Bad Request
```json
{
  "error": "Please provide either neighborhood, street_name, or both latitude and longitude"
}
```

#### 400 Bad Request (Invalid Coordinates)
```json
{
  "error": "Invalid latitude or longitude values"
}
```

### Usage Examples

#### Find all services in Downtown area
```bash
curl "http://localhost:8000/listing/services/?neighborhood=Downtown"
```

#### Find services within 2km of specific coordinates
```bash
curl "http://localhost:8000/listing/services/?latitude=43.6532&longitude=-79.3832&radius_km=2"
```

#### Find services on Main Street
```bash
curl "http://localhost:8000/listing/services/?street_name=Main Street"
```

#### Find services in Downtown area within 3km radius
```bash
curl "http://localhost:8000/listing/services/?neighborhood=Downtown&latitude=43.6532&longitude=-79.3832&radius_km=3"
```

### Performance Notes

- The API uses efficient database queries with `select_related` for optimal performance
- Coordinate-based searches use the Haversine formula for accurate distance calculations
- Results are deduplicated when using combined search methods
- Default radius is 5km but can be customized up to reasonable limits

### Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production use.

### Authentication

Currently, no authentication is required. Consider implementing authentication for production use. 