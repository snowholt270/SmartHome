#!/usr/bin/env python3
"""
Test script for commercial center data
This script tests the commercial data structure without importing
"""

import json
from pathlib import Path

def test_commercial_data_structure():
    """Test the structure of commercial center JSON files"""
    data_dir = Path(__file__).parent.parent / 'data'
    file_path = data_dir / 'comerc_center_generated_all_with_postcodes.json'
    
    if not file_path.exists():
        print("❌ Commercial center file not found")
        return
    
    print("🧪 Testing commercial center data structure...")
    print("=" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Check structure
        if 'features' in data:
            features = data['features']
            if isinstance(features, dict) and '0' in features:
                features = features['0']
            
            print(f"✅ Found {len(features)} commercial centers")
            
            # Show sample data structure
            if features:
                sample = features[0]
                print(f"\n📋 Sample commercial center structure:")
                print(f"  Name: {sample.get('properties', {}).get('name', 'N/A')}")
                print(f"  Place ID: {sample.get('properties', {}).get('place_id', 'N/A')}")
                print(f"  Categories: {sample.get('properties', {}).get('categories', [])}")
                print(f"  Commercial Type: {sample.get('properties', {}).get('commercial', {}).get('type', 'N/A')}")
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
                
                # Analyze commercial types
                print(f"\n🏪 Commercial Type Analysis:")
                commercial_types = {}
                for feature in features[:20]:  # Check first 20 for analysis
                    props = feature.get('properties', {})
                    comm_type = props.get('commercial', {}).get('type', 'unknown')
                    commercial_types[comm_type] = commercial_types.get(comm_type, 0) + 1
                
                for comm_type, count in sorted(commercial_types.items()):
                    print(f"  {comm_type}: {count}")
                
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
                
        else:
            print("❌ No features found in the data")
            
    except Exception as e:
        print(f"❌ Error reading file: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    """Main function"""
    test_commercial_data_structure()

if __name__ == "__main__":
    main()








