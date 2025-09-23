#!/usr/bin/env python3
"""
AI Engine Tools Validation Script

This script validates that all AI Engine tools are properly implemented
and can be imported and instantiated correctly.

Author: Nariman Jafari
Date: September 14, 2025
"""

import sys
import asyncio
import logging
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def test_tool_imports():
    """Test that all tools can be imported successfully."""
    print("🔧 Testing tool imports...")

    try:
        # Set test environment variables to avoid validation errors
        import os

        os.environ["AI_ENGINE_OPENAI_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_DJANGO_INTERNAL_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_PRIMARY_MODEL_PROVIDER"] = "auto"  # Skip validation

        # Test property tools
        from ai_engine.tools.property_tools import (
            search_properties,
            get_property_details,
            search_properties_by_location,
            calculate_affordability,
            get_property_market_summary,
        )

        print("✅ Property tools imported successfully")

        # Test database tools
        from ai_engine.tools.database_tools import (
            fetch_user_preferences,
            save_search_history,
            get_user_profile,
            update_user_preferences,
            get_search_history,
        )

        print("✅ Database tools imported successfully")

        # Test recommendation tools
        from ai_engine.tools.recommendation_tools import (
            generate_recommendations,
            analyze_user_behavior,
            calculate_property_score,
        )

        print("✅ Recommendation tools imported successfully")

        # Test package-level imports
        from ai_engine.tools import (
            search_properties as pkg_search,
            generate_recommendations as pkg_recommend,
        )

        print("✅ Package-level imports working")

        return True

    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error during import: {e}")
        return False


async def test_tool_instantiation():
    """Test that tools can be instantiated and basic functionality works."""
    print("\n🛠️  Testing tool instantiation...")

    try:
        # Set test environment variables
        import os

        os.environ["AI_ENGINE_OPENAI_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_DJANGO_INTERNAL_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_PRIMARY_MODEL_PROVIDER"] = "auto"

        from ai_engine.tools.property_tools import calculate_affordability
        from ai_engine.tools.recommendation_tools import (
            analyze_user_behavior,
            calculate_property_score,
        )

        # Test affordability calculation (doesn't require API)
        print("Testing affordability calculation...")
        result = await calculate_affordability.ainvoke(
            {
                "property_price": 400000,
                "annual_income": 80000,
                "down_payment": 80000,
                "interest_rate": 6.5,
                "loan_term": 30,
            }
        )

        print(f"Affordability result: {result[:200]}...")  # Debug output

        if "💰" in result and "Affordability" in result:
            print("✅ Affordability calculation working")
        else:
            print("❌ Affordability calculation failed")
            print(f"Expected: '💰 **Affordability Analysis**', Got: {result[:100]}...")
            return False

        # Test behavior analysis with empty data
        print("Testing behavior analysis...")
        result = await analyze_user_behavior.ainvoke({"search_history": []})

        print(f"Behavior result: {result[:200]}...")  # Debug output

        if "📊" in result and "No Search History" in result:
            print("✅ Behavior analysis working")
        else:
            print("❌ Behavior analysis failed")
            print(f"Expected: '📊 **No Search History:**', Got: {result[:100]}...")
            return False

        # Test property score calculation with sample data
        print("Testing property score calculation...")
        sample_property = {
            "mls_number": "TEST123",
            "list_price": 450000,
            "address": {"city": "Austin", "state": "TX"},
            "details": {
                "num_bedrooms": 3,
                "num_bathrooms_half": 2.5,
                "property_type": "Single Family",
            },
        }

        sample_preferences = {
            "budget": {"min": 400000, "max": 500000},
            "favorite_cities": ["Austin"],
        }

        result = await calculate_property_score.ainvoke(
            {"property_data": sample_property, "user_preferences": sample_preferences}
        )

        print(f"Score result: {result[:200]}...")  # Debug output

        if "📊 **Property Compatibility Analysis**" in result:
            print("✅ Property score calculation working")
        else:
            print("❌ Property score calculation failed")
            return False

        return True

    except Exception as e:
        print(f"❌ Error during tool instantiation: {e}")
        return False


def test_configuration():
    """Test that configuration and dependencies are properly set up."""
    print("\n⚙️  Testing configuration...")

    try:
        # Set test environment variables
        import os

        os.environ["AI_ENGINE_OPENAI_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_DJANGO_INTERNAL_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_PRIMARY_MODEL_PROVIDER"] = "auto"

        from ai_engine.config.settings import get_settings
        from ai_engine.config.models import ModelManager

        # Test settings
        settings = get_settings()
        print(f"✅ Settings loaded: {type(settings).__name__}")

        # Test model manager
        model_manager = ModelManager()
        print(f"✅ Model manager instantiated: {type(model_manager).__name__}")

        return True

    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


def test_langchain_integration():
    """Test LangChain tool integration."""
    print("\n🔗 Testing LangChain integration...")

    try:
        # Set test environment variables
        import os

        os.environ["AI_ENGINE_OPENAI_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_DJANGO_INTERNAL_API_KEY"] = "test-key"
        os.environ["AI_ENGINE_PRIMARY_MODEL_PROVIDER"] = "auto"

        from langchain_core.tools import tool
        from ai_engine.tools.property_tools import search_properties

        # Verify that our tools are proper LangChain tools
        if hasattr(search_properties, "name") and hasattr(
            search_properties, "description"
        ):
            print("✅ Tools have LangChain tool attributes")
        else:
            print("❌ Tools missing LangChain attributes")
            return False

        print(f"✅ Tool name: {search_properties.name}")
        print(f"✅ Tool description: {search_properties.description[:100]}...")

        return True

    except Exception as e:
        print(f"❌ LangChain integration error: {e}")
        return False


async def run_validation():
    """Run all validation tests."""
    print("🚀 Starting AI Engine Tools Validation\n")

    tests = [
        ("Tool Imports", test_tool_imports),
        ("Tool Instantiation", test_tool_instantiation),
        ("Configuration", test_configuration),
        ("LangChain Integration", test_langchain_integration),
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running: {test_name}")
        print(f"{'='*50}")

        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()

            results.append((test_name, result))

            if result:
                print(f"✅ {test_name} - PASSED")
            else:
                print(f"❌ {test_name} - FAILED")

        except Exception as e:
            print(f"❌ {test_name} - ERROR: {e}")
            results.append((test_name, False))

    # Summary
    print(f"\n{'='*50}")
    print("VALIDATION SUMMARY")
    print(f"{'='*50}")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:.<30} {status}")

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All validations passed! AI Engine tools are ready.")
        return True
    else:
        print("⚠️  Some validations failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(run_validation())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⏹️  Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)
