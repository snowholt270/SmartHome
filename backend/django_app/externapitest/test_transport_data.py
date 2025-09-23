#!/usr/bin/env python3
"""
Test script for transport center data
This script tests the transport data structure without importing
"""

import json
from pathlib import Path

def test_transport_data_structure():
    """Test the structure of transport center JSON files"""
    data_dir = Path(__file__).parent.parent / 'data'
    file_path = data_dir / 'transport_center_generated_all_with_postcodes.json'
    
    if not file_path.exists():
        print("❌ Transport center file not found")
        return
    
    print("🧪 Testing transport center data structure...")
    print("=" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Check structure
        if 'features' in data:
            features = data['features']
            if isinstance(features, dict) and '0' in features:
                features = features['0']
            
            print(f"✅ Features found: {len(features)}")
            
            # Check first few features structure
            for i in range(min(3, len(features))):
                feature = features[i]
                properties = feature.get('properties', {})
                geometry = feature.get('geometry', {})
                
                print(f"\n📊 Sample {i+1}:")
                print(f"  Name: {properties.get('name', 'N/A')}")
                print(f"  Stop Ref: {properties.get('ref', 'N/A')}")
                print(f"  Address: {properties.get('street', 'N/A')}, {properties.get('city', 'N/A')}")
                print(f"  Categories: {properties.get('categories', [])}")
                print(f"  Website: {properties.get('website', 'N/A')}")
                print(f"  Place ID: {properties.get('place_id', 'N/A')}")
                
                # Check coordinates
                coordinates = geometry.get('coordinates', [])
                if coordinates:
                    print(f"  Coordinates: {coordinates[0]}, {coordinates[1]}")
                
                # Check transport-specific data
                if 'datasource' in properties:
                    datasource = properties['datasource']
                    if isinstance(datasource, dict) and 'raw' in datasource:
                        raw_data = datasource['raw']
                        if isinstance(raw_data, dict):
                            print(f"  Transport Type: {raw_data.get('highway', 'N/A')}")
                            print(f"  Public Transport: {raw_data.get('public_transport', 'N/A')}")
                            print(f"  Route Ref: {raw_data.get('route_ref', 'N/A')}")
                            print(f"  Operator: {raw_data.get('operator', 'N/A')}")
                            print(f"  Amenities:")
                            print(f"    - Bench: {raw_data.get('bench', 'N/A')}")
                            print(f"    - Shelter: {raw_data.get('shelter', 'N/A')}")
                            print(f"    - Lighting: {raw_data.get('lit', 'N/A')}")
                            print(f"    - Bin: {raw_data.get('bin', 'N/A')}")
                            print(f"    - Tactile Paving: {raw_data.get('tactile_paving', 'N/A')}")
                            print(f"    - Departures Board: {raw_data.get('departures_board', 'N/A')}")
        
        else:
            print(f"❌ No features found")
            
    except Exception as e:
        print(f"❌ Error reading transport center file: {e}")


def test_data_access_pattern():
    """Test the data access pattern you mentioned in your loop"""
    data_dir = Path(__file__).parent.parent / 'data'
    file_path = data_dir / 'transport_center_generated_all_with_postcodes.json'
    
    if not file_path.exists():
        print("❌ Transport center file not found")
        return
    
    print("\n🔍 Testing data access pattern...")
    print("=" * 60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Simulate your loop pattern
        if 'features' in data and '0' in data['features']:
            features = data['features']['0']
            print(f"📊 Total features: {len(features)}")
            
            # Test first 3 items using your pattern
            for i in range(min(3, len(features))):
                print(f"\n📍 Item {i}:")
                properties = features[i]['properties']
                print(f"  Name: {properties.get('name', 'N/A')}")
                print(f"  Ref: {properties.get('ref', 'N/A')}")
                print(f"  Street: {properties.get('street', 'N/A')}")
                print(f"  City: {properties.get('city', 'N/A')}")
                print(f"  Postcode: {properties.get('postcode', 'N/A')}")
                print(f"  Categories: {properties.get('categories', [])}")
                
                # Test datasource access
                if 'datasource' in properties:
                    datasource = properties['datasource']
                    if 'raw' in datasource:
                        raw = datasource['raw']
                        print(f"  Raw Data Keys: {list(raw.keys())}")
                        print(f"  Highway: {raw.get('highway', 'N/A')}")
                        print(f"  Route Ref: {raw.get('route_ref', 'N/A')}")
                        print(f"  Operator: {raw.get('operator', 'N/A')}")
        
    except Exception as e:
        print(f"❌ Error testing data access pattern: {e}")


def main():
    """Main test function"""
    print("🧪 Transport Center Data Test Suite")
    print("=" * 70)
    
    test_transport_data_structure()
    test_data_access_pattern()
    
    print(f"\n✅ All tests completed!")


if __name__ == "__main__":
    main()








