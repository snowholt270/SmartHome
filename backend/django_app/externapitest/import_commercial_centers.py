#!/usr/bin/env python3
"""
Commercial Center Data Import Script
This script imports commercial center data from GeoJSON files into the Django database.
It handles various types of commercial establishments like shops, restaurants, malls, etc.
"""

import os
import sys
import json
import django
from pathlib import Path
from decimal import Decimal
from datetime import datetime

# Add the backend directory to Python path and set up Django
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))
os.chdir(str(backend_path))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smarthome.settings')
django.setup()

# Import Django models after setup
from core.models import Commercial_Center, Address, MapData

def safe_float(value):
    """Safely convert value to float"""
    try:
        return float(value) if value else None
    except (ValueError, TypeError):
        return None

def extract_commercial_type(properties):
    """Extract commercial type from various sources in the data"""
    # Try to get commercial type from different sources
    commercial_type = None
    
    # Check commercial.type field
    if properties.get('commercial', {}).get('type'):
        commercial_type = properties['commercial']['type']
    
    # Check shop field from raw data
    elif properties.get('datasource', {}).get('raw', {}).get('shop'):
        commercial_type = properties['datasource']['raw']['shop']
    
    # Check categories for commercial types
    elif properties.get('categories'):
        categories = properties['categories']
        for category in categories:
            if category.startswith('commercial.'):
                commercial_type = category.replace('commercial.', '')
                break
    
    # Check amenity field from raw data
    elif properties.get('datasource', {}).get('raw', {}).get('amenity'):
        commercial_type = properties['datasource']['raw']['amenity']
    
    return commercial_type or 'general'

def extract_center_type(properties):
    """Extract the type of commercial center"""
    categories = properties.get('categories', [])
    
    # Check for specific center types
    if 'commercial.shopping_mall' in categories:
        return 'shopping_mall'
    elif 'commercial.supermarket' in categories:
        return 'supermarket'
    elif 'commercial.department_store' in categories:
        return 'department_store'
    elif 'commercial.food_and_drink' in categories:
        return 'food_and_drink'
    elif 'commercial.clothing' in categories:
        return 'clothing'
    elif 'commercial.health_and_beauty' in categories:
        return 'health_and_beauty'
    elif 'commercial.pet' in categories:
        return 'pet_shop'
    elif 'commercial.outdoor_and_sport' in categories:
        return 'outdoor_and_sport'
    elif 'commercial.books' in categories:
        return 'books'
    elif 'commercial.discount_store' in categories:
        return 'discount_store'
    elif 'commercial.convenience' in categories:
        return 'convenience'
    elif 'commercial.smoking' in categories:
        return 'smoking'
    else:
        return 'general'

def import_commercial_center_data(file_path):
    """Import commercial center data from GeoJSON file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Handle the specific structure of the commercial data
    if 'features' in data:
        features = data['features']
        if isinstance(features, dict) and '0' in features:
            # Handle the specific structure where features is a dict with '0' key
            features = features['0']
        
        print(f"📊 Found {len(features)} commercial centers to import")
        
        success_count = 0
        update_count = 0
        skip_count = 0
        error_count = 0
        
        for i, feature in enumerate(features, 1):
            try:
                properties = feature.get('properties', {})
                geometry = feature.get('geometry', {})
                
                # Extract basic information
                name = properties.get('name', '')
                place_id = properties.get('place_id', '')
                
                if not place_id:
                    print(f"  ⚠️  Skipping {i}: No place_id found")
                    skip_count += 1
                    continue
                
                print(f"Processing {i}/{len(features)}: {name or 'Unnamed'}")
                
                # Extract commercial type information
                commercial_type = extract_commercial_type(properties)
                center_type = extract_center_type(properties)
                
                # Extract contact and business information
                website = properties.get('website', '')
                opening_hours = properties.get('opening_hours', '')
                contact_phone = properties.get('contact', {}).get('phone', '')
                brand = properties.get('brand', '')
                operator = properties.get('operator', '')
                
                # Extract categories
                categories = properties.get('categories', [])
                
                # Create or get MapData
                coordinates = geometry.get('coordinates', [])
                if len(coordinates) >= 2:
                    longitude = safe_float(coordinates[0])
                    latitude = safe_float(coordinates[1])
                    
                    map_data_obj, created = MapData.objects.get_or_create(
                        place_id=place_id,
                        defaults={
                            'latitude': latitude,
                            'longitude': longitude,
                            'point': f"{latitude},{longitude}"
                        }
                    )
                else:
                    map_data_obj = None
                
                # Create or get Address
                address_data = {
                    'street_name': properties.get('street', ''),
                    'street_number': properties.get('housenumber', ''),
                    'city': properties.get('city', ''),
                    'state': properties.get('state', ''),
                    'country': properties.get('country', ''),
                    'zip_code': properties.get('postcode', ''),
                    'neighborhood': properties.get('neighbourhood', ''),
                    'district': properties.get('district', ''),
                    'area': properties.get('suburb', ''),
                    'major_intersection': properties.get('formatted', '')
                }
                
                # Create a unique address key
                address_key = f"{address_data['street_number']}_{address_data['street_name']}_{address_data['city']}_{address_data['state']}"
                
                address_obj, created = Address.objects.get_or_create(
                    address_key=address_key,
                    defaults=address_data
                )
                
                # Create Commercial_Center object
                commercial_obj, created = Commercial_Center.objects.get_or_create(
                    place_id=place_id,
                    defaults={
                        'name': name,
                        'commercial_type': commercial_type,
                        'center_type': center_type,
                        'website': website,
                        'opening_hours': opening_hours,
                        'contact_phone': contact_phone,
                        'brand': brand,
                        'operator': operator,
                        'categories': categories,
                        'map_data': map_data_obj,
                        'address': address_obj
                    }
                )
                
                if created:
                    print(f"  ✅ Created: {name}")
                    success_count += 1
                else:
                    print(f"  🔄 Updated: {name}")
                    update_count += 1
                    
            except Exception as e:
                print(f"  ❌ Error processing commercial center {i}: {str(e)}")
                error_count += 1
                continue
        
        print(f"\n📊 Import Summary:")
        print(f"  ✅ Successfully imported: {success_count}")
        print(f"  🔄 Updated existing records: {update_count}")
        print(f"  ⚠️  Skipped (no changes): {skip_count}")
        print(f"  ❌ Errors: {error_count}")
        print(f"  📁 Total processed: {len(features)}")
        
        return success_count, update_count, skip_count, error_count
    
    else:
        print("❌ No features found in the data file")
        return 0, 0, 0, 0

def main():
    """Main function to run the import"""
    print("🏪 Commercial Center Data Import Tool")
    print("=" * 60)
    
    # Default file path
    default_file = "data/comerc_center_generated.json"
    
    print(f"🚀 Starting commercial center data import...")
    print(f"📁 Reading from: {default_file}")
    
    if not os.path.exists(default_file):
        print(f"❌ File not found: {default_file}")
        return
    
    try:
        success, updates, skips, errors = import_commercial_center_data(default_file)
        
        if errors == 0:
            print("✅ Commercial center data import completed successfully!")
        else:
            print(f"⚠️  Import completed with {errors} errors")
            
    except Exception as e:
        print(f"❌ Import failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()








