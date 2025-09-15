#!/usr/bin/env python3
"""
Test script for healthcare center data
This script tests the healthcare data structure without importing
"""

import json
from pathlib import Path

def test_healthcare_data_structure():
    """Test the structure of healthcare center JSON files"""
    data_dir = Path(__file__).parent.parent / 'data'
    file_path = data_dir / 'healthcare_center_generated.json'
    
    if not file_path.exists():
        print("❌ Healthcare center file not found")
        return
    
    print("🧪 Testing healthcare center data structure...")
    print("=" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Check structure
        if 'features' in data:
            features = data['features']
            if isinstance(features, dict) and '0' in features:
                features = features['0']
            
            print(f"✅ Found {len(features)} healthcare centers")
            
            # Show sample data structure
            if features:
                sample = features[0]
                print(f"\n📋 Sample healthcare center structure:")
                print(f"  Name: {sample.get('properties', {}).get('name', 'N/A')}")
                print(f"  Place ID: {sample.get('properties', {}).get('place_id', 'N/A')}")
                print(f"  Categories: {sample.get('properties', {}).get('categories', [])}")
                print(f"  Address: {sample.get('properties', {}).get('formatted', 'N/A')}")
                print(f"  Coordinates: {sample.get('geometry', {}).get('coordinates', 'N/A')}")
                
                # Show available fields
                properties = sample.get('properties', {})
                print(f"\n🔍 Available fields in properties:")
                for key in sorted(properties.keys()):
                    value = properties[key]
                    if isinstance(value, (str, int, float, bool)):
                        print(f"  {key}: {value}")
                    elif isinstance(value, list):
                        print(f"  {key}: {value[:3]}..." if len(value) > 3 else f"  {key}: {value}")
                    elif isinstance(value, dict):
                        print(f"  {key}: {dict(list(value.items())[:3])}...")
                
                # Analyze healthcare types
                print(f"\n🏥 Healthcare Type Analysis:")
                healthcare_types = {}
                for feature in features[:50]:  # Check first 50 for analysis
                    props = feature.get('properties', {})
                    categories = props.get('categories', [])
                    
                    # Find healthcare type from categories
                    healthcare_type = 'unknown'
                    for category in categories:
                        if category.startswith('healthcare.'):
                            healthcare_type = category.replace('healthcare.', '')
                            break
                    
                    healthcare_types[healthcare_type] = healthcare_types.get(healthcare_type, 0) + 1
                
                for healthcare_type, count in sorted(healthcare_types.items()):
                    print(f"  {healthcare_type}: {count}")
                
                # Analyze geographic distribution
                print(f"\n🌍 Geographic Distribution:")
                cities = {}
                provinces = {}
                for feature in features[:100]:  # Check first 100 for analysis
                    props = feature.get('properties', {})
                    city = props.get('city', 'Unknown')
                    state = props.get('state', 'Unknown')
                    
                    cities[city] = cities.get(city, 0) + 1
                    provinces[state] = provinces.get(state, 0) + 1
                
                print(f"  Top Cities:")
                for city, count in sorted(cities.items(), key=lambda x: x[1], reverse=True)[:5]:
                    print(f"    {city}: {count}")
                
                print(f"  Provinces/States:")
                for state, count in sorted(provinces.items()):
                    print(f"    {state}: {count}")
                
                # Check for missing data
                print(f"\n⚠️  Data Quality Check:")
                missing_names = sum(1 for f in features if not f.get('properties', {}).get('name'))
                missing_place_ids = sum(1 for f in features if not f.get('properties', {}).get('place_id'))
                missing_coords = sum(1 for f in features if not f.get('geometry', {}).get('coordinates'))
                missing_addresses = sum(1 for f in features if not f.get('properties', {}).get('street'))
                
                print(f"  Missing names: {missing_names}")
                print(f"  Missing place IDs: {missing_place_ids}")
                print(f"  Missing coordinates: {missing_coords}")
                print(f"  Missing street addresses: {missing_addresses}")
                
                if missing_names == 0 and missing_place_ids == 0 and missing_coords == 0:
                    print("  ✅ All required fields are present")
                else:
                    print("  ⚠️  Some required fields are missing")
                
                # Show facilities if available
                facilities_count = sum(1 for f in features if f.get('properties', {}).get('facilities'))
                if facilities_count > 0:
                    print(f"\n🏗️  Facilities Information:")
                    print(f"  Records with facilities: {facilities_count}")
                    
                    # Show sample facilities
                    for feature in features[:5]:
                        facilities = feature.get('properties', {}).get('facilities', {})
                        if facilities:
                            name = feature.get('properties', {}).get('name', 'Unknown')
                            print(f"    {name}: {facilities}")
                
                # Show contact information if available
                contact_count = sum(1 for f in features if f.get('properties', {}).get('contact'))
                if contact_count > 0:
                    print(f"\n📞 Contact Information:")
                    print(f"  Records with contact info: {contact_count}")
                    
                    # Show sample contact info
                    for feature in features[:5]:
                        contact = feature.get('properties', {}).get('contact', {})
                        if contact:
                            name = feature.get('properties', {}).get('name', 'Unknown')
                            print(f"    {name}: {contact}")
                
                # Show website information if available
                website_count = sum(1 for f in features if f.get('properties', {}).get('website'))
                if website_count > 0:
                    print(f"\n🌐 Website Information:")
                    print(f"  Records with websites: {website_count}")
                    
                    # Show sample websites
                    for feature in features[:5]:
                        website = feature.get('properties', {}).get('website', '')
                        if website:
                            name = feature.get('properties', {}).get('name', 'Unknown')
                            print(f"    {name}: {website}")
                
                # Analyze specific healthcare categories
                print(f"\n🔬 Healthcare Category Analysis:")
                category_counts = {}
                for feature in features[:100]:  # Check first 100 for analysis
                    props = feature.get('properties', {})
                    categories = props.get('categories', [])
                    
                    for category in categories:
                        if category.startswith('healthcare.'):
                            category_counts[category] = category_counts.get(category, 0) + 1
                
                for category, count in sorted(category_counts.items()):
                    print(f"  {category}: {count}")
                
        else:
            print("❌ No features found in the data")
            
    except Exception as e:
        print(f"❌ Error reading file: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    """Main function"""
    test_healthcare_data_structure()

if __name__ == "__main__":
    main()








