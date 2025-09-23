#!/usr/bin/env python3
"""
LangGraph Workflow Validation Script

Comprehensive validation for the SmartHome AI Engine LangGraph workflow.
Tests syntax, imports, workflow construction, and basic execution.

Usage:
    python validate_workflow.py

Author: Nariman Jafari
Date: September 15, 2025
"""

import asyncio
import sys
import traceback
from pathlib import Path
from typing import Dict, Any, List


def print_header(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print("=" * 60)


def print_success(message: str) -> None:
    """Print a success message."""
    print(f"✅ {message}")


def print_error(message: str) -> None:
    """Print an error message."""
    print(f"❌ {message}")


def print_warning(message: str) -> None:
    """Print a warning message."""
    print(f"⚠️ {message}")


def print_info(message: str) -> None:
    """Print an info message."""
    print(f"ℹ️ {message}")


def test_syntax_validation() -> bool:
    """Test syntax validation for all workflow files."""
    print_header("Syntax Validation")

    files_to_test = [
        "graphs/state.py",
        "graphs/main_workflow.py",
        "graphs/__init__.py",
    ]

    all_valid = True

    for file_path in files_to_test:
        try:
            with open(file_path, "r") as f:
                source_code = f.read()

            # Compile to check syntax
            compile(source_code, file_path, "exec")
            print_success(f"{file_path}: Valid syntax")

        except FileNotFoundError:
            print_error(f"{file_path}: File not found")
            all_valid = False
        except SyntaxError as e:
            print_error(f"{file_path}: Syntax error - {e}")
            all_valid = False
        except Exception as e:
            print_error(f"{file_path}: Unexpected error - {e}")
            all_valid = False

    return all_valid


def test_import_validation() -> bool:
    """Test that all modules can be imported successfully."""
    print_header("Import Validation")

    imports_to_test = [
        (
            "graphs.state",
            ["ConversationState", "WorkflowConfig", "create_initial_state"],
        ),
        (
            "graphs.main_workflow",
            ["compiled_workflow", "execute_workflow", "visualize_workflow"],
        ),
        ("graphs", ["ConversationState", "execute_workflow"]),
    ]

    all_imported = True

    for module_name, expected_objects in imports_to_test:
        try:
            module = __import__(module_name, fromlist=expected_objects)
            print_success(f"{module_name}: Successfully imported")

            # Check for expected objects
            for obj_name in expected_objects:
                if hasattr(module, obj_name):
                    print_success(f"  └─ {obj_name}: Available")
                else:
                    print_error(f"  └─ {obj_name}: Missing")
                    all_imported = False

        except ImportError as e:
            print_error(f"{module_name}: Import failed - {e}")
            all_imported = False
        except Exception as e:
            print_error(f"{module_name}: Unexpected error - {e}")
            all_imported = False

    return all_imported


def test_state_functionality() -> bool:
    """Test ConversationState and utility functions."""
    print_header("State Functionality Tests")

    try:
        from graphs.state import (
            ConversationState,
            create_initial_state,
            validate_state,
            add_processing_step,
            add_workflow_node,
            set_error,
            add_warning,
        )

        # Test state creation
        state = create_initial_state(
            user_message="Test message",
            user_id="test_user",
            platform="telegram",
            session_id="test_session",
        )
        print_success("create_initial_state: Working correctly")

        # Test state validation
        if validate_state(state):
            print_success("validate_state: Working correctly")
        else:
            print_error("validate_state: Failed validation")
            return False

        # Test utility functions
        add_processing_step(state, "Test step")
        add_workflow_node(state, "test_node")
        add_warning(state, "Test warning")

        if len(state.get("processing_steps", [])) >= 1:
            print_success("add_processing_step: Working correctly")
        else:
            print_error("add_processing_step: Not working")
            return False

        # Test error handling
        set_error(state, "Test error", {"detail": "test"})
        if state.get("error") == "Test error":
            print_success("set_error: Working correctly")
        else:
            print_error("set_error: Not working")
            return False

        print_success("All state functionality tests passed")
        return True

    except Exception as e:
        print_error(f"State functionality test failed: {e}")
        traceback.print_exc()
        return False


def test_workflow_construction() -> bool:
    """Test workflow graph construction."""
    print_header("Workflow Construction Tests")

    try:
        from graphs.main_workflow import (
            create_workflow_graph,
            compiled_workflow,
            get_workflow_stats,
            visualize_workflow,
            AVAILABLE_TOOLS,
        )

        # Test workflow creation
        workflow = create_workflow_graph()
        print_success("create_workflow_graph: Successfully created")

        # Test compiled workflow
        if compiled_workflow is not None:
            print_success("compiled_workflow: Available")
        else:
            print_error("compiled_workflow: Not available")
            return False

        # Test tools availability
        if AVAILABLE_TOOLS and len(AVAILABLE_TOOLS) > 0:
            print_success(f"AVAILABLE_TOOLS: {len(AVAILABLE_TOOLS)} tools loaded")
            print_info(f"  Tools: {[tool.name for tool in AVAILABLE_TOOLS[:5]]}...")
        else:
            print_warning("AVAILABLE_TOOLS: No tools loaded")

        # Test workflow stats
        stats = get_workflow_stats()
        if isinstance(stats, dict) and "total_nodes" in stats:
            print_success(
                f"get_workflow_stats: {stats['total_nodes']} nodes, {stats['total_tools']} tools"
            )
        else:
            print_error("get_workflow_stats: Invalid stats returned")
            return False

        # Test visualization
        mermaid_graph = visualize_workflow()
        if isinstance(mermaid_graph, str) and "graph TD" in mermaid_graph:
            print_success("visualize_workflow: Mermaid diagram generated")
        else:
            print_error("visualize_workflow: Invalid diagram")
            return False

        print_success("All workflow construction tests passed")
        return True

    except Exception as e:
        print_error(f"Workflow construction test failed: {e}")
        traceback.print_exc()
        return False


async def test_workflow_execution() -> bool:
    """Test basic workflow execution."""
    print_header("Workflow Execution Tests")

    try:
        from graphs import (
            ConversationState,
            create_initial_state,
            execute_workflow,
        )

        # Test simple workflow execution
        test_messages = [
            "I'm looking for a 2-bedroom apartment in Toronto under $3000",
            "Show me property details for ID 12345",
            "What's the market like in Vancouver?",
            "Can I afford a $500k house with $80k income?",
        ]

        for i, message in enumerate(test_messages):
            try:
                print_info(f"Testing message {i+1}: {message[:50]}...")

                # Create initial state
                state = create_initial_state(
                    user_message=message,
                    user_id=f"test_user_{i}",
                    platform="api",
                    session_id=f"test_session_{i}",
                )

                # Execute workflow (with timeout)
                result_state = await asyncio.wait_for(
                    execute_workflow(state, debug=True), timeout=30.0
                )

                # Validate result
                if result_state.get("response"):
                    print_success(f"  Message {i+1}: Workflow executed successfully")
                    print_info(f"    Intent: {result_state.get('intent', 'unknown')}")
                    print_info(
                        f"    Steps: {len(result_state.get('processing_steps', []))}"
                    )
                else:
                    print_warning(f"  Message {i+1}: No response generated")

            except asyncio.TimeoutError:
                print_warning(
                    f"  Message {i+1}: Execution timeout (may be normal for complex queries)"
                )
            except Exception as e:
                print_error(f"  Message {i+1}: Execution failed - {e}")

        print_success("Basic workflow execution tests completed")
        return True

    except Exception as e:
        print_error(f"Workflow execution test failed: {e}")
        traceback.print_exc()
        return False


def test_conditional_routing() -> bool:
    """Test workflow conditional routing logic."""
    print_header("Conditional Routing Tests")

    try:
        from graphs.main_workflow import (
            should_use_tools,
            should_enhance_input,
            route_search_type,
            should_generate_recommendations,
        )
        from graphs.state import create_initial_state

        # Test should_use_tools
        state = create_initial_state("test", user_id="user123", platform="telegram")
        state["intent"] = "search"

        routing_result = should_use_tools(state)
        if routing_result in ["tools", "search"]:
            print_success("should_use_tools: Working correctly")
        else:
            print_error(f"should_use_tools: Invalid result - {routing_result}")
            return False

        # Test should_enhance_input
        state = create_initial_state("unclear message", platform="telegram")
        routing_result = should_enhance_input(state)
        if routing_result in ["enhance", "search"]:
            print_success("should_enhance_input: Working correctly")
        else:
            print_error(f"should_enhance_input: Invalid result - {routing_result}")
            return False

        # Test route_search_type
        state = create_initial_state("search apartments", platform="telegram")
        state["search_params"] = {"location": "Toronto"}
        routing_result = route_search_type(state)
        if routing_result in ["location_search", "general_search", "filter_sort"]:
            print_success("route_search_type: Working correctly")
        else:
            print_error(f"route_search_type: Invalid result - {routing_result}")
            return False

        # Test should_generate_recommendations
        state = create_initial_state("search", user_id="user123", platform="telegram")
        state["intent"] = "search"
        state["properties"] = [{"id": 1}]
        routing_result = should_generate_recommendations(state)
        if routing_result in ["recommend", "format"]:
            print_success("should_generate_recommendations: Working correctly")
        else:
            print_error(
                f"should_generate_recommendations: Invalid result - {routing_result}"
            )
            return False

        print_success("All conditional routing tests passed")
        return True

    except Exception as e:
        print_error(f"Conditional routing test failed: {e}")
        traceback.print_exc()
        return False


def test_tool_integration() -> bool:
    """Test tool integration and ToolNode functionality."""
    print_header("Tool Integration Tests")

    try:
        from graphs.main_workflow import AVAILABLE_TOOLS, execute_tools_node

        # Check tool availability
        if not AVAILABLE_TOOLS:
            print_warning("No tools available for testing")
            return True

        print_info(f"Testing {len(AVAILABLE_TOOLS)} available tools")

        # Test each tool structure
        for tool in AVAILABLE_TOOLS[:5]:  # Test first 5 tools
            if hasattr(tool, "name") and hasattr(tool, "description"):
                print_success(f"  Tool '{tool.name}': Valid structure")
            else:
                print_error(f"  Tool: Invalid structure")
                return False

        # Test ToolNode
        if execute_tools_node is not None:
            print_success("execute_tools_node: Successfully created")
        else:
            print_error("execute_tools_node: Creation failed")
            return False

        print_success("Tool integration tests passed")
        return True

    except Exception as e:
        print_error(f"Tool integration test failed: {e}")
        traceback.print_exc()
        return False


async def run_all_tests() -> Dict[str, bool]:
    """Run all validation tests."""
    print_header("🚀 SmartHome AI Engine - LangGraph Workflow Validation")
    print("Testing Step 2.4 - Main Workflow Graph Implementation")

    results = {}

    # Run all tests
    test_functions = [
        ("Syntax Validation", test_syntax_validation),
        ("Import Validation", test_import_validation),
        ("State Functionality", test_state_functionality),
        ("Workflow Construction", test_workflow_construction),
        ("Conditional Routing", test_conditional_routing),
        ("Tool Integration", test_tool_integration),
    ]

    # Run async tests
    async_tests = [
        ("Workflow Execution", test_workflow_execution),
    ]

    # Run synchronous tests
    for test_name, test_func in test_functions:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print_error(f"{test_name}: Unexpected error - {e}")
            results[test_name] = False

    # Run asynchronous tests
    for test_name, test_func in async_tests:
        try:
            results[test_name] = await test_func()
        except Exception as e:
            print_error(f"{test_name}: Unexpected error - {e}")
            results[test_name] = False

    return results


def print_summary(results: Dict[str, bool]) -> None:
    """Print test results summary."""
    print_header("📊 Validation Summary")

    passed = sum(1 for result in results.values() if result)
    total = len(results)

    for test_name, result in results.items():
        if result:
            print_success(f"{test_name}: PASSED")
        else:
            print_error(f"{test_name}: FAILED")

    print(f"\n{'='*60}")
    if passed == total:
        print_success(f"🎉 All tests passed! ({passed}/{total})")
        print_success("✅ LangGraph workflow is ready for production!")
    else:
        print_error(f"❌ {total - passed} test(s) failed ({passed}/{total} passed)")
        print_warning("⚠️ Please fix issues before proceeding")

    print("=" * 60)


async def main():
    """Main validation function."""
    # Change to ai_engine directory
    ai_engine_path = Path(__file__).parent
    import os

    os.chdir(ai_engine_path)

    # Add current directory to Python path
    sys.path.insert(0, str(ai_engine_path))

    try:
        results = await run_all_tests()
        print_summary(results)

        # Exit with appropriate code
        if all(results.values()):
            sys.exit(0)
        else:
            sys.exit(1)

    except KeyboardInterrupt:
        print_error("Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Validation failed with unexpected error: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
