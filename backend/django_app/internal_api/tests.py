"""
Internal API Tests

Comprehensive test suite for internal API functionality including
authentication, permissions, rate limiting, and endpoint testing.
"""

import json
import time
from unittest.mock import patch, MagicMock
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status

from .models import InternalServiceToken, InternalAPICall, InternalRateLimit
from .permissions import IsInternalService, IsAIEngineService
from users.models import UserProfile, UserPreferences, SearchHistory


class InternalServiceTokenModelTest(TestCase):
    """Test cases for InternalServiceToken model."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )

    def test_create_service_token(self):
        """Test creating a new service token."""
        token = InternalServiceToken.objects.create(
            service_name="test_ai_engine",
            service_type="ai_engine",
            token="test_token_123",
            description="Test AI Engine Service",
            created_by=self.admin_user,
        )

        self.assertEqual(token.service_name, "test_ai_engine")
        self.assertEqual(token.service_type, "ai_engine")
        self.assertTrue(token.is_active)
        self.assertTrue(token.is_valid())
        self.assertFalse(token.is_expired())

    def test_token_expiration(self):
        """Test token expiration functionality."""
        past_time = timezone.now() - timezone.timedelta(hours=1)
        token = InternalServiceToken.objects.create(
            service_name="expired_service",
            service_type="ai_engine",
            token="expired_token",
            expires_at=past_time,
            created_by=self.admin_user,
        )

        self.assertTrue(token.is_expired())
        self.assertFalse(token.is_valid())

    def test_update_last_used(self):
        """Test updating last used timestamp."""
        token = InternalServiceToken.objects.create(
            service_name="test_service",
            service_type="ai_engine",
            token="test_token",
            created_by=self.admin_user,
        )

        self.assertIsNone(token.last_used)
        token.update_last_used()
        self.assertIsNotNone(token.last_used)


class InternalAPICallModelTest(TestCase):
    """Test cases for InternalAPICall model."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )
        self.service_token = InternalServiceToken.objects.create(
            service_name="test_service",
            service_type="ai_engine",
            token="test_token",
            created_by=self.admin_user,
        )

    def test_log_api_call(self):
        """Test logging an API call."""
        api_call = InternalAPICall.log_call(
            service_token=self.service_token,
            endpoint="/test/endpoint/",
            method="GET",
            status="success",
            status_code=200,
            duration_ms=150,
            request_data={"param": "value"},
            response_data={"result": "success"},
        )

        self.assertEqual(api_call.endpoint, "/test/endpoint/")
        self.assertEqual(api_call.method, "GET")
        self.assertEqual(api_call.status, "success")
        self.assertEqual(api_call.status_code, 200)
        self.assertEqual(api_call.duration_ms, 150)

    def test_large_payload_truncation(self):
        """Test that large payloads are truncated."""
        large_data = {"data": "x" * 15000}  # Larger than 10KB limit

        api_call = InternalAPICall.log_call(
            service_token=self.service_token,
            endpoint="/test/endpoint/",
            method="POST",
            status="success",
            status_code=200,
            duration_ms=150,
            request_data=large_data,
        )

        self.assertTrue(api_call.request_data.get("truncated", False))


class InternalRateLimitModelTest(TestCase):
    """Test cases for InternalRateLimit model."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )
        self.service_token = InternalServiceToken.objects.create(
            service_name="test_service",
            service_type="ai_engine",
            token="test_token",
            rate_limit_per_minute=10,
            created_by=self.admin_user,
        )
        self.rate_limit = InternalRateLimit.objects.create(
            service_token=self.service_token,
            current_minute=timezone.now().replace(second=0, microsecond=0),
            calls_this_minute=0,
        )

    def test_rate_limit_check(self):
        """Test rate limit checking."""
        # Should be allowed initially
        is_allowed, remaining = self.rate_limit.check_rate_limit()
        self.assertTrue(is_allowed)
        self.assertEqual(remaining, 10)

        # Simulate 5 calls
        for _ in range(5):
            self.rate_limit.record_call()

        # Check again
        is_allowed, remaining = self.rate_limit.check_rate_limit()
        self.assertTrue(is_allowed)
        self.assertEqual(remaining, 5)

        # Simulate hitting the limit
        for _ in range(6):  # 5 + 6 = 11 > 10 limit
            self.rate_limit.record_call()

        # Should be rate limited
        is_allowed, remaining = self.rate_limit.check_rate_limit()
        self.assertFalse(is_allowed)
        self.assertEqual(remaining, 0)


class InternalAPIPermissionTest(APITestCase):
    """Test cases for internal API permissions."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )
        self.service_token = InternalServiceToken.objects.create(
            service_name="test_ai_engine",
            service_type="ai_engine",
            token="test_token_123",
            allowed_endpoints=[
                "GET /internal-api/health/",
                "POST /internal-api/users/*",
            ],
            created_by=self.admin_user,
        )

    def test_valid_token_authentication(self):
        """Test authentication with valid token."""
        # Test with X-Internal-Token header
        response = self.client.get(
            "/internal-api/health/", HTTP_X_INTERNAL_TOKEN="test_token_123"
        )
        self.assertEqual(response.status_code, 200)

        # Test with Authorization header
        response = self.client.get(
            "/internal-api/health/", HTTP_AUTHORIZATION="Internal test_token_123"
        )
        self.assertEqual(response.status_code, 200)

    def test_invalid_token_authentication(self):
        """Test authentication with invalid token."""
        response = self.client.get(
            "/internal-api/health/", HTTP_X_INTERNAL_TOKEN="invalid_token"
        )
        self.assertEqual(response.status_code, 403)

    def test_no_token_authentication(self):
        """Test request without token."""
        response = self.client.get("/internal-api/health/")
        self.assertEqual(response.status_code, 403)

    def test_endpoint_permissions(self):
        """Test endpoint-specific permissions."""
        # Allowed endpoint
        response = self.client.get(
            "/internal-api/health/", HTTP_X_INTERNAL_TOKEN="test_token_123"
        )
        self.assertEqual(response.status_code, 200)

        # Disallowed endpoint (would need to be implemented)
        # This test would need actual restricted endpoints to test properly


class InternalAPIViewTest(APITestCase):
    """Test cases for internal API views."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )
        self.test_user = User.objects.create_user(
            username="testuser", email="test@test.com", password="testpass123"
        )
        self.user_profile = UserProfile.objects.create(
            user=self.test_user, tier="buyer", phone_number="+1234567890"
        )
        self.service_token = InternalServiceToken.objects.create(
            service_name="test_ai_engine",
            service_type="ai_engine",
            token="test_token_123",
            created_by=self.admin_user,
        )
        self.auth_headers = {"HTTP_X_INTERNAL_TOKEN": "test_token_123"}

    def test_health_check_endpoint(self):
        """Test the health check endpoint."""
        response = self.client.get("/internal-api/health/", **self.auth_headers)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "healthy")
        self.assertIn("timestamp", data)
        self.assertIn("django_version", data)
        self.assertIn("database_status", data)

    def test_ping_endpoint(self):
        """Test the ping endpoint."""
        response = self.client.get("/internal-api/ping/", **self.auth_headers)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["message"], "pong")
        self.assertIn("timestamp", data)

    def test_version_endpoint(self):
        """Test the version endpoint."""
        response = self.client.get("/internal-api/version/", **self.auth_headers)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("api_version", data)
        self.assertIn("django_version", data)
        self.assertIn("timestamp", data)

    def test_user_data_endpoint(self):
        """Test the user data endpoint."""
        response = self.client.get(
            f"/internal-api/users/{self.test_user.id}/", **self.auth_headers
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["user_id"], self.test_user.id)
        self.assertEqual(data["username"], self.test_user.username)
        self.assertEqual(data["email"], self.test_user.email)
        self.assertIn("profile", data)
        self.assertIn("recent_searches", data)

    def test_user_data_not_found(self):
        """Test user data endpoint with non-existent user."""
        response = self.client.get("/internal-api/users/99999/", **self.auth_headers)

        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertEqual(data["error"], "User not found")

    def test_search_history_endpoint(self):
        """Test recording search history."""
        search_data = {
            "user_id": self.test_user.id,
            "search_query": "3 bedroom house downtown",
            "search_filters": {"min_price": 200000, "max_price": 500000},
            "results_count": 15,
        }

        response = self.client.post(
            "/internal-api/search-history/",
            data=json.dumps(search_data),
            content_type="application/json",
            **self.auth_headers,
        )

        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["message"], "Search history recorded successfully")
        self.assertIn("search_id", data)

        # Verify the search was recorded
        search_history = SearchHistory.objects.filter(user=self.test_user).first()
        self.assertIsNotNone(search_history)
        self.assertEqual(search_history.search_query, "3 bedroom house downtown")

    def test_service_stats_endpoint(self):
        """Test the service statistics endpoint."""
        response = self.client.get("/internal-api/stats/", **self.auth_headers)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("timestamp", data)
        self.assertIn("active_services", data)
        self.assertIn("api_call_summary", data)
        self.assertIn("system_metrics", data)


class InternalAPIMiddlewareTest(TestCase):
    """Test cases for internal API middleware."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )
        self.service_token = InternalServiceToken.objects.create(
            service_name="test_service",
            service_type="ai_engine",
            token="test_token_123",
            created_by=self.admin_user,
        )
        self.client = Client()

    def test_middleware_logs_api_calls(self):
        """Test that middleware logs API calls."""
        initial_count = InternalAPICall.objects.count()

        response = self.client.get(
            "/internal-api/health/", HTTP_X_INTERNAL_TOKEN="test_token_123"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(InternalAPICall.objects.count(), initial_count + 1)

        # Check the logged call
        api_call = InternalAPICall.objects.latest("created_at")
        self.assertEqual(api_call.service_token, self.service_token)
        self.assertEqual(api_call.endpoint, "/internal-api/health/")
        self.assertEqual(api_call.method, "GET")
        self.assertEqual(api_call.status, "success")

    def test_middleware_adds_performance_headers(self):
        """Test that middleware adds performance headers."""
        response = self.client.get(
            "/internal-api/health/", HTTP_X_INTERNAL_TOKEN="test_token_123"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("X-Internal-Duration-Ms", response)
        self.assertIn("X-Internal-Timestamp", response)


class InternalAPIIntegrationTest(APITestCase):
    """Integration tests for internal API functionality."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_user(
            username="admin", email="admin@test.com", password="testpass123"
        )
        self.test_user = User.objects.create_user(
            username="testuser", email="test@test.com", password="testpass123"
        )
        self.user_profile = UserProfile.objects.create(
            user=self.test_user, tier="buyer", phone_number="+1234567890"
        )
        self.service_token = InternalServiceToken.objects.create(
            service_name="test_ai_engine",
            service_type="ai_engine",
            token="test_token_123",
            rate_limit_per_minute=100,
            created_by=self.admin_user,
        )
        self.auth_headers = {"HTTP_X_INTERNAL_TOKEN": "test_token_123"}

    def test_complete_ai_workflow(self):
        """Test a complete AI workflow using internal APIs."""
        # 1. Health check
        health_response = self.client.get("/internal-api/health/", **self.auth_headers)
        self.assertEqual(health_response.status_code, 200)

        # 2. Get user data
        user_response = self.client.get(
            f"/internal-api/users/{self.test_user.id}/", **self.auth_headers
        )
        self.assertEqual(user_response.status_code, 200)
        user_data = user_response.json()

        # 3. Record a search
        search_data = {
            "user_id": self.test_user.id,
            "search_query": "2 bedroom condo near downtown",
            "search_filters": {"min_price": 150000, "max_price": 300000},
            "results_count": 8,
        }

        search_response = self.client.post(
            "/internal-api/search-history/",
            data=json.dumps(search_data),
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(search_response.status_code, 201)

        # 4. Update user preferences based on search
        preferences_data = {
            "preferences": {
                "search_preferences": {
                    "preferred_property_type": "condo",
                    "max_price": 300000,
                    "preferred_location": "downtown",
                }
            }
        }

        update_response = self.client.patch(
            f"/internal-api/users/{self.test_user.id}/",
            data=json.dumps(preferences_data),
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(update_response.status_code, 200)

        # 5. Verify all operations were logged
        api_calls = InternalAPICall.objects.filter(service_token=self.service_token)
        self.assertGreaterEqual(api_calls.count(), 4)  # At least 4 calls made

        # 6. Check service stats
        stats_response = self.client.get("/internal-api/stats/", **self.auth_headers)
        self.assertEqual(stats_response.status_code, 200)
        stats_data = stats_response.json()
        self.assertGreater(stats_data["api_call_summary"]["total_calls_last_hour"], 0)
