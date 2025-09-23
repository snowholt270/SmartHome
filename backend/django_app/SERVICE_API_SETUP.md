# Service Search API Setup Guide

## Overview
This guide explains how to set up and use the new Service Search API in your Django SmartHome project.

## What's New
The Service Search API allows you to filter services with optional parameters. **No input is required** - all parameters are filters that can be combined as needed:

- Neighborhood name (filter by neighborhood)
- Street name (filter by street)  
- Map coordinates (filter by radius from point)
- Service type filtering (e.g., hospital, bus, school, shopping)
- Distance-based filtering (maximum distance limits)
- Address-based filtering (city, state, zip code)
- Combined filtering for precise results

## Supported Services
- **Transport Centers**: Bus stops, train stations, subway stations
- **Commercial Centers**: Shopping malls, plazas, retail centers
- **Education Centers**: Schools, universities, libraries
- **Leisure Centers**: Parks, sports centers, playgrounds
- **Healthcare Centers**: Hospitals, clinics, pharmacies

## Setup Steps

### 1. Database Migrations
Make sure your database is up to date:
```bash
cd backend
python manage.py makemigrations
python manage.py migrate
```

### 2. Load Sample Data (Optional)
If you want to test with sample data, you can use the existing import scripts:
```bash
# Import transport centers
python externapitest/import_transport_centers.py

# Import commercial centers  
python externapitest/import_commercial_data.py

# Import education centers
python externapitest/import_education_centers.py

# Import leisure centers
python externapitest/import_leisure_centers.py

# Import healthcare centers
python externapitest/import_healthcare_centers.py
```

### 3. Start the Django Server
```bash
python manage.py runserver
```

## API Endpoints

### Base URL
```
http://localhost:8000/listing/services/
```

### Filtering Examples

#### Get All Services (No Filters)
```
GET /listing/services/
```
Returns all services in the database without any filtering.

#### Service Type Filtering Only
```
GET /listing/services/?service_type=hospital
GET /listing/services/?service_type=bus
GET /listing/services/?service_type=school
```

#### Location-Based Filtering Only
```
GET /listing/services/?neighborhood=Downtown
GET /listing/services/?city=Toronto&state=ON
GET /listing/services/?zip_code=12345
```

#### Coordinate-Based Filtering Only
```
GET /listing/services/?latitude=43.6532&longitude=-79.3832&radius_km=5
GET /listing/services/?latitude=43.6532&longitude=-79.3832&max_distance=2
```

#### Combined Filtering
```
GET /listing/services/?neighborhood=Downtown&service_type=hospital&city=Toronto
GET /listing/services/?latitude=43.6532&longitude=-79.3832&service_type=shopping&max_distance=3
```

## Testing the API

### 1. Install Test Dependencies
```bash
pip install -r requirements_test.txt
```

### 2. Run the Test Script
```bash
python test_service_api.py
```

The test script now includes tests for:
- Getting all services without filters
- Service type filtering
- Location-based filtering
- Coordinate-based filtering
- Distance-based filtering
- Combined filtering
- Filter validation

### 3. Manual Testing with curl
```bash
# Get all services (no filters)
curl "http://localhost:8000/listing/services/"

# Filter by service type only
curl "http://localhost:8000/listing/services/?service_type=hospital"

# Filter by location only
curl "http://localhost:8000/listing/services/?neighborhood=Downtown"

# Filter by coordinates only
curl "http://localhost:8000/listing/services/?latitude=43.6532&longitude=-79.3832&radius_km=3"

# Combined filtering
curl "http://localhost:8000/listing/services/?city=Toronto&state=ON&service_type=school"
```

### 4. Manual Testing with Browser
Open your browser and navigate to:
```
# All services
http://localhost:8000/listing/services/

# Filtered services
http://localhost:8000/listing/services/?service_type=hospital
http://localhost:8000/listing/services/?neighborhood=Downtown
```

## Response Format

The API returns a structured response with:
- **Summary**: Counts and all applied filters
- **Services**: Filtered service results
- **Filters Applied**: Summary of all active filters (including empty ones)

### Example Response with Filters
```json
{
  "summary": {
    "total_services": 15,
    "healthcare_centers_count": 15,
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
  "services": {...}
}
```

## Error Handling

The API includes proper error handling for:
- Invalid coordinate values
- Invalid filter values (e.g., non-numeric max_distance)
- Database connection issues

**Note**: No error is returned for missing parameters since all are optional.

## Performance Features

- **Efficient Queries**: Uses `select_related` for optimal database performance
- **Smart Filtering**: Applies filters at the database level when possible
- **No Input Required**: Returns all services if no filters specified
- **Distance Calculation**: Implements Haversine formula for accurate geographic calculations
- **Deduplication**: Automatically removes duplicate results when using combined filters
- **Configurable Radius**: Default 5km radius, customizable per request

## Customization

### Adding New Filter Types
To add new filter types:

1. Add the filter parameter to the `list()` method
2. Implement the filtering logic in the appropriate method
3. Update the response summary to include the new filter

### Modifying Filter Logic
The filtering logic is centralized and easy to modify:
- Service type filtering in each service method
- Distance filtering in the main list method
- Address filtering in the address query building
- All filters work independently and can be combined

## Production Considerations

### Security
- Consider adding authentication for production use
- Implement rate limiting to prevent abuse
- Validate and sanitize all filter parameters

### Performance
- Add database indexes for frequently filtered fields
- Consider caching for repeated filter combinations
- Monitor query performance with Django Debug Toolbar

### Monitoring
- Add logging for API usage and filter combinations
- Monitor response times for different filter combinations
- Track error rates and types

## Troubleshooting

### Common Issues

1. **No Results Returned**
   - Check if you have data in your database
   - Verify the filter values are correct
   - Check if filters are too restrictive
   - Check Django admin panel for service data

2. **Filter Not Working**
   - Verify filter parameter names are correct
   - Check if filter values match your data
   - Ensure filters are compatible with each other

3. **Server Not Responding**
   - Ensure Django server is running
   - Check the port number (default: 8000)
   - Verify the URL routing is correct

4. **Database Errors**
   - Run migrations: `python manage.py migrate`
   - Check database connection settings
   - Verify model relationships are correct

### Debug Mode
Enable Django debug mode for detailed error messages:
```python
# settings.py
DEBUG = True
```

## Support

For issues or questions:
1. Check the API documentation in `README_API.md`
2. Review the test script for usage examples
3. Check Django logs for error details
4. Verify database schema and data integrity
5. Test individual filters separately to isolate issues

## Next Steps

Consider implementing:
- **Authentication**: JWT tokens or session-based auth
- **Rate Limiting**: Prevent API abuse
- **Caching**: Redis or database caching for frequent filter combinations
- **Advanced Filtering**: Service rating, opening hours, accessibility features
- **Pagination**: Handle large result sets
- **Export Options**: CSV, JSON, or PDF export
- **Filter Presets**: Save common filter combinations
- **Geographic Boundaries**: City limits, neighborhood boundaries
