"""
Integration Tests for Step 1.2: User Management App
Tests how different components work together.
"""

from django.test import TestCase, TransactionTestCase
from django.contrib.auth.models import User
from django.db import transaction
from users.models import UserProfile, UserPlatform, UserPreferences, SearchHistory


class UserManagementIntegrationTest(TestCase):
    """Integration tests for complete user management workflows."""

    def test_complete_user_registration_flow(self):
        """Test complete user creation with all related objects."""
        # Create user
        user = User.objects.create_user(
            username="integration@example.com",
            email="integration@example.com",
            first_name="Integration",
            last_name="Test",
            password="testpass123"
        )

        # Create profile
        profile = UserProfile.objects.create(
            user=user,
            tier=UserProfile.UserTier.BUYER,
            phone_number="+1234567890"
        )

        # Create platform connection
        platform = UserPlatform.objects.create(
            user=user,
            platform=UserPlatform.Platform.TELEGRAM,
            telegram_chat_id=123456789,
            telegram_username="integrationtest"
        )

        # Create preferences
        preferences = UserPreferences.objects.create(
            user=user,
            search_preferences={
                "search_radius": 15,
                "price_range": {"min": 200000, "max": 600000}
            }
        )

        # Verify all relationships work
        self.assertEqual(user.userprofile, profile)
        self.assertEqual(user.userplatform_set.count(), 1)
        self.assertEqual(user.userpreferences, preferences)

        # Test cascade deletion
        user_id = user.id
        user.delete()

        # Verify related objects are deleted
        self.assertFalse(UserProfile.objects.filter(user_id=user_id).exists())
        self.assertFalse(UserPlatform.objects.filter(user_id=user_id).exists())
        self.assertFalse(UserPreferences.objects.filter(user_id=user_id).exists())

    def test_multi_platform_user_workflow(self):
        """Test user with multiple platform connections."""
        user = User.objects.create_user(
            username="multiplatform@example.com",
            email="multiplatform@example.com",
            password="testpass123"
        )

        # Create multiple platform connections
        telegram_platform = UserPlatform.objects.create(
            user=user,
            platform=UserPlatform.Platform.TELEGRAM,
            telegram_chat_id=123456789
        )

        web_platform = UserPlatform.objects.create(
            user=user,
            platform=UserPlatform.Platform.WEB,
            web_session_id="web123"
        )

        # Verify user has both platforms
        platforms = user.userplatform_set.all()
        self.assertEqual(platforms.count(), 2)

        platform_types = [p.platform for p in platforms]
        self.assertIn(UserPlatform.Platform.TELEGRAM, platform_types)
        self.assertIn(UserPlatform.Platform.WEB, platform_types)

    def test_search_history_with_preferences(self):
        """Test search history integration with user preferences."""
        user = User.objects.create_user(
            username="searchtest@example.com",
            email="searchtest@example.com",
            password="testpass123"
        )

        # Create preferences
        preferences = UserPreferences.objects.create(
            user=user,
            search_preferences={
                "default_radius": 10,
                "preferred_types": ["house", "condo"]
            }
        )

        # Create search history entries
        SearchHistory.objects.create(
            user=user,
            search_query="houses near downtown",
            search_filters={
                "location": "downtown",
                "radius": preferences.search_preferences["default_radius"],
                "property_types": preferences.search_preferences["preferred_types"]
            },
            results_count=15
        )

        SearchHistory.objects.create(
            user=user,
            search_query="condos with parking",
            search_filters={
                "amenities": ["parking"],
                "property_types": ["condo"]
            },
            results_count=8
        )

        # Verify search history reflects user preferences
        search_histories = SearchHistory.objects.filter(user=user)
        self.assertEqual(search_histories.count(), 2)

        # Check that preferences are reflected in search filters
        for history in search_histories:
            if "property_types" in history.search_filters:
                preferred_types = preferences.search_preferences["preferred_types"]
                used_types = history.search_filters["property_types"]
                # Check if any used type is in preferred types
                self.assertTrue(any(t in preferred_types for t in used_types))


class UserTierUpgradeIntegrationTest(TestCase):
    """Test user tier upgrade workflows."""

    def test_buyer_to_agent_upgrade(self):
        """Test upgrading user from Buyer to Agent."""
        user = User.objects.create_user(
            username="upgrade@example.com",
            email="upgrade@example.com",
            password="testpass123"
        )

        # Start as Buyer
        profile = UserProfile.objects.create(
            user=user,
            tier=UserProfile.UserTier.BUYER
        )

        self.assertEqual(profile.tier, UserProfile.UserTier.BUYER)

        # Upgrade to Agent
        profile.tier = UserProfile.UserTier.AGENT
        profile.save()

        # Verify upgrade
        profile.refresh_from_db()
        self.assertEqual(profile.tier, UserProfile.UserTier.AGENT)

        # Verify user still has all related data
        self.assertEqual(profile.user, user)


class DatabaseConstraintIntegrationTest(TransactionTestCase):
    """Test database constraints and transactions."""

    def test_user_profile_unique_constraint(self):
        """Test that each user can have only one profile."""
        user = User.objects.create_user(
            username="unique@example.com",
            email="unique@example.com",
            password="testpass123"
        )

        # Create first profile
        UserProfile.objects.create(user=user, tier=UserProfile.UserTier.BUYER)

        # Attempt to create second profile should fail
        with self.assertRaises(Exception):
            UserProfile.objects.create(user=user, tier=UserProfile.UserTier.AGENT)

    def test_transaction_rollback_on_error(self):
        """Test that failed user creation rolls back all changes."""
        initial_user_count = User.objects.count()
        initial_profile_count = UserProfile.objects.count()

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username="rollback@example.com",
                    email="rollback@example.com",
                    password="testpass123"
                )

                UserProfile.objects.create(
                    user=user,
                    tier=UserProfile.UserTier.BUYER
                )

                # Force an error
                raise Exception("Forced error for rollback test")

        except Exception:
            pass  # Expected

        # Verify rollback occurred
        self.assertEqual(User.objects.count(), initial_user_count)
        self.assertEqual(UserProfile.objects.count(), initial_profile_count)
