#!/usr/bin/env python3
"""
Education Center Data Import Script
This script imports education center data from GeoJSON files into the Django database.
It handles various types of educational institutions like schools, universities, libraries, etc.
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
from core.models import EducationCenter, Address, MapData

def safe_float(value):
    """Safely convert value to float"""
    try:
        return float(value) if value else None
    except (ValueError, TypeError):
        return None

def safe_int(value):
    """Safely convert value to integer"""
    try:
        return int(value) if value else None
    except (ValueError, TypeError):
        return None

def extract_education_type(properties):
    """Extract education type from categories"""
    categories = properties.get('categories', [])
    
    # Check for specific education types
    if 'education.university' in categories:
        return 'university'
    elif 'education.school' in categories:
        return 'school'
    elif 'education.library' in categories:
        return 'library'
    elif 'education.college' in categories:
        return 'college'
    elif 'education.kindergarten' in categories:
        return 'kindergarten'
    elif 'education.preschool' in categories:
        return 'preschool'
    elif 'education.training' in categories:
        return 'training'
    elif 'education.research' in categories:
        return 'research'
    else:
        return 'general'

def extract_institution_level(properties):
    """Extract institution level from categories and name"""
    categories = properties.get('categories', [])
    name = properties.get('name', '').lower()
    
    # Check for specific levels
    if 'education.university' in categories or 'university' in name:
        return 'post-secondary'
    elif 'education.college' in categories or 'college' in name:
        return 'post-secondary'
    elif 'education.school' in categories:
        if 'junior' in name or 'middle' in name:
            return 'secondary'
        elif 'high' in name or 'senior' in name:
            return 'secondary'
        elif 'elementary' in name or 'primary' in name:
            return 'primary'
        else:
            return 'school'
    elif 'education.kindergarten' in categories:
        return 'early-childhood'
    elif 'education.preschool' in categories:
        return 'early-childhood'
    elif 'education.library' in categories:
        return 'public-service'
    else:
        return 'general'

def extract_academic_focus(properties):
    """Extract academic focus from name and categories"""
    name = properties.get('name', '').lower()
    
    # Check for specific academic focuses
    if 'stem' in name or 'science' in name or 'technology' in name:
        return 'STEM'
    elif 'arts' in name or 'art' in name:
        return 'Arts'
    elif 'business' in name or 'commerce' in name:
        return 'Business'
    elif 'medical' in name or 'health' in name:
        return 'Health Sciences'
    elif 'engineering' in name:
        return 'Engineering'
    elif 'law' in name or 'legal' in name:
        return 'Law'
    elif 'education' in name or 'teacher' in name:
        return 'Education'
    elif 'library' in name:
        return 'General Education'
    else:
        return 'General'

def import_education_center_data(file_path):
    """Import education center data from GeoJSON file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Handle the specific structure of the education data
    if 'features' in data:
        features = data['features']
        if isinstance(features, dict) and '0' in features:
            # Handle the specific structure where features is a dict with '0' key
            features = features['0']
        
        print(f"📚 Found {len(features)} education centers to import")
        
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
                
                # Extract education type information
                education_type = extract_education_type(properties)
                institution_level = extract_institution_level(properties)
                academic_focus = extract_academic_focus(properties)
                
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
                
                # Create EducationCenter object
                education_obj, created = EducationCenter.objects.get_or_create(
                    place_id=place_id,
                    defaults={
                        'name': name,
                        'education_type': education_type,
                        'institution_level': institution_level,
                        'academic_focus': academic_focus,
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
                print(f"  ❌ Error processing education center {i}: {str(e)}")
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
    print("🎓 Education Center Data Import Tool")
    print("=" * 60)
    
    # Default file path
    default_file = "data/education_center_generated.json"
    
    print(f"🚀 Starting education center data import...")
    print(f"📁 Reading from: {default_file}")
    
    if not os.path.exists(default_file):
        print(f"❌ File not found: {default_file}")
        return
    
    try:
        success, updates, skips, errors = import_education_center_data(default_file)
        
        if errors == 0:
            print("✅ Education center data import completed successfully!")
        else:
            print(f"⚠️  Import completed with {errors} errors")
            
    except Exception as e:
        print(f"❌ Import failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()








