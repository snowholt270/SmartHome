# Real Estate Listing API Documentation

## Overview

This API provides comprehensive filtering capabilities for real estate listings with support for:

- **Address-based filtering**: city, state, zip code, neighborhood, area, country
- **Geographic search**: radius-based search around latitude/longitude coordinates
- **Property details filtering**: bedrooms, bathrooms, square footage, year built, features
- **Price range filtering**: minimum and maximum price limits
- **Property type filtering**: residential, commercial, etc.

## Base URL

```
http://localhost:8000/listing/listings/
```

## Available Endpoints

### 1. List All Listings (with filtering)

**GET** `/listing/listings/`

**Query Parameters:**
- All filter parameters can be combined
- `detail`: `simple`, `detailed`, or `full` (default: `full`)
- `page`: Page number for pagination
- `page_size`: Number of results per page

**Example:**
```
GET /listing/listings/?city=New York&min_price=300000&max_price=800000&min_bedrooms=2
```

### 2. Get Listing Details

**GET** `/listing/listings/{id}/`

**Example:**
```
GET /listing/listings/123/
```

### 3. Filter Summary Statistics

**GET** `/listing/listings/filter_summary/`

Returns statistics for current filtered results including price ranges, bedroom/bathroom stats, and available cities/property types.

**Example:**
```
GET /listing/listings/filter_summary/?city=New York&min_price=300000
```

### 4. Nearby Location Search

**GET** `/listing/listings/nearby_search/`

**Required Parameters:**
- `latitude`: Latitude coordinate (number)
- `longitude`: Longitude coordinate (number)

**Optional Parameters:**
- `radius_km`: Search radius in kilometers (default: 10)

**Example:**
```
GET /listing/listings/nearby_search/?latitude=40.7128&longitude=-74.0060&radius_km=5
```

### 5. Price Range Search

**GET** `/listing/listings/price_range_search/`

**Parameters:**
- `min_price`: Minimum price (number)
- `max_price`: Maximum price (number)

**Example:**
```
GET /listing/listings/price_range_search/?min_price=200000&max_price=500000
```

### 6. Address-based Search

**GET** `/listing/listings/address_search/`

**Parameters:**
- `city`: City name (string)
- `state`: State name (string)
- `zip_code_prefix`: First 2-3 digits of zip code (string)
- `neighborhood`: Neighborhood name (string)
- `area`: Area name (string)
- `country`: Country name (string)

**Example:**
```
GET /listing/listings/address_search/?city=New York&state=NY&zip_code_prefix=100
```

### 7. Property Details Search

**GET** `/listing/listings/property_details_search/`

**Parameters:**
- `property_type`: Type of property (string)
- `min_bedrooms`: Minimum bedrooms (number)
- `max_bedrooms`: Maximum bedrooms (number)
- `min_bathrooms`: Minimum bathrooms (number)
- `max_bathrooms`: Maximum bathrooms (number)
- `min_sqft`: Minimum square footage (number)
- `max_sqft`: Maximum square footage (number)
- `year_built_from`: Year built from (number)
- `year_built_to`: Year built to (number)
- `style`: Property style (string)
- `has_pool`: Has swimming pool (true/false)
- `has_garage`: Has garage (true/false)

**Example:**
```
GET /listing/listings/property_details_search/?min_bedrooms=3&max_bedrooms=5&property_type=House&has_pool=true
```

### 8. Search Examples

**GET** `/listing/listings/search_examples/`

Returns example queries and parameter descriptions for all search types.

## Comprehensive Filter Parameters

### Address Filters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `area` | string | Area name (case-insensitive) | `area=Downtown` |
| `city` | string | City name (case-insensitive) | `city=New York` |
| `city_exact` | string | Exact city name match | `city_exact=New York` |
| `country` | string | Country name (case-insensitive) | `country=USA` |
| `country_exact` | string | Exact country name match | `country_exact=USA` |
| `neighborhood` | string | Neighborhood name (case-insensitive) | `neighborhood=Manhattan` |
| `street_name` | string | Street name (case-insensitive) | `street_name=Broadway` |
| `zip_code` | string | Full or partial zip code | `zip_code=10001` |
| `zip_code_prefix` | string | First 2-3 digits of zip code | `zip_code_prefix=100` |
| `state` | string | State name (case-insensitive) | `state=NY` |
| `state_exact` | string | Exact state name match | `state_exact=NY` |

### Geographic Filters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `latitude` | number | Latitude coordinate | `latitude=40.7128` |
| `longitude` | number | Longitude coordinate | `longitude=-74.0060` |
| `radius_km` | number | Search radius in kilometers | `radius_km=10` |

### Price Filters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `min_price` | number | Minimum list price | `min_price=200000` |
| `max_price` | number | Maximum list price | `max_price=500000` |
| `price_range` | string | Price range in format "min-max" | `price_range=200000-500000` |

### Property Type Filters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `type` | string | Property type (case-insensitive) | `type=Residential` |
| `type_exact` | string | Exact property type match | `type_exact=Residential` |
| `property_class` | string | Property class (case-insensitive) | `property_class=Single Family` |
| `property_class_exact` | string | Exact property class match | `property_class_exact=Single Family` |
| `property_type` | string | Detailed property type | `property_type=House` |
| `property_type_exact` | string | Exact property type match | `property_type_exact=House` |

### Property Details Filters

#### Bedrooms and Bathrooms

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `min_bedrooms` | number | Minimum number of bedrooms | `min_bedrooms=3` |
| `max_bedrooms` | number | Maximum number of bedrooms | `max_bedrooms=5` |
| `min_bathrooms` | number | Minimum number of bathrooms | `min_bathrooms=2` |
| `max_bathrooms` | number | Maximum number of bathrooms | `max_bathrooms=4` |

#### Square Footage and Year Built

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `min_sqft` | number | Minimum square footage | `min_sqft=1000` |
| `max_sqft` | number | Maximum square footage | `max_sqft=3000` |
| `year_built_from` | number | Year built from | `year_built_from=1990` |
| `year_built_to` | number | Year built to | `year_built_to=2020` |

#### Property Features

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `air_conditioning` | string | Air conditioning type | `air_conditioning=Central` |
| `has_air_conditioning` | boolean | Has air conditioning | `has_air_conditioning=true` |
| `heating` | string | Heating type | `heating=Forced Air` |
| `garage` | string | Garage type | `garage=Attached` |
| `has_garage` | boolean | Has garage | `has_garage=true` |
| `style` | string | Property style | `style=Colonial` |
| `zoning` | string | Zoning type | `zoning=Residential` |
| `water_source` | string | Water source | `water_source=Public` |

#### Boolean Features

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `has_pool` | boolean | Has swimming pool | `has_pool=true` |
| `has_fireplace` | number | Minimum number of fireplaces | `has_fireplace=1` |
| `has_elevator` | boolean | Has elevator | `has_elevator=true` |
| `has_furnished` | boolean | Is furnished | `has_furnished=true` |
| `has_family_room` | boolean | Has family room | `has_family_room=true` |
| `has_waterfront` | boolean | Is waterfront | `has_waterfront=true` |
| `has_central_air` | boolean | Has central air conditioning | `has_central_air=true` |

#### Number of Features

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `min_fireplaces` | number | Minimum fireplaces | `min_fireplaces=1` |
| `max_fireplaces` | number | Maximum fireplaces | `max_fireplaces=3` |
| `min_garage_spaces` | number | Minimum garage spaces | `min_garage_spaces=1` |
| `max_garage_spaces` | number | Maximum garage spaces | `max_garage_spaces=3` |
| `min_parking_spaces` | number | Minimum parking spaces | `min_parking_spaces=2` |
| `max_parking_spaces` | number | Maximum parking spaces | `max_parking_spaces=5` |
| `min_rooms` | number | Minimum rooms | `min_rooms=6` |
| `max_rooms` | number | Maximum rooms | `max_rooms=10` |
| `min_kitchens` | number | Minimum kitchens | `min_kitchens=1` |
| `max_kitchens` | number | Maximum kitchens | `max_kitchens=2` |

#### Construction and Foundation

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `foundation_type` | string | Foundation type | `foundation_type=Concrete` |
| `exterior_construction1` | string | Primary exterior construction | `exterior_construction1=Brick` |
| `exterior_construction2` | string | Secondary exterior construction | `exterior_construction2=Vinyl` |
| `construction_status` | string | Construction status | `construction_status=Completed` |
| `business_type` | string | Business type (commercial) | `business_type=Retail` |

### Other Filters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `status` | string | Listing status | `status=Active` |
| `mls_number` | string | MLS number | `mls_number=123456` |
| `agent_first_name` | string | Agent first name | `agent_first_name=John` |
| `agent_last_name` | string | Agent last name | `agent_last_name=Smith` |
| `brokerage` | string | Brokerage name | `brokerage=ABC Realty` |

## Response Format

### Standard Listing Response

```json
{
  "count": 150,
  "next": "http://localhost:8000/listing/listings/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "mls_number": "123456",
      "list_price": "450000.00",
      "address": {
        "city": "New York",
        "state": "NY",
        "zip_code": "10001",
        "street_name": "Broadway",
        "street_number": "123"
      },
      "details": {
        "num_bedrooms": 3,
        "num_bathrooms_half": 2,
        "sqft": "2000",
        "property_type": "House",
        "year_built": "1995"
      },
      "map_data": {
        "latitude": 40.7128,
        "longitude": -74.0060
      }
    }
  ]
}
```

### Filter Summary Response

```json
{
  "total_listings": 150,
  "price_stats": {
    "min_price": "200000.00",
    "max_price": "1500000.00",
    "avg_price": "450000.00"
  },
  "bedroom_stats": {
    "min_bedrooms": 1,
    "max_bedrooms": 6,
    "avg_bedrooms": 3.2
  },
  "bathroom_stats": {
    "min_bathrooms": 1,
    "max_bathrooms": 4,
    "avg_bathrooms": 2.1
  },
  "sqft_stats": {
    "min_sqft": "800",
    "max_sqft": "5000",
    "avg_sqft": "2200"
  },
  "cities": ["New York", "Brooklyn", "Queens"],
  "property_types": ["House", "Apartment", "Condo"]
}
```

## Usage Examples

### 1. Find houses in New York under $500,000

```
GET /listing/listings/?city=New York&max_price=500000&property_type=House
```

### 2. Find apartments with 2+ bedrooms near specific coordinates

```
GET /listing/listings/nearby_search/?latitude=40.7128&longitude=-74.0060&radius_km=5&min_bedrooms=2&property_type=Apartment
```

### 3. Find properties with specific features

```
GET /listing/listings/?min_bedrooms=3&has_pool=true&has_garage=true&min_sqft=2000
```

### 4. Find properties in a specific zip code area

```
GET /listing/listings/?zip_code_prefix=100&min_price=300000&max_price=800000
```

### 5. Get statistics for current market

```
GET /listing/listings/filter_summary/?city=New York&status=Active
```

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Invalid parameters
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include a message describing the issue:

```json
{
  "error": "Invalid latitude, longitude, or radius values"
}
```

## Pagination

All list endpoints support pagination with the following parameters:

- `page`: Page number (default: 1)
- `page_size`: Number of results per page (default: 20, max: 100)

## Ordering

Results can be ordered using the `ordering` parameter:

- `list_price`: Order by price (ascending)
- `-list_price`: Order by price (descending)
- `list_date`: Order by listing date (ascending)
- `-list_date`: Order by listing date (descending)
- `details__num_bedrooms`: Order by bedrooms (ascending)
- `-details__num_bedrooms`: Order by bedrooms (descending)

Example:
```
GET /listing/listings/?ordering=-list_price&city=New York
```

## Search

Full-text search is available using the `search` parameter:

```
GET /listing/listings/?search=Manhattan apartment
```

This searches across MLS number, address fields, property descriptions, and agent names. 