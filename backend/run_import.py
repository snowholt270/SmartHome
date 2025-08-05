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
    try:
        import_data("data/synthetic_1000_listings_unique.json")
        print("✅ Import completed successfully!")
    except Exception as e:
        print(f"❌ Error during import: {e}")
        import traceback
        traceback.print_exc() 