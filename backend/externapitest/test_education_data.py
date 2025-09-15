#!/usr/bin/env python3
"""
Test script for education center data
This script tests the education data structure without importing
"""

import json
from pathlib import Path

def test_education_data_structure():
    """Test the structure of education center JSON files"""
    data_dir = Path(__file__).parent.parent / 'data'
    file_path = data_dir / 'education_center_generated.json'
    
    if not file_path.exists():
        print("❌ Education center file not found")
        return
    
    print("🧪 Testing education center data structure...")
    print("=" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Check structure
        if 'features' in data:
            features = data['features']
            if isinstance(features, dict) and '0' in features:
                features = features['0']
            
            print(f"✅ Found {len(features)} education centers")
            
            # Show sample data structure
            if features:
                sample = features[0]
                print(f"\n📋 Sample education center structure:")
                print(f"  Name: {sample.get('properties', {}).get('name', 'N/A')}")
                print(f"  Place ID: {sample.get('properties', {}).get('place_id', 'N/A')}")
                print(f"  Categories: {sample.get('properties', {}).get('categories', [])}")
                print(f"  Operator: {sample.get('properties', {}).get('operator', 'N/A')}")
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
                
                # Analyze education types
                print(f"\n🎓 Education Type Analysis:")
                education_types = {}
                for feature in features[:50]:  # Check first 50 for analysis
                    props = feature.get('properties', {})
                    categories = props.get('categories', [])
                    
                    # Find education type from categories
                    ed_type = 'unknown'
                    for category in categories:
                        if category.startswith('education.'):
                            ed_type = category.replace('education.', '')
                            break
                    
                    education_types[ed_type] = education_types.get(ed_type, 0) + 1
                
                for ed_type, count in sorted(education_types.items()):
                    print(f"  {ed_type}: {count}")
                
                # Analyze operators
                print(f"\n🏫 Operator Analysis:")
                operators = {}
                for feature in features[:50]:
                    props = feature.get('properties', {})
                    operator = props.get('operator', 'Unknown')
                    operators[operator] = operators.get(operator, 0) + 1
                
                for operator, count in sorted(operators.items()):
                    print(f"  {operator}: {count}")
                
                # Check for missing data
                print(f"\n⚠️  Data Quality Check:")
                missing_names = sum(1 for f in features if not f.get('properties', {}).get('name'))
                missing_place_ids = sum(1 for f in features if not f.get('properties', {}).get('place_id'))
                missing_coords = sum(1 for f in features if not f.get('geometry', {}).get('coordinates'))
                
                print(f"  Missing names: {missing_names}")
                print(f"  Missing place IDs: {missing_place_ids}")
                print(f"  Missing coordinates: {missing_coords}")
                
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
                
        else:
            print("❌ No features found in the data")
            
    except Exception as e:
        print(f"❌ Error reading file: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    """Main function"""
    test_education_data_structure()

if __name__ == "__main__":
    main()








