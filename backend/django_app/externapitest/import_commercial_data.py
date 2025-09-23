#!/usr/bin/env python3
"""
Commercial Data Import Script
This script imports commercial data from GeoJSON files into the Django database.
It can handle different commercial data formats and provides detailed logging.
"""

import os
import sys
import json
import django
from pathlib import Path
from decimal import Decimal
from datetime import datetime

# Add the backend directory to Python path and set up Django properly
backend_path = Path(__file__).parent.parent
sys.path.append(str(backend_path))

# Change to the backend directory to ensure Django can find settings
os.chdir(str(backend_path))

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smarthome.settings')
django.setup()

# Import Django models after setup
from core.models import Commercial, Address, MapData


def safe_float(value):
    """Safely convert value to float"""
    try:
        return float(value) if value else None
    except (ValueError, TypeError):
        return None


def safe_str(value, max_length=200):
    """Safely convert value to string with length limit"""
    if value is None:
        return ""
    str_value = str(value)
    return str_value[:max_length] if len(str_value) > max_length else str_value


def extract_commercial_type(properties):
    """Extract commercial type from various sources in properties"""
    commercial_type = None
    
    # Try to get from categories
    if 'categories' in properties:
        categories = properties['categories']
        if isinstance(categories, list):
            for category in categories:
                if category.startswith('commercial.'):
                    commercial_type = category.replace('commercial.', '')
                    break
    
    # Try to get from commercial.type
    if not commercial_type and 'commercial' in properties:
        commercial_data = properties['commercial']
        if isinstance(commercial_data, dict):
            commercial_type = commercial_data.get('type')
    
    # Try to get from shop type
    if not commercial_type and 'datasource' in properties:
        datasource = properties['datasource']
        if isinstance(datasource, dict) and 'raw' in datasource:
            raw_data = datasource['raw']
            if isinstance(raw_data, dict):
                commercial_type = raw_data.get('shop')
    
    return commercial_type


def create_or_get_address(properties):
    """Create or get Address object"""
    address_obj, created = Address.objects.get_or_create(
        street_name=properties.get('street', ''),
        street_number=properties.get('housenumber', ''),
        city=properties.get('city', ''),
        state=properties.get('state', ''),
        zip_code=properties.get('postcode', ''),
        country=properties.get('country', ''),
        defaults={
            'area': properties.get('district', ''),
            'neighborhood': properties.get('neighbourhood', ''),
            'street_direction': '',
            'street_suffix': '',
            'unit_number': '',
            'major_intersection': '',
            'community_code': '',
            'street_direction_prefix': '',
            'address_key': f"{properties.get('street', '')}_{properties.get('housenumber', '')}_{properties.get('city', '')}"
        }
    )
    return address_obj, created


def create_or_get_map_data(properties, geometry):
    """Create or get MapData object"""
    coordinates = geometry.get('coordinates', [])
    
    map_data_obj, created = MapData.objects.get_or_create(
        latitude=safe_float(properties.get('lat')),
        longitude=safe_float(properties.get('lon')),
        defaults={
            'point': f"POINT({coordinates[0] if len(coordinates) > 0 else 0} {coordinates[1] if len(coordinates) > 1 else 0})",
            'place_id': properties.get('place_id', '')
        }
    )
    return map_data_obj, created


def import_commercial_data(file_path):
    """Import commercial data from GeoJSON file"""
    print(f"📁 Reading commercial data from: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File not found at {file_path}")
        return
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON format in {file_path}: {e}")
        return
    
    # Handle the specific structure of the commercial data
    if 'features' in data:
        features = data['features']
        if isinstance(features, dict) and '0' in features:
            # Handle the specific structure where features is nested under '0'
            features = features['0']
    else:
        print("❌ No features found in the data")
        return
    
    print(f"📊 Found {len(features)} commercial properties to import")
    
    imported_count = 0
    updated_count = 0
    skipped_count = 0
    error_count = 0
    
    for i, feature in enumerate(features):
        try:
            properties = feature.get('properties', {})
            geometry = feature.get('geometry', {})
            
            business_name = properties.get('name', 'Unknown')
            print(f"Processing {i+1}/{len(features)}: {business_name}")
            
            # Extract commercial type
            commercial_type = extract_commercial_type(properties)
            
            # Create or get Address object
            address_obj, address_created = create_or_get_address(properties)
            
            # Create or get MapData object
            map_data_obj, map_created = create_or_get_map_data(properties, geometry)
            
            # Prepare commercial data
            commercial_data = {
                'commercial_type': commercial_type,
                'name': safe_str(properties.get('name'), 200),
                'map_data': map_data_obj,
                'address': address_obj,
                'website': safe_str(properties.get('website'), 500),
                'categories': properties.get('categories', []),
                'opening_hours': safe_str(properties.get('opening_hours'), 200),
                'contact_phone': safe_str(properties.get('contact', {}).get('phone', ''), 50),
                'brand': safe_str(properties.get('brand'), 200),
                'operator': safe_str(properties.get('operator'), 200),
                'business_type': commercial_type
            }
            
            # Create or update Commercial object
            commercial_obj, created = Commercial.objects.get_or_create(
                place_id=properties.get('place_id', ''),
                defaults=commercial_data
            )
            
            if created:
                imported_count += 1
                print(f"  ✅ Created: {commercial_obj.name}")
            else:
                # Update existing record with new data
                for key, value in commercial_data.items():
                    if key not in ['map_data', 'address']:  # Don't update relationships
                        setattr(commercial_obj, key, value)
                commercial_obj.save()
                updated_count += 1
                print(f"  🔄 Updated: {commercial_obj.name}")
                
        except Exception as e:
            print(f"  ❌ Error processing commercial property {i+1}: {e}")
            import traceback
            traceback.print_exc()
            error_count += 1
            continue
    
    print(f"\n📊 Import Summary:")
    print(f"  ✅ Successfully imported: {imported_count}")
    print(f"  🔄 Updated existing records: {updated_count}")
    print(f"  ⚠️  Skipped (no changes): {len(features) - imported_count - updated_count - error_count}")
    print(f"  ❌ Errors: {error_count}")
    print(f"  📁 Total processed: {len(features)}")


def import_multiple_files():
    """Import from multiple commercial data files"""
    data_dir = Path(__file__).parent.parent / 'data'
    
    # List of commercial data files to import
    commercial_files = [
        'comerc_center.json',
        'comerc_center_generated.json',
        'comerc_center_generated_all.json',
        'comerc_center_generated_all_with_postcodes.json'
    ]
    
    print("🚀 Starting commercial data import from multiple files...")
    
    for filename in commercial_files:
        file_path = data_dir / filename
        if file_path.exists():
            print(f"\n{'='*60}")
            print(f"📁 Processing: {filename}")
            print(f"{'='*60}")
            import_commercial_data(str(file_path))
        else:
            print(f"⚠️  File not found: {filename}")
    
    print(f"\n🎉 All commercial data imports completed!")


def main():
    """Main function to run the import"""
    print("🏢 Commercial Data Import Tool")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        # Import from specific file
        file_path = sys.argv[1]
        import_commercial_data(file_path)
    else:
        # Import from multiple files
        import_multiple_files()


if __name__ == "__main__":
    main()
