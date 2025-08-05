#!/usr/bin/env python3
"""
Quick debug script to test validation function
"""

import asyncio
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.agents.tools.search_tools import validate_search_filters_tool
from src.models.property import SearchFilters

async def test_validation():
    """Test the validation function directly"""
    
    print("Testing validation function...")
    
    # Create test filters
    filters = SearchFilters(
        min_price=500000,
        max_price=400000,  # Invalid: min > max
        page=1,
        page_size=10,
        detail="simple"
    )
    
    print(f"Test filters: {filters}")
    
    # Call validation function
    try:
        result = await validate_search_filters_tool(filters)
        print(f"Validation result: {result}")
        print(f"Result type: {type(result)}")
        print(f"Is valid: {result.is_valid}")
        print(f"Errors: {result.errors}")
        
    except Exception as e:
        print(f"Error during validation: {e}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_validation())
