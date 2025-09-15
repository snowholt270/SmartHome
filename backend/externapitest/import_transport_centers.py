#!/usr/bin/env python3
"""
Transport Center Data Import Script
This script imports transport center data from GeoJSON files into the Django database.
It handles public transport stops, bus stations, and other transport facilities.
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
from core.models import TransportCenter, Address, MapData


def safe_float(value):
    """Safely convert value to float"""
    try:
        return float(value) if value else None
    except (ValueError, TypeError):
        return None


def safe_bool(value):
    """Safely convert value to boolean"""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ['true', '1', 'yes', 'y']
    return False


def extract_transport_type(properties):
    """Extract transport type from categories or datasource"""
    transport_type = None
    
    # Try to get from categories
    if 'categories' in properties:
        categories = properties['categories']
        if isinstance(categories, list):
            for category in categories:
                if category.startswith('public_transport.'):
                    transport_type = category.replace('public_transport.', '')
                    break
                elif category == 'public_transport':
                    transport_type = 'general'
    
    # Try to get from datasource.raw
    if not transport_type and 'datasource' in properties:
        datasource = properties['datasource']
        if isinstance(datasource, dict) and 'raw' in datasource:
            raw_data = datasource['raw']
            if isinstance(raw_data, dict):
                if 'highway' in raw_data:
                    transport_type = raw_data['highway']
                elif 'public_transport' in raw_data:
                    transport_type = raw_data['public_transport']
    
    return transport_type or 'unknown'


def create_or_get_address(properties):
    """Create or get Address object"""
    address_obj, created = Address.objects.get_or_create(
        street_name=properties.get('street', ''),
        street_number='',  # Transport stops usually don't have house numbers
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
            'address_key': f"{properties.get('street', '')}_{properties.get('city', '')}"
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


def extract_amenities(properties):
    """Extract transport stop amenities from datasource.raw"""
    amenities = {}
    
    if 'datasource' in properties:
        datasource = properties['datasource']
        if isinstance(datasource, dict) and 'raw' in datasource:
            raw_data = datasource['raw']
            if isinstance(raw_data, dict):
                amenities = {
                    'has_bench': safe_bool(raw_data.get('bench')),
                    'has_shelter': safe_bool(raw_data.get('shelter')),
                    'has_lighting': safe_bool(raw_data.get('lit')),
                    'has_bin': safe_bool(raw_data.get('bin')),
                    'has_tactile_paving': safe_bool(raw_data.get('tactile_paving')),
                    'has_departures_board': safe_bool(raw_data.get('departures_board')),
                }
    
    return amenities


def import_transport_data(file_path):
    """Import transport center data from GeoJSON file"""
    print(f"📁 Reading transport data from: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File not found at {file_path}")
        return
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON format in {file_path}: {e}")
        return
    
    # Handle the specific structure of the transport data
    if 'features' in data:
        features = data['features']
        if isinstance(features, dict) and '0' in features:
            # Handle the specific structure where features is nested under '0'
            features = features['0']
    else:
        print("❌ No features found in the data")
        return
    
    print(f"📊 Found {len(features)} transport centers to import")
    
    imported_count = 0
    updated_count = 0
    skipped_count = 0
    error_count = 0
    
    for i, feature in enumerate(features):
        try:
            properties = feature.get('properties', {})
            geometry = feature.get('geometry', {})
            
            stop_name = properties.get('name', 'Unknown')
            print(f"Processing {i+1}/{len(features)}: {stop_name}")
            
            # Extract transport type
            transport_type = extract_transport_type(properties)
            
            # Create or get Address object
            address_obj, address_created = create_or_get_address(properties)
            
            # Create or get MapData object
            map_data_obj, map_created = create_or_get_map_data(properties, geometry)
            
            # Extract amenities
            amenities = extract_amenities(properties)
            
            # Extract route information
            route_ref = ''
            if 'datasource' in properties:
                datasource = properties['datasource']
                if isinstance(datasource, dict) and 'raw' in datasource:
                    raw_data = datasource['raw']
                    if isinstance(raw_data, dict):
                        route_ref = raw_data.get('route_ref', '')
            
            # Prepare transport center data
            transport_data = {
                'transport_type': transport_type,
                'name': properties.get('name', ''),
                'stop_ref': properties.get('ref', ''),
                'place_id': properties.get('place_id', ''),
                'website': properties.get('website', ''),
                'categories': properties.get('categories', []),
                'operator': properties.get('operator', ''),
                'network': properties.get('network', ''),
                'route_ref': route_ref,
                'map_data': map_data_obj,
                'address': address_obj,
                **amenities  # Unpack amenities
            }
            
            # Create or update TransportCenter object
            transport_obj, created = TransportCenter.objects.get_or_create(
                place_id=properties.get('place_id', ''),
                defaults=transport_data
            )
            
            if created:
                imported_count += 1
                print(f"  ✅ Created: {transport_obj.name}")
            else:
                # Update existing record with new data
                for key, value in transport_data.items():
                    if key not in ['map_data', 'address']:  # Don't update relationships
                        setattr(transport_obj, key, value)
                transport_obj.save()
                updated_count += 1
                print(f"  🔄 Updated: {transport_obj.name}")
                
        except Exception as e:
            print(f"  ❌ Error processing transport center {i+1}: {e}")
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


def main():
    """Main function to run the import"""
    print("🚌 Transport Center Data Import Tool")
    print("=" * 60)
    
    # Import from the specific transport center file
    file_path = "data/transport_center_generated.json"
    
    print(f"🚀 Starting transport center data import...")
    print(f"📁 Reading from: {file_path}")
    
    try:
        import_transport_data(file_path)
        print("✅ Transport center data import completed successfully!")
    except FileNotFoundError:
        print(f"❌ Error: File not found at {file_path}")
        print("💡 Make sure the file path is correct and the file exists")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()








