"""
Unit Tests for Step 1.2: User Management App
Tests individual functions and methods in isolation.
"""

import unittest
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from users.models import UserProfile, UserPlatform, UserPreferences, SearchHistory


class UserProfileModelUnitTest(TestCase):
    """Unit tests for UserProfile model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="unittest@example.com",
            email="unittest@example.com",
            password="testpass123"
        )

    def test_user_profile_creation(self):
        """Test UserProfile creation with valid data."""
        profile = UserProfile.objects.create(
            user=self.user,
            tier=UserProfile.UserTier.BUYER,
            phone_number="+1234567890"
        )
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.tier, UserProfile.UserTier.BUYER)
        self.assertFalse(profile.is_verified)

    def test_user_profile_string_representation(self):
        """Test UserProfile __str__ method."""
        profile = UserProfile.objects.create(user=self.user)
        expected = f"{self.user.get_full_name()} - {profile.tier}"
        self.assertEqual(str(profile), expected)

    def test_user_profile_tier_choices(self):
        """Test all UserProfile tier choices."""
        for tier_value, tier_label in UserProfile.UserTier.choices:
            profile = UserProfile.objects.create(
                user=self.user, 
                tier=tier_value
            )
            self.assertEqual(profile.tier, tier_value)
            # Clean up for next iteration
            profile.delete()


class UserPlatformModelUnitTest(TestCase):
    """Unit tests for UserPlatform model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="platform@example.com",
            email="platform@example.com",
            password="testpass123"
        )

    def test_telegram_platform_creation(self):
        """Test Telegram platform creation."""
        platform = UserPlatform.objects.create(
            user=self.user,
            platform=UserPlatform.Platform.TELEGRAM,
            telegram_chat_id=123456789,
            telegram_username="testuser"
        )
        self.assertEqual(platform.platform, UserPlatform.Platform.TELEGRAM)
        self.assertEqual(platform.telegram_chat_id, 123456789)
        self.assertTrue(platform.is_active)

    def test_web_platform_creation(self):
        """Test Web platform creation."""
        platform = UserPlatform.objects.create(
            user=self.user,
            platform=UserPlatform.Platform.WEB,
            web_session_id="session123"
        )
        self.assertEqual(platform.platform, UserPlatform.Platform.WEB)
        self.assertEqual(platform.web_session_id, "session123")

    def test_platform_unique_constraint(self):
        """Test that user can't have duplicate platform connections."""
        UserPlatform.objects.create(
            user=self.user,
            platform=UserPlatform.Platform.TELEGRAM,
            telegram_chat_id=123456789
        )

        # Should not allow duplicate platform for same user
        with self.assertRaises(IntegrityError):
            UserPlatform.objects.create(
                user=self.user,
                platform=UserPlatform.Platform.TELEGRAM,
                telegram_chat_id=987654321
            )


class UserPreferencesModelUnitTest(TestCase):
    """Unit tests for UserPreferences model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="prefs@example.com",
            email="prefs@example.com", 
            password="testpass123"
        )

    def test_preferences_default_creation(self):
        """Test UserPreferences creation with defaults."""
        prefs = UserPreferences.objects.create(user=self.user)
        self.assertEqual(prefs.user, self.user)
        self.assertIsInstance(prefs.search_preferences, dict)
        self.assertIsInstance(prefs.notification_preferences, dict)

    def test_preferences_json_storage(self):
        """Test JSON field storage and retrieval."""
        search_prefs = {
            "search_radius": 10,
            "price_range": {"min": 100000, "max": 500000},
            "bedrooms": 3
        }

        prefs = UserPreferences.objects.create(
            user=self.user,
            search_preferences=search_prefs
        )

        # Refresh from database
        prefs.refresh_from_db()
        self.assertEqual(prefs.search_preferences["search_radius"], 10)
        self.assertEqual(prefs.search_preferences["bedrooms"], 3)


class SearchHistoryModelUnitTest(TestCase):
    """Unit tests for SearchHistory model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="search@example.com",
            email="search@example.com",
            password="testpass123"
        )

    def test_search_history_creation(self):
        """Test SearchHistory creation."""
        history = SearchHistory.objects.create(
            user=self.user,
            search_query="3 bedroom house",
            search_filters={"bedrooms": 3, "property_type": "house"},
            results_count=25
        )

        self.assertEqual(history.user, self.user)
        self.assertEqual(history.search_query, "3 bedroom house")
        self.assertEqual(history.results_count, 25)
        self.assertIsInstance(history.search_filters, dict)

    def test_search_history_ordering(self):
        """Test SearchHistory default ordering by creation date."""
        # Create multiple search entries
        SearchHistory.objects.create(
            user=self.user,
            search_query="first search",
            results_count=10
        )
        SearchHistory.objects.create(
            user=self.user,
            search_query="second search", 
            results_count=15
        )

        histories = SearchHistory.objects.filter(user=self.user)
        # Should be ordered by most recent first
        self.assertEqual(histories.first().search_query, "second search")


if __name__ == '__main__':
    unittest.main()
