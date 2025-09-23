#!/usr/bin/env python3
"""
Leisure Center Data Import Script
This script imports leisure center data from GeoJSON files into the Django database.
It handles various types of recreational facilities like parks, sports centres, playgrounds, etc.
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
from core.models import LeisureCenter, Address, MapData

def safe_float(value):
    """Safely convert value to float"""
    try:
        return float(value) if value else None
    except (ValueError, TypeError):
        return None

def safe_decimal(value):
    """Safely convert value to Decimal"""
    try:
        return Decimal(str(value)) if value else None
    except (ValueError, TypeError, InvalidOperation):
        return None

def extract_leisure_type(properties):
    """Extract leisure type from categories"""
    categories = properties.get('categories', [])
    
    # Check for specific leisure types
    if 'leisure.park' in categories:
        return 'park'
    elif 'leisure.sports_centre' in categories:
        return 'sports_centre'
    elif 'leisure.playground' in categories:
        return 'playground'
    elif 'leisure.fitness_centre' in categories:
        return 'fitness_centre'
    elif 'leisure.swimming_pool' in categories:
        return 'swimming_pool'
    elif 'leisure.golf_course' in categories:
        return 'golf_course'
    elif 'leisure.tennis_court' in categories:
        return 'tennis_court'
    elif 'leisure.basketball_court' in categories:
        return 'basketball_court'
    elif 'leisure.skate_park' in categories:
        return 'skate_park'
    elif 'leisure.bowling_alley' in categories:
        return 'bowling_alley'
    elif 'leisure.cinema' in categories:
        return 'cinema'
    elif 'leisure.theatre' in categories:
        return 'theatre'
    elif 'leisure.museum' in categories:
        return 'museum'
    elif 'leisure.art_gallery' in categories:
        return 'art_gallery'
    elif 'leisure.library' in categories:
        return 'library'
    else:
        return 'general'

def extract_facility_category(properties):
    """Extract facility category based on leisure type and name"""
    leisure_type = extract_leisure_type(properties)
    name = properties.get('name', '').lower()
    
    # Determine if indoor, outdoor, or mixed
    if leisure_type in ['park', 'playground', 'golf_course', 'tennis_court', 'basketball_court', 'skate_park']:
        return 'outdoor'
    elif leisure_type in ['fitness_centre', 'bowling_alley', 'cinema', 'theatre', 'museum', 'art_gallery', 'library']:
        return 'indoor'
    elif leisure_type in ['sports_centre', 'swimming_pool']:
        return 'mixed'
    else:
        return 'general'

def extract_age_groups(properties):
    """Extract age groups from name and categories"""
    name = properties.get('name', '').lower()
    categories = properties.get('categories', [])
    
    # Check for specific age group indicators
    if 'senior' in name or 'adult' in name:
        return 'adults'
    elif 'children' in name or 'kids' in name or 'youth' in name:
        return 'children'
    elif 'family' in name or 'all ages' in name:
        return 'all_ages'
    elif 'senior' in name:
        return 'seniors'
    else:
        return 'all_ages'

def extract_activities(properties):
    """Extract available activities from leisure type and name"""
    leisure_type = extract_leisure_type(properties)
    name = properties.get('name', '').lower()
    
    activities = []
    
    # Add activities based on leisure type
    if leisure_type == 'park':
        activities.extend(['walking', 'picnicking', 'relaxation'])
    elif leisure_type == 'sports_centre':
        activities.extend(['fitness_training', 'sports', 'exercise'])
    elif leisure_type == 'playground':
        activities.extend(['children_play', 'swinging', 'climbing'])
    elif leisure_type == 'fitness_centre':
        activities.extend(['gym_workout', 'cardio', 'strength_training'])
    elif leisure_type == 'swimming_pool':
        activities.extend(['swimming', 'aqua_fitness', 'diving'])
    elif leisure_type == 'golf_course':
        activities.extend(['golf', 'putting', 'driving_range'])
    elif leisure_type == 'tennis_court':
        activities.extend(['tennis', 'racquet_sports'])
    elif leisure_type == 'basketball_court':
        activities.extend(['basketball', 'team_sports'])
    elif leisure_type == 'skate_park':
        activities.extend(['skateboarding', 'rollerblading', 'bmx'])
    elif leisure_type == 'bowling_alley':
        activities.extend(['bowling', 'arcade_games'])
    elif leisure_type == 'cinema':
        activities.extend(['movie_watching', 'entertainment'])
    elif leisure_type == 'theatre':
        activities.extend(['live_performances', 'cultural_events'])
    elif leisure_type == 'museum':
        activities.extend(['exhibitions', 'educational_tours', 'cultural_learning'])
    elif leisure_type == 'art_gallery':
        activities.extend(['art_viewing', 'exhibitions', 'cultural_events'])
    elif leisure_type == 'library':
        activities.extend(['reading', 'study', 'educational_programs'])
    
    return activities

def import_leisure_center_data(file_path):
    """Import leisure center data from GeoJSON file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Handle the specific structure of the leisure data
    if 'features' in data:
        features = data['features']
        if isinstance(features, dict) and '0' in features:
            # Handle the specific structure where features is a dict with '0' key
            features = features['0']
        
        print(f"🎯 Found {len(features)} leisure centers to import")
        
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
                
                # Extract leisure type information
                leisure_type = extract_leisure_type(properties)
                facility_category = extract_facility_category(properties)
                age_groups = extract_age_groups(properties)
                activities = extract_activities(properties)
                
                # Extract contact and operational information
                website = properties.get('website', '')
                opening_hours = properties.get('opening_hours', '')
                contact_phone = properties.get('contact', {}).get('phone', '')
                contact_email = properties.get('contact', {}).get('email', '')
                operator = properties.get('operator', '')
                
                # Extract categories and facilities
                categories = properties.get('categories', [])
                facilities = properties.get('facilities', {})
                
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
                
                # Create LeisureCenter object
                leisure_obj, created = LeisureCenter.objects.get_or_create(
                    place_id=place_id,
                    defaults={
                        'name': name,
                        'leisure_type': leisure_type,
                        'facility_category': facility_category,
                        'age_groups': age_groups,
                        'activities': activities,
                        'website': website,
                        'opening_hours': opening_hours,
                        'contact_phone': contact_phone,
                        'contact_email': contact_email,
                        'operator': operator,
                        'categories': categories,
                        'facilities': facilities,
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
                print(f"  ❌ Error processing leisure center {i}: {str(e)}")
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
    print("🎯 Leisure Center Data Import Tool")
    print("=" * 60)
    
    # Default file path
    default_file = "data/leisure_center_generated.json"
    
    print(f"🚀 Starting leisure center data import...")
    print(f"📁 Reading from: {default_file}")
    
    if not os.path.exists(default_file):
        print(f"❌ File not found: {default_file}")
        return
    
    try:
        success, updates, skips, errors = import_leisure_center_data(default_file)
        
        if errors == 0:
            print("✅ Leisure center data import completed successfully!")
        else:
            print(f"⚠️  Import completed with {errors} errors")
            
    except Exception as e:
        print(f"❌ Import failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()








