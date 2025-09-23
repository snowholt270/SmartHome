#!/usr/bin/env python3
"""
Standalone script to run the JSON import with Django setup
"""

import os
import sys
import django

# Add the project directory to Python path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smarthome.settings')
django.setup()

# Now import and run the import function
from core.management.commands.load_json_to_db import import_data

if __name__ == "__main__":
    print("🚀 Starting JSON import...")
    
    # Define the JSON files to import
    json_files = [
        "data/realistic_ca_1000_listings_parts/realistic_ca_1000_listings_part1.json",
        "data/realistic_ca_1000_listings_parts/realistic_ca_1000_listings_part2.json",
        "data/realistic_ca_1000_listings_parts/realistic_ca_1000_listings_part3.json",
        "data/realistic_ca_1000_listings_parts/realistic_ca_1000_listings_part4.json"
    ]
    
    total_files = len(json_files)
    
    for i, file_path in enumerate(json_files, 1):
        print(f"\n📁 Processing file {i}/{total_files}: {file_path}")
        
        # Check if file exists
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            continue
            
        try:
            import_data(file_path)
            print(f"✅ Successfully imported: {file_path}")
        except Exception as e:
            print(f"❌ Error importing {file_path}: {e}")
            import traceback
            traceback.print_exc()
            continue

    print("\n🎉 Import process completed!") 