#!/usr/bin/env python3
"""
AI Engine Foundation Test Script

Tests the basic functionality of the AI Engine without requiring API keys.
Validates server startup, configuration loading, and basic health checks.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add AI Engine to Python path
ai_engine_path = Path(__file__).parent
sys.path.insert(0, str(ai_engine_path))

# Test imports
try:
    from config.settings import get_settings, setup_logging, validate_environment
    from config.models import ModelManager, ModelProvider

    print("✅ All imports successful")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)


async def test_configuration():
    """Test configuration loading and validation."""
    print("\n🔧 Testing Configuration...")

    try:
        # Test settings loading
        settings = get_settings()
        print(f"✅ Settings loaded - Server: {settings.server_url}")
        print(f"✅ Primary provider: {settings.primary_model_provider}")
        print(f"✅ Debug mode: {settings.is_development}")

        # Test logging setup
        setup_logging()
        print("✅ Logging configured")

        return True

    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False


async def test_model_manager():
    """Test model manager initialization (without API keys)."""
    print("\n🤖 Testing Model Manager...")

    try:
        # Create model manager instance
        manager = ModelManager()
        print("✅ Model manager created")

        # Test that it handles missing API keys gracefully
        initialized = await manager.initialize()

        if not initialized:
            print("⚠️  Model manager not fully initialized (expected without API keys)")
            print("✅ Graceful handling of missing API keys")
        else:
            print("✅ Model manager initialized successfully")

        # Test health status
        health = manager.get_health_status()
        print(f"✅ Health status retrieved: {health['initialized']}")

        return True

    except Exception as e:
        print(f"❌ Model manager test failed: {e}")
        return False


async def test_server_imports():
    """Test FastAPI server imports and basic setup."""
    print("\n🌐 Testing Server Imports...")

    try:
        # Import server components
        from server import app, settings

        print("✅ FastAPI app imported")

        # Check app configuration
        print(f"✅ App title: {app.title}")
        print(f"✅ App version: {app.version}")
        print(f"✅ Debug mode: {settings.debug}")

        # Test route existence
        routes = [route.path for route in app.routes]
        expected_routes = ["/", "/health", "/ai/generate", "/ai/providers"]

        for route in expected_routes:
            if route in routes:
                print(f"✅ Route {route} found")
            else:
                print(f"❌ Route {route} missing")
                return False

        return True

    except Exception as e:
        print(f"❌ Server import test failed: {e}")
        return False


def test_file_structure():
    """Test that all required files exist."""
    print("\n📁 Testing File Structure...")

    required_files = [
        "__init__.py",
        "server.py",
        "requirements.txt",
        ".env.example",
        "config/__init__.py",
        "config/settings.py",
        "config/models.py",
        "tools/__init__.py",
        "nodes/__init__.py",
        "graphs/__init__.py",
    ]

    all_exist = True

    for file_path in required_files:
        full_path = ai_engine_path / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} missing")
            all_exist = False

    return all_exist


async def run_all_tests():
    """Run all foundation tests."""
    print("🚀 AI Engine Foundation Test Suite")
    print("=" * 50)

    tests = [
        ("File Structure", test_file_structure),
        ("Configuration", test_configuration),
        ("Model Manager", test_model_manager),
        ("Server Imports", test_server_imports),
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name} test...")
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()

            results.append((test_name, result))

        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)

    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1

    print(f"\nOverall: {passed}/{len(results)} tests passed")

    if passed == len(results):
        print("🎉 All tests passed! AI Engine foundation is ready!")
        return True
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return False


if __name__ == "__main__":
    # Change to AI Engine directory
    os.chdir(ai_engine_path)

    # Run tests
    success = asyncio.run(run_all_tests())

    if success:
        print("\n🚀 Next steps:")
        print("1. Set up .env file with your API keys")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Start server: python server.py")
        print("4. Test endpoints: http://localhost:8001/health")
        sys.exit(0)
    else:
        sys.exit(1)
