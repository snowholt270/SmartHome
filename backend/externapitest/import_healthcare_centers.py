#!/usr/bin/env python3
"""
Healthcare Center Data Import Script
This script imports healthcare center data from GeoJSON files into the Django database.
It handles various types of medical facilities like hospitals, clinics, pharmacies, dentists, etc.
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
from core.models import HealthcareCenter, Address, MapData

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

def extract_healthcare_type(properties):
    """Extract healthcare type from categories"""
    categories = properties.get('categories', [])
    
    # Check for specific healthcare types
    if 'healthcare.pharmacy' in categories:
        return 'pharmacy'
    elif 'healthcare.dentist' in categories:
        return 'dentist'
    elif 'healthcare.hospital' in categories:
        return 'hospital'
    elif 'healthcare.clinic' in categories:
        return 'clinic'
    elif 'healthcare.doctor' in categories:
        return 'doctor_office'
    elif 'healthcare.physiotherapist' in categories:
        return 'physiotherapist'
    elif 'healthcare.optometrist' in categories:
        return 'optometrist'
    elif 'healthcare.chiropractor' in categories:
        return 'chiropractor'
    elif 'healthcare.psychologist' in categories:
        return 'psychologist'
    elif 'healthcare.psychiatrist' in categories:
        return 'psychiatrist'
    elif 'healthcare.emergency' in categories:
        return 'emergency_room'
    elif 'healthcare.urgent_care' in categories:
        return 'urgent_care'
    elif 'healthcare.laboratory' in categories:
        return 'laboratory'
    elif 'healthcare.imaging' in categories:
        return 'imaging_center'
    elif 'healthcare.nursing_home' in categories:
        return 'nursing_home'
    elif 'healthcare.rehabilitation' in categories:
        return 'rehabilitation_center'
    else:
        return 'general_healthcare'

def extract_facility_category(properties):
    """Extract facility category based on healthcare type"""
    healthcare_type = extract_healthcare_type(properties)
    name = properties.get('name', '').lower()
    
    # Determine facility category
    if healthcare_type in ['hospital', 'emergency_room']:
        return 'emergency'
    elif healthcare_type in ['clinic', 'doctor_office', 'urgent_care']:
        return 'primary_care'
    elif healthcare_type in ['dentist', 'optometrist', 'chiropractor', 'physiotherapist']:
        return 'specialized'
    elif healthcare_type in ['pharmacy', 'laboratory', 'imaging_center']:
        return 'support_services'
    elif healthcare_type in ['nursing_home', 'rehabilitation_center']:
        return 'long_term_care'
    elif healthcare_type in ['psychologist', 'psychiatrist']:
        return 'mental_health'
    else:
        return 'general'

def extract_services(properties):
    """Extract available medical services from healthcare type and name"""
    healthcare_type = extract_healthcare_type(properties)
    name = properties.get('name', '').lower()
    
    services = []
    
    # Add services based on healthcare type
    if healthcare_type == 'pharmacy':
        services.extend(['prescription_dispensing', 'over_the_counter_medications', 'medication_counseling'])
    elif healthcare_type == 'dentist':
        services.extend(['dental_exams', 'cleanings', 'fillings', 'root_canals', 'extractions'])
    elif healthcare_type == 'hospital':
        services.extend(['emergency_care', 'surgery', 'inpatient_care', 'diagnostic_services'])
    elif healthcare_type == 'clinic':
        services.extend(['general_consultations', 'preventive_care', 'minor_procedures'])
    elif healthcare_type == 'doctor_office':
        services.extend(['primary_care', 'health_checkups', 'chronic_disease_management'])
    elif healthcare_type == 'physiotherapist':
        services.extend(['physical_therapy', 'rehabilitation', 'pain_management'])
    elif healthcare_type == 'optometrist':
        services.extend(['eye_exams', 'vision_correction', 'contact_lens_fitting'])
    elif healthcare_type == 'chiropractor':
        services.extend(['spinal_adjustments', 'musculoskeletal_treatment', 'wellness_care'])
    elif healthcare_type == 'psychologist':
        services.extend(['therapy', 'counseling', 'mental_health_assessment'])
    elif healthcare_type == 'psychiatrist':
        services.extend(['psychiatric_evaluation', 'medication_management', 'therapy'])
    elif healthcare_type == 'emergency_room':
        services.extend(['emergency_care', 'trauma_treatment', 'critical_care'])
    elif healthcare_type == 'urgent_care':
        services.extend(['urgent_medical_attention', 'minor_injuries', 'illness_treatment'])
    elif healthcare_type == 'laboratory':
        services.extend(['blood_tests', 'urine_tests', 'pathology_services'])
    elif healthcare_type == 'imaging_center':
        services.extend(['x_rays', 'mri_scans', 'ct_scans', 'ultrasounds'])
    elif healthcare_type == 'nursing_home':
        services.extend(['long_term_care', 'nursing_care', 'rehabilitation'])
    elif healthcare_type == 'rehabilitation_center':
        services.extend(['physical_therapy', 'occupational_therapy', 'speech_therapy'])
    
    return services

def extract_specialties(properties):
    """Extract medical specialties from healthcare type and name"""
    healthcare_type = extract_healthcare_type(properties)
    name = properties.get('name', '').lower()
    
    specialties = []
    
    # Add specialties based on healthcare type
    if healthcare_type == 'dentist':
        if 'orthodontist' in name or 'braces' in name:
            specialties.append('orthodontics')
        if 'pediatric' in name or 'children' in name:
            specialties.append('pediatric_dentistry')
        if 'cosmetic' in name:
            specialties.append('cosmetic_dentistry')
        if 'surgery' in name:
            specialties.append('oral_surgery')
    elif healthcare_type == 'hospital':
        if 'cardiac' in name or 'heart' in name:
            specialties.append('cardiology')
        if 'cancer' in name or 'oncology' in name:
            specialties.append('oncology')
        if 'pediatric' in name or 'children' in name:
            specialties.append('pediatrics')
        if 'orthopedic' in name or 'bone' in name:
            specialties.append('orthopedics')
    elif healthcare_type == 'clinic':
        if 'women' in name or 'gynecology' in name:
            specialties.append('gynecology')
        if 'family' in name:
            specialties.append('family_medicine')
        if 'internal' in name:
            specialties.append('internal_medicine')
    
    return specialties

def import_healthcare_center_data(file_path):
    """Import healthcare center data from GeoJSON file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Handle the specific structure of the healthcare data
    if 'features' in data:
        features = data['features']
        if isinstance(features, dict) and '0' in features:
            # Handle the specific structure where features is a dict with '0' key
            features = features['0']
        
        print(f"🏥 Found {len(features)} healthcare centers to import")
        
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
                
                # Extract healthcare type information
                healthcare_type = extract_healthcare_type(properties)
                facility_category = extract_facility_category(properties)
                services = extract_services(properties)
                specialties = extract_specialties(properties)
                
                # Extract contact and operational information
                website = properties.get('website', '')
                opening_hours = properties.get('opening_hours', '')
                contact_phone = properties.get('contact', {}).get('phone', '')
                contact_email = properties.get('contact', {}).get('email', '')
                operator = properties.get('operator', '')
                
                # Extract categories and facilities
                categories = properties.get('categories', [])
                facilities = properties.get('facilities', {})
                
                # Determine emergency services and appointment requirements
                emergency_services = 'emergency' in facility_category or 'emergency' in name.lower()
                appointment_required = healthcare_type not in ['pharmacy', 'emergency_room', 'urgent_care']
                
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
                
                # Create HealthcareCenter object
                healthcare_obj, created = HealthcareCenter.objects.get_or_create(
                    place_id=place_id,
                    defaults={
                        'name': name,
                        'healthcare_type': healthcare_type,
                        'facility_category': facility_category,
                        'services': services,
                        'specialties': specialties,
                        'website': website,
                        'opening_hours': opening_hours,
                        'contact_phone': contact_phone,
                        'contact_email': contact_email,
                        'operator': operator,
                        'categories': categories,
                        'facilities': facilities,
                        'emergency_services': emergency_services,
                        'appointment_required': appointment_required,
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
                print(f"  ❌ Error processing healthcare center {i}: {str(e)}")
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
    print("🏥 Healthcare Center Data Import Tool")
    print("=" * 60)
    
    # Default file path
    default_file = "data/healthcare_center_generated.json"
    
    print(f"🚀 Starting healthcare center data import...")
    print(f"📁 Reading from: {default_file}")
    
    if not os.path.exists(default_file):
        print(f"❌ File not found: {default_file}")
        return
    
    try:
        success, updates, skips, errors = import_healthcare_center_data(default_file)
        
        if errors == 0:
            print("✅ Healthcare center data import completed successfully!")
        else:
            print(f"⚠️  Import completed with {errors} errors")
            
    except Exception as e:
        print(f"❌ Import failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()








