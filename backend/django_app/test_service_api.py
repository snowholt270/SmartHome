#!/usr/bin/env python3
"""
Test script for the Service Search API
This script demonstrates how to use the new service search endpoints
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:8000/listing"

def test_neighborhood_search():
    """Test searching for services by neighborhood"""
    print("🔍 Testing neighborhood search...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'neighborhood': 'Downtown'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            print(f"   - Commercial: {data['summary']['commercial_centers_count']}")
            print(f"   - Education: {data['summary']['education_centers_count']}")
            print(f"   - Leisure: {data['summary']['leisure_centers_count']}")
            print(f"   - Healthcare: {data['summary']['healthcare_centers_count']}")
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_street_search():
    """Test searching for services by street name"""
    print("\n🔍 Testing street name search...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'street_name': 'Main Street'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            print(f"   - Commercial: {data['summary']['commercial_centers_count']}")
            print(f"   - Education: {data['summary']['education_centers_count']}")
            print(f"   - Leisure: {data['summary']['leisure_centers_count']}")
            print(f"   - Healthcare: {data['summary']['healthcare_centers_count']}")
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_no_filters():
    """Test getting all services without any filters"""
    print("🔍 Testing no filters (get all services)...")
    
    url = f"{BASE_URL}/services/"
    
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            print(f"   - Commercial: {data['summary']['commercial_centers_count']}")
            print(f"   - Education: {data['summary']['education_centers_count']}")
            print(f"   - Leisure: {data['summary']['leisure_centers_count']}")
            print(f"   - Healthcare: {data['summary']['healthcare_centers_count']}")
            
            # Check that no filters were applied
            filters = data['summary']['filters_applied']
            print(f"   - Filters applied: {sum(1 for v in filters.values() if v)}")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_service_type_filtering():
    """Test filtering services by service type"""
    print("\n🔍 Testing service type filtering...")
    
    # Test filtering by hospital type
    print("Testing hospital filter...")
    url = f"{BASE_URL}/services/"
    params = {
        'service_type': 'hospital'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Healthcare: {data['summary']['healthcare_centers_count']}")
            
            # Check if filters were applied
            filters = data['summary']['filters_applied']
            print(f"   - Service type filter: {filters['service_type']}")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test filtering by bus type
    print("\nTesting bus filter...")
    params = {
        'service_type': 'bus'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_location_filtering():
    """Test filtering services by location criteria"""
    print("\n🔍 Testing location filtering...")
    
    # Test neighborhood filter only
    print("Testing neighborhood filter...")
    url = f"{BASE_URL}/services/"
    params = {
        'neighborhood': 'Downtown'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            
            # Check if filters were applied
            filters = data['summary']['filters_applied']
            print(f"   - Neighborhood filter: {filters['neighborhood']}")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    
    # Test city and state filter
    print("\nTesting city and state filter...")
    params = {
        'city': 'Toronto',
        'state': 'ON'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            
            # Check if filters were applied
            filters = data['summary']['filters_applied']
            print(f"   - City filter: {filters['city']}")
            print(f"   - State filter: {filters['state']}")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_coordinate_filtering():
    """Test filtering services by coordinates"""
    print("\n🔍 Testing coordinate filtering...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'latitude': '43.6532',
        'longitude': '-79.3832',
        'radius_km': '3'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services within 3km")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            print(f"   - Commercial: {data['summary']['commercial_centers_count']}")
            print(f"   - Education: {data['summary']['education_centers_count']}")
            print(f"   - Leisure: {data['summary']['leisure_centers_count']}")
            print(f"   - Healthcare: {data['summary']['healthcare_centers_count']}")
            
            # Check if coordinate filters were applied
            filters = data['summary']['filters_applied']
            print(f"   - Latitude filter: {filters['latitude']}")
            print(f"   - Longitude filter: {filters['longitude']}")
            print(f"   - Radius filter: {filters['radius_km']}km")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_distance_filtering():
    """Test filtering services by maximum distance"""
    print("\n🔍 Testing distance filtering...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'latitude': '43.6532',
        'longitude': '-79.3832',
        'radius_km': '10',
        'max_distance': '2'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services within 2km")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            print(f"   - Commercial: {data['summary']['commercial_centers_count']}")
            print(f"   - Education: {data['summary']['education_centers_count']}")
            print(f"   - Leisure: {data['summary']['leisure_centers_count']}")
            print(f"   - Healthcare: {data['summary']['healthcare_centers_count']}")
            
            # Check if distance filter was applied
            filters = data['summary']['filters_applied']
            print(f"   - Max distance filter: {filters['max_distance']}km")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_address_filtering():
    """Test filtering services by address criteria"""
    print("\n🔍 Testing address filtering...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'city': 'Toronto',
        'state': 'ON',
        'service_type': 'school'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Education: {data['summary']['education_centers_count']}")
            
            # Check if address filters were applied
            filters = data['summary']['filters_applied']
            print(f"   - City filter: {filters['city']}")
            print(f"   - State filter: {filters['state']}")
            print(f"   - Service type filter: {filters['service_type']}")
            
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_combined_filtering():
    """Test multiple filters combined"""
    print("\n🔍 Testing combined filtering...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'neighborhood': 'Downtown',
        'service_type': 'shopping',
        'city': 'Toronto'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Commercial: {data['summary']['commercial_centers_count']}")
            
            # Check all filters applied
            filters = data['summary']['filters_applied']
            print(f"\n📍 All Filters Applied:")
            for key, value in filters.items():
                if value:  # Only show non-empty filters
                    print(f"   {key}: {value}")
                    
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_coordinate_combined_filtering():
    """Test coordinate-based filtering with service type"""
    print("\n🔍 Testing coordinate + service type filtering...")
    
    url = f"{BASE_URL}/services/"
    params = {
        'latitude': '43.6532',
        'longitude': '-79.3832',
        'service_type': 'bus',
        'max_distance': '2'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['summary']['total_services']} total services")
            print(f"   - Transport: {data['summary']['transport_centers_count']}")
            
            # Check all filters applied
            filters = data['summary']['filters_applied']
            print(f"\n📍 All Filters Applied:")
            for key, value in filters.items():
                if value:  # Only show non-empty filters
                    print(f"   {key}: {value}")
                    
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_filter_validation():
    """Test filter parameter validation"""
    print("\n🔍 Testing filter validation...")
    
    # Test invalid max_distance
    print("Testing invalid max_distance...")
    url = f"{BASE_URL}/services/"
    params = {
        'latitude': '43.6532',
        'longitude': '-79.3832',
        'max_distance': 'invalid'
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 400:
            data = response.json()
            print(f"✅ Correctly returned error: {data['error']}")
        else:
            print(f"❌ Expected 400, got {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def main():
    """Run all tests"""
    print("🚀 Starting Service Search API Tests")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/listings/")
        if response.status_code != 200:
            print("❌ Server not responding. Make sure Django is running on localhost:8000")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to server. Make sure Django is running on localhost:8000")
        return
    
    print("✅ Server is running and responding")
    
    # Run tests
    test_no_filters()
    test_service_type_filtering()
    test_location_filtering()
    test_coordinate_filtering()
    test_distance_filtering()
    test_combined_filtering()
    test_coordinate_combined_filtering()
    test_filter_validation()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\n💡 Tips:")
    print("   - Make sure you have data in your database")
    print("   - Check the Django admin panel for service data")
    print("   - Use the API documentation for more details")
    print("   - All parameters are now optional filters")
    print("   - Try different filter combinations for better results")

if __name__ == "__main__":
    main()
