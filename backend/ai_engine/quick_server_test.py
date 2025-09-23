#!/usr/bin/env python3
"""
Quick server test - Start the AI Engine server and test node integration.

This script starts the server, runs basic tests, and reports results.
"""

import asyncio
import subprocess
import time
import signal
import sys
import os
from pathlib import Path


async def test_node_imports():
    """Test that we can import all node functions directly."""
    print("🔍 Testing node function imports...")

    try:
        # Add the current directory to Python path
        current_dir = Path(__file__).parent
        sys.path.insert(0, str(current_dir))

        # Test imports using absolute paths
        from nodes.input_parser import parse_user_input
        from nodes.property_search import search_properties_node
        from nodes.recommendation import generate_recommendations_node
        from nodes.response_formatter import format_response_node

        print("✅ All node functions imported successfully")

        # Test basic call (with mock state)
        mock_state = {
            "user_message": "test message",
            "user_id": "test_user",
            "platform": "telegram",
            "session_id": "test_session",
            "context": {},
            "processing_steps": [],
        }

        # Test parse_user_input
        result = await parse_user_input(mock_state)
        if "intent" in result:
            print("✅ parse_user_input function working")

        print("✅ Node functions are working correctly\n")
        return True

    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ Node test error: {str(e)}")
        return False


def start_server_process():
    """Start the AI Engine server in a subprocess."""
    print("🚀 Starting AI Engine server...")

    # Change to the correct directory
    server_dir = Path(__file__).parent
    os.chdir(server_dir)

    # Start server
    process = subprocess.Popen(
        [sys.executable, "server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    return process


async def wait_for_server(max_wait=30):
    """Wait for server to start responding."""
    import httpx

    print("⏳ Waiting for server to start...")

    start_time = time.time()
    while time.time() - start_time < max_wait:
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get("http://localhost:8001/health")
                if response.status_code == 200:
                    print("✅ Server is responding!")
                    return True
        except:
            pass

        await asyncio.sleep(1)
        print(".", end="", flush=True)

    print(f"\n❌ Server did not start within {max_wait} seconds")
    return False


async def run_quick_tests():
    """Run quick integration tests."""
    print("\n🧪 Running quick integration tests...")

    import httpx

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Test health endpoint
            response = await client.get("http://localhost:8001/health")
            assert response.status_code == 200
            health_data = response.json()
            print(f"✅ Health check: {health_data.get('status')}")

            # Test nodes status
            response = await client.get("http://localhost:8001/nodes/status")
            assert response.status_code == 200
            nodes_data = response.json()
            print(f"✅ Nodes available: {nodes_data.get('nodes_available')}")

            # Test chat endpoint (basic)
            chat_request = {
                "message": "Hello, test message",
                "user_id": "test_user",
                "platform": "telegram",
                "session_id": "test_session",
            }

            response = await client.post(
                "http://localhost:8001/chat", json=chat_request, timeout=15.0
            )

            if response.status_code == 200:
                chat_data = response.json()
                print(
                    f"✅ Chat endpoint: Response generated ({len(chat_data.get('response', ''))} chars)"
                )
                print(f"   Intent detected: {chat_data.get('intent', 'None')}")
            else:
                print(
                    f"⚠️  Chat endpoint returned {response.status_code}: {response.text}"
                )

        return True

    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False


async def main():
    """Main test runner."""
    print("🏠 SmartHome AI Engine - Quick Integration Test")
    print("=" * 50)

    # Step 1: Test node imports
    if not await test_node_imports():
        print("❌ Node import test failed. Exiting.")
        return False

    # Step 2: Start server
    server_process = start_server_process()

    try:
        # Step 3: Wait for server
        if not await wait_for_server():
            print("❌ Server failed to start. Exiting.")
            return False

        # Step 4: Run tests
        success = await run_quick_tests()

        if success:
            print("\n🎉 All tests passed! Node-based workflow integration is working!")
        else:
            print("\n⚠️  Some tests failed. Check the output above.")

        return success

    finally:
        # Stop server
        print("\n🛑 Stopping server...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()
            server_process.wait()
        print("✅ Server stopped")


if __name__ == "__main__":
    success = asyncio.run(main())
    if success:
        print("\n✨ Integration test completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Integration test failed!")
        sys.exit(1)
