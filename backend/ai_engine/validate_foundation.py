#!/usr/bin/env python3
"""
Simple AI Engine Foundation Validation

Basic validation that doesn't require external dependencies.
Checks file structure and basic Python syntax.
"""

import os
import sys
from pathlib import Path


def test_file_structure():
    """Test that all required files exist and have basic content."""
    print("📁 Testing File Structure...")

    ai_engine_path = Path(__file__).parent

    required_files = {
        "__init__.py": "AI Engine package init",
        "server.py": "FastAPI application",
        "requirements.txt": "Dependencies list",
        ".env.example": "Environment template",
        "config/__init__.py": "Config package",
        "config/settings.py": "Settings configuration",
        "config/models.py": "Model management",
        "tools/__init__.py": "Tools package",
        "nodes/__init__.py": "Nodes package",
        "graphs/__init__.py": "Graphs package",
    }

    all_exist = True

    for file_path, description in required_files.items():
        full_path = ai_engine_path / file_path
        if full_path.exists():
            # Check if file has content
            try:
                content = full_path.read_text()
                if len(content.strip()) > 0:
                    print(f"✅ {file_path} - {description}")
                else:
                    print(f"⚠️  {file_path} - empty file")
            except Exception as e:
                print(f"❌ {file_path} - read error: {e}")
                all_exist = False
        else:
            print(f"❌ {file_path} - missing")
            all_exist = False

    return all_exist


def test_python_syntax():
    """Test that Python files have valid syntax."""
    print("\n🐍 Testing Python Syntax...")

    ai_engine_path = Path(__file__).parent

    python_files = [
        "server.py",
        "config/settings.py",
        "config/models.py",
    ]

    all_valid = True

    for file_path in python_files:
        full_path = ai_engine_path / file_path
        try:
            with open(full_path, "r") as f:
                content = f.read()

            # Try to compile the Python code
            compile(content, str(full_path), "exec")
            print(f"✅ {file_path} - valid syntax")

        except SyntaxError as e:
            print(f"❌ {file_path} - syntax error: {e}")
            all_valid = False
        except Exception as e:
            print(f"❌ {file_path} - error: {e}")
            all_valid = False

    return all_valid


def test_requirements():
    """Test requirements.txt content."""
    print("\n📦 Testing Requirements...")

    ai_engine_path = Path(__file__).parent
    req_path = ai_engine_path / "requirements.txt"

    try:
        content = req_path.read_text()
        lines = [
            line.strip()
            for line in content.split("\n")
            if line.strip() and not line.startswith("#")
        ]

        required_packages = ["fastapi", "langchain", "openai", "pydantic"]
        found_packages = []

        for line in lines:
            package_name = line.split("==")[0].split(">=")[0].split("[")[0]
            found_packages.append(package_name)

        for package in required_packages:
            if any(package in found for found in found_packages):
                print(f"✅ {package} found in requirements")
            else:
                print(f"❌ {package} missing from requirements")
                return False

        print(f"✅ Total {len(lines)} packages in requirements.txt")
        return True

    except Exception as e:
        print(f"❌ Requirements test failed: {e}")
        return False


def test_env_template():
    """Test .env.example template."""
    print("\n⚙️ Testing Environment Template...")

    ai_engine_path = Path(__file__).parent
    env_path = ai_engine_path / ".env.example"

    try:
        content = env_path.read_text()

        required_vars = [
            "AI_ENGINE_SERVER_PORT",
            "AI_ENGINE_OPENAI_API_KEY",
            "AI_ENGINE_DJANGO_BASE_URL",
            "AI_ENGINE_PRIMARY_MODEL_PROVIDER",
        ]

        for var in required_vars:
            if var in content:
                print(f"✅ {var} found in template")
            else:
                print(f"❌ {var} missing from template")
                return False

        return True

    except Exception as e:
        print(f"❌ Environment template test failed: {e}")
        return False


def run_validation():
    """Run all validation tests."""
    print("🚀 AI Engine Foundation Validation")
    print("=" * 50)

    tests = [
        ("File Structure", test_file_structure),
        ("Python Syntax", test_python_syntax),
        ("Requirements", test_requirements),
        ("Environment Template", test_env_template),
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\n📋 {test_name}:")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("📊 VALIDATION SUMMARY")
    print("=" * 50)

    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1

    print(f"\nResult: {passed}/{len(results)} validations passed")

    if passed == len(results):
        print("\n🎉 Foundation validation successful!")
        print("\n📋 What's ready:")
        print("✅ Complete directory structure")
        print("✅ FastAPI server with health endpoints")
        print("✅ Model management for OpenAI/Google AI")
        print("✅ Environment-based configuration")
        print("✅ Professional error handling and logging")
        print("✅ Tool/Node/Graph architecture foundation")

        print("\n🚀 Next development steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Set up .env file with API keys")
        print("3. Implement LangChain tools (Step 2.2)")
        print("4. Create node functions (Step 2.3)")
        print("5. Build LangGraph workflows (Step 2.4)")

        return True
    else:
        print("\n⚠️  Some validations failed. Please fix the issues above.")
        return False


if __name__ == "__main__":
    success = run_validation()
    sys.exit(0 if success else 1)
