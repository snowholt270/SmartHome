#!/usr/bin/env python3
"""
Internal API Test Script

This script tests the internal API endpoints to ensure they're working correctly.
It creates test service tokens and validates the complete internal API workflow.
"""

import os
import sys
import django
import json
from django.conf import settings

# Add the Django app to Python path
sys.path.append("/home/snowholt/coding/python/smarthome/backend/django_app")

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smarthome.settings")
django.setup()

# Now we can import Django models
from django.contrib.auth.models import User
from internal_api.models import InternalServiceToken, InternalAPICall, InternalRateLimit
from users.models import UserProfile, UserPreferences, SearchHistory
import sys

sys.path.append("/home/snowholt/coding/python/smarthome/backend")
from shared.auth.internal_auth import ServiceTokenManager, InternalAPIAuthenticator
import requests
from django.utils import timezone


class InternalAPITester:
    """Test suite for internal API functionality."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the tester with base URL."""
        self.base_url = base_url
        self.token_manager = ServiceTokenManager()
        self.authenticator = InternalAPIAuthenticator()
        self.test_results = []

        print("🧪 Internal API Test Suite Starting...")
        print(f"📍 Base URL: {base_url}")
        print("=" * 60)

    def log_result(
        self, test_name: str, success: bool, message: str = "", data: dict = None
    ):
        """Log test result."""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   📝 {message}")
        if data:
            print(f"   📊 Data: {json.dumps(data, indent=2)}")
        print()

        self.test_results.append(
            {
                "test_name": test_name,
                "success": success,
                "message": message,
                "data": data,
            }
        )

    def setup_test_data(self):
        """Create test data for API testing."""
        try:
            # Create admin user
            self.admin_user, created = User.objects.get_or_create(
                username="test_admin",
                defaults={
                    "email": "admin@test.com",
                    "is_staff": True,
                    "is_superuser": True,
                },
            )
            if created:
                self.admin_user.set_password("testpass123")
                self.admin_user.save()

            # Create test user
            self.test_user, created = User.objects.get_or_create(
                username="test_user", defaults={"email": "user@test.com"}
            )
            if created:
                self.test_user.set_password("testpass123")
                self.test_user.save()

                # Create user profile
                UserProfile.objects.create(
                    user=self.test_user, tier="buyer", phone_number="+1234567890"
                )

            # Create service token
            self.service_token, created = InternalServiceToken.objects.get_or_create(
                service_name="test_ai_engine",
                defaults={
                    "service_type": "ai_engine",
                    "token": "test_token_for_api_testing_12345678901234567890123456789012",
                    "description": "Test AI Engine Service",
                    "created_by": self.admin_user,
                    "rate_limit_per_minute": 100,
                    "allowed_endpoints": [
                        "GET /internal-api/*",
                        "POST /internal-api/*",
                        "GET /users/*",
                        "POST /users/*",
                        "PATCH /users/*",
                    ],
                },
            )

            self.auth_headers = {
                "X-Internal-Token": self.service_token.token,
                "Content-Type": "application/json",
            }

            self.log_result(
                "Test Data Setup",
                True,
                f"Created service token: {self.service_token.token[:16]}...",
            )

        except Exception as e:
            self.log_result("Test Data Setup", False, str(e))
            return False

        return True

    def test_health_check(self):
        """Test the health check endpoint."""
        try:
            url = f"{self.base_url}/internal-api/health/"
            response = requests.get(url, headers=self.auth_headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "Health Check", True, f"Status: {data.get('status')}", data
                )
            else:
                self.log_result(
                    "Health Check",
                    False,
                    f"HTTP {response.status_code}: {response.text}",
                )

        except Exception as e:
            self.log_result("Health Check", False, str(e))

    def test_ping_endpoint(self):
        """Test the ping endpoint."""
        try:
            url = f"{self.base_url}/internal-api/ping/"
            response = requests.get(url, headers=self.auth_headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "Ping Endpoint", True, f"Message: {data.get('message')}", data
                )
            else:
                self.log_result(
                    "Ping Endpoint",
                    False,
                    f"HTTP {response.status_code}: {response.text}",
                )

        except Exception as e:
            self.log_result("Ping Endpoint", False, str(e))

    def test_version_endpoint(self):
        """Test the version endpoint."""
        try:
            url = f"{self.base_url}/internal-api/version/"
            response = requests.get(url, headers=self.auth_headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "Version Endpoint",
                    True,
                    f"API Version: {data.get('api_version')}",
                    data,
                )
            else:
                self.log_result(
                    "Version Endpoint",
                    False,
                    f"HTTP {response.status_code}: {response.text}",
                )

        except Exception as e:
            self.log_result("Version Endpoint", False, str(e))

    def test_user_data_endpoint(self):
        """Test the user data endpoint."""
        try:
            url = f"{self.base_url}/internal-api/users/{self.test_user.id}/"
            response = requests.get(url, headers=self.auth_headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "User Data Endpoint",
                    True,
                    f"Retrieved data for user: {data.get('username')}",
                    {"user_id": data.get("user_id"), "email": data.get("email")},
                )
            else:
                self.log_result(
                    "User Data Endpoint",
                    False,
                    f"HTTP {response.status_code}: {response.text}",
                )

        except Exception as e:
            self.log_result("User Data Endpoint", False, str(e))

    def test_search_history_endpoint(self):
        """Test the search history endpoint."""
        try:
            url = f"{self.base_url}/internal-api/search-history/"
            payload = {
                "user_id": self.test_user.id,
                "search_query": "3 bedroom house downtown",
                "search_filters": {"min_price": 200000, "max_price": 500000},
                "results_count": 15,
            }

            response = requests.post(
                url, headers=self.auth_headers, data=json.dumps(payload), timeout=10
            )

            if response.status_code == 201:
                data = response.json()
                self.log_result(
                    "Search History Endpoint",
                    True,
                    f"Recorded search: {payload['search_query']}",
                    data,
                )
            else:
                self.log_result(
                    "Search History Endpoint",
                    False,
                    f"HTTP {response.status_code}: {response.text}",
                )

        except Exception as e:
            self.log_result("Search History Endpoint", False, str(e))

    def test_service_stats_endpoint(self):
        """Test the service stats endpoint."""
        try:
            url = f"{self.base_url}/internal-api/stats/"
            response = requests.get(url, headers=self.auth_headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "Service Stats Endpoint",
                    True,
                    f"Active services: {len(data.get('active_services', []))}",
                    {"timestamp": data.get("timestamp")},
                )
            else:
                self.log_result(
                    "Service Stats Endpoint",
                    False,
                    f"HTTP {response.status_code}: {response.text}",
                )

        except Exception as e:
            self.log_result("Service Stats Endpoint", False, str(e))

    def test_authentication_failure(self):
        """Test authentication with invalid token."""
        try:
            url = f"{self.base_url}/internal-api/health/"
            invalid_headers = {"X-Internal-Token": "invalid_token_123"}

            response = requests.get(url, headers=invalid_headers, timeout=10)

            if response.status_code == 403:
                self.log_result(
                    "Authentication Failure", True, "Correctly rejected invalid token"
                )
            else:
                self.log_result(
                    "Authentication Failure",
                    False,
                    f"Expected 403, got {response.status_code}",
                )

        except Exception as e:
            self.log_result("Authentication Failure", False, str(e))

    def test_database_logging(self):
        """Test that API calls are being logged to database."""
        try:
            initial_count = InternalAPICall.objects.count()

            # Make a test API call
            url = f"{self.base_url}/internal-api/ping/"
            requests.get(url, headers=self.auth_headers, timeout=10)

            # Check if it was logged
            final_count = InternalAPICall.objects.count()

            if final_count > initial_count:
                latest_call = InternalAPICall.objects.latest("created_at")
                self.log_result(
                    "Database Logging",
                    True,
                    f"API call logged: {latest_call.endpoint}",
                    {
                        "service": latest_call.service_token.service_name,
                        "status": latest_call.status,
                    },
                )
            else:
                self.log_result(
                    "Database Logging", False, "API call was not logged to database"
                )

        except Exception as e:
            self.log_result("Database Logging", False, str(e))

    def run_all_tests(self):
        """Run all tests in sequence."""
        if not self.setup_test_data():
            print("❌ Failed to setup test data. Aborting tests.")
            return

        # Run all test methods
        test_methods = [
            self.test_health_check,
            self.test_ping_endpoint,
            self.test_version_endpoint,
            self.test_user_data_endpoint,
            self.test_search_history_endpoint,
            self.test_service_stats_endpoint,
            self.test_authentication_failure,
            self.test_database_logging,
        ]

        for test_method in test_methods:
            test_method()

        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary."""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests

        print("=" * 60)
        print("🏁 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📊 Success Rate: {(passed_tests/total_tests)*100:.1f}%")

        if failed_tests > 0:
            print("\n❌ Failed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   • {result['test_name']}: {result['message']}")

        print("=" * 60)


def main():
    """Main test runner function."""
    tester = InternalAPITester()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
