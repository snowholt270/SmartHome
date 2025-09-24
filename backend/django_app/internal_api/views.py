# """
# Internal API Views

# This module contains views for internal API endpoints that allow
# secure communication between the AI Engine and Django backend.
# """

# import logging
import json
from typing import Any, Dict, Optional
from django.http import JsonResponse, HttpRequest
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
# # from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from logmanagment.models import UserSearchHistory, SearchResponse
from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError
from .permissions import IsInternalService, IsAIEngineService, IsSelfOrAdmin
from user_management.models import User
from internal_api.serializers.searchhistory import SearchHistorySerializer, SearchHistorySerializer


# from .models import InternalServiceToken, InternalAPICall, InternalRateLimit
# from user_management.models import User
# # from user_managements.models import UserProfile, UserPreferences, SearchHistory
# # from users.serializers import UserProfileSerializer, UserPreferencesSerializer
# from django.conf import settings
# from user_management.models import UserProfile, UserPreferences, SearchHistory
# from user_management.serializers import UserProfileSerializer, UserPreferencesSerializer
# from .serializers import UserSerializer, UserProfileSerializer
# logger = logging.getLogger(__name__)


@method_decorator(csrf_exempt, name="dispatch")
class HealthCheckView(APIView):
    """
    Health check endpoint for internal services.

    This endpoint allows internal services to check if the Django backend
    is healthy and responsive.
    """

    permission_classes = [IsInternalService]

    def get(self, request: HttpRequest) -> Response:
        """
        Perform a health check of the Django backend.

        Returns:
            JSON response with health status and system information
        """
        try:
            # Get the service making the request
            service = getattr(request, "internal_service", None)

            # Basic health checks
            health_data = {
                "status": "healthy",
                "timestamp": timezone.now().isoformat(),
                "service": service.service_name if service else "unknown",
                "django_version": self._get_django_version(),
                "database_status": self._check_database(),
                "cache_status": self._check_cache(),
                "memory_usage": self._get_memory_usage(),
            }

            logger.info(
                f"Health check performed by {service.service_name if service else 'unknown service'}"
            )

            return Response(health_data, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return Response(
                {
                    "status": "unhealthy",
                    "timestamp": timezone.now().isoformat(),
                    "error": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _get_django_version(self) -> str:
        """Get Django version."""
        import django

        return django.get_version()

    def _check_database(self) -> str:
        """Check database connectivity."""
        try:
            # Simple database query to check connectivity
            User.objects.count()
            return "connected"
        except Exception:
            return "disconnected"

    def _check_cache(self) -> str:
        """Check cache status."""
        try:
            from django.core.cache import cache

            cache.set("health_check", "test", 30)
            result = cache.get("health_check")
            return "working" if result == "test" else "failed"
        except Exception:
            return "unavailable"

    def _get_memory_usage(self) -> Dict[str, Any]:
        """Get basic memory usage information."""
        try:
            import psutil

            process = psutil.Process()
            memory_info = process.memory_info()
            return {
                "rss_mb": round(memory_info.rss / 1024 / 1024, 2),
                "vms_mb": round(memory_info.vms / 1024 / 1024, 2),
                "percent": round(process.memory_percent(), 2),
            }
        except ImportError:
            return {"error": "psutil not available"}
        except Exception as e:
            return {"error": str(e)}


# @method_decorator(csrf_exempt, name="dispatch")
# class UserDataView(APIView):
#     """
#     Internal API for accessing user data from AI Engine.

#     This endpoint allows the AI Engine to retrieve and update user information
#     for personalization and preference management.
#     """

#     permission_classes = [IsAIEngineService]

#     def get(self, request: HttpRequest, user_id: int) -> Response:
#         """
#         Get comprehensive user data for AI processing.

#         Args:
#             user_id: The ID of the user to retrieve data for

#         Returns:
#             JSON response with user profile, preferences, and recent history
#         """
#         try:
#             # Get user and profile
#             try:
#                 user = User.objects.get(id=user_id)
#                 profile = UserProfile.objects.get(user=user)
#             except (User.DoesNotExist, UserProfile.DoesNotExist):
#                 return Response(
#                     {"error": "User not found", "user_id": user_id},
#                     status=status.HTTP_404_NOT_FOUND,
#                 )

#             # Get preferences
#             try:
#                 preferences = UserPreferences.objects.get(user=user)
#                 preferences_data = UserPreferencesSerializer(preferences).data
#             except UserPreferences.DoesNotExist:
#                 preferences_data = None

#             # Get recent search history (last 10 searches)
#             search_history = SearchHistory.objects.filter(user=user).order_by(
#                 "-created_at"
#             )[:10]
#             history_data = [
#                 {
#                     "id": search.id,
#                     "query": search.search_query,
#                     "filters": search.search_filters,
#                     "results_count": search.results_count,
#                     "created_at": search.created_at.isoformat(),
#                 }
#                 for search in search_history
#             ]

#             # Compile response
#             user_data = {
#                 "user_id": user.id,
#                 "username": user.username,
#                 "email": user.email,
#                 "profile": UserProfileSerializer(profile).data,
#                 "preferences": preferences_data,
#                 "recent_searches": history_data,
#                 "last_active": (
#                     profile.user.last_login.isoformat()
#                     if profile.user.last_login
#                     else None
#                 ),
#             }

#             logger.info(f"User data retrieved for user {user_id} by AI Engine")

#             return Response(user_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             logger.error(f"Error retrieving user data for user {user_id}: {e}")
#             return Response(
#                 {"error": "Internal server error", "message": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )

#     def patch(self, request: HttpRequest, user_id: int) -> Response:
#         """
#         Update user preferences based on AI insights.

#         Args:
#             user_id: The ID of the user to update preferences for

#         Returns:
#             JSON response with updated preferences
#         """
#         try:
#             # Get user
#             try:
#                 user = User.objects.get(id=user_id)
#             except User.DoesNotExist:
#                 return Response(
#                     {"error": "User not found", "user_id": user_id},
#                     status=status.HTTP_404_NOT_FOUND,
#                 )

#             # Get or create preferences
#             preferences, created = UserPreferences.objects.get_or_create(user=user)

#             # Update preferences with provided data
#             update_data = request.data.get("preferences", {})

#             if "search_preferences" in update_data:
#                 if preferences.search_preferences:
#                     preferences.search_preferences.update(
#                         update_data["search_preferences"]
#                     )
#                 else:
#                     preferences.search_preferences = update_data["search_preferences"]

#             if "notification_preferences" in update_data:
#                 if preferences.notification_preferences:
#                     preferences.notification_preferences.update(
#                         update_data["notification_preferences"]
#                     )
#                 else:
#                     preferences.notification_preferences = update_data[
#                         "notification_preferences"
#                     ]

#             if "ui_preferences" in update_data:
#                 if preferences.ui_preferences:
#                     preferences.ui_preferences.update(update_data["ui_preferences"])
#                 else:
#                     preferences.ui_preferences = update_data["ui_preferences"]

#             if "favorite_neighborhoods" in update_data:
#                 preferences.favorite_neighborhoods = update_data[
#                     "favorite_neighborhoods"
#                 ]

#             if "favorite_property_types" in update_data:
#                 preferences.favorite_property_types = update_data[
#                     "favorite_property_types"
#                 ]

#             preferences.save()

#             logger.info(f"User preferences updated for user {user_id} by AI Engine")

#             return Response(
#                 {
#                     "message": "Preferences updated successfully",
#                     "preferences": UserPreferencesSerializer(preferences).data,
#                 },
#                 status=status.HTTP_200_OK,
#             )

#         except Exception as e:
#             logger.error(f"Error updating user preferences for user {user_id}: {e}")
#             return Response(
#                 {"error": "Internal server error", "message": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


# @method_decorator(csrf_exempt, name="dispatch")
# class SearchHistoryView(APIView):
#     """
#     Internal API for managing user search history.

#     This endpoint allows the AI Engine to record search activities
#     and retrieve search patterns for personalization.
#     """

#     permission_classes = [IsAIEngineService]

#     def post(self, request: HttpRequest) -> Response:
#         """
#         Record a new search in user history.

#         Expected data:
#         {
#             "user_id": 123,
#             "search_query": "3 bedroom house downtown",
#             "search_filters": {"min_price": 200000, "max_price": 500000},
#             "results_count": 15
#         }

#         Returns:
#             JSON response with created search history entry
#         """
#         try:
#             # Validate required fields
#             required_fields = ["user_id", "search_query"]
#             for field in required_fields:
#                 if field not in request.data:
#                     return Response(
#                         {"error": f"Missing required field: {field}"},
#                         status=status.HTTP_400_BAD_REQUEST,
#                     )

#             user_id = request.data["user_id"]

#             # Get user
#             try:
#                 user = User.objects.get(id=user_id)
#             except User.DoesNotExist:
#                 return Response(
#                     {"error": "User not found", "user_id": user_id},
#                     status=status.HTTP_404_NOT_FOUND,
#                 )

#             # Create search history entry
#             search_history = SearchHistory.objects.create(
#                 user=user,
#                 search_query=request.data["search_query"],
#                 search_filters=request.data.get("search_filters", {}),
#                 results_count=request.data.get("results_count", 0),
#             )

#             logger.info(
#                 f"Search history recorded for user {user_id}: {request.data['search_query']}"
#             )

#             return Response(
#                 {
#                     "message": "Search history recorded successfully",
#                     "search_id": search_history.id,
#                     "created_at": search_history.created_at.isoformat(),
#                 },
#                 status=status.HTTP_201_CREATED,
#             )

#         except Exception as e:
#             logger.error(f"Error recording search history: {e}")
#             return Response(
#                 {"error": "Internal server error", "message": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


@method_decorator(csrf_exempt, name="dispatch")
class ServiceStatsView(APIView):
    """
    Internal API for retrieving service statistics and monitoring data.

    This endpoint provides information about internal service usage,
    performance metrics, and system health.
    """

    permission_classes = [IsInternalService]

    def get(self, request: HttpRequest) -> Response:
        """
        Get comprehensive service statistics.

        Returns:
            JSON response with service usage statistics and metrics
        """
        try:
            # Get service making the request
            service = getattr(request, "internal_service", None)

            # Gather statistics
            stats = {
                "timestamp": timezone.now().isoformat(),
                "requesting_service": service.service_name if service else "unknown",
                "active_services": self._get_active_services(),
                "api_call_summary": self._get_api_call_summary(),
                "rate_limit_status": self._get_rate_limit_status(),
                "system_metrics": self._get_system_metrics(),
            }

            return Response(stats, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Error retrieving service stats: {e}")
            return Response(
                {"error": "Internal server error", "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _get_active_services(self) -> list[Dict[str, Any]]:
        """Get list of active internal services."""
        active_services = InternalServiceToken.objects.filter(is_active=True)
        return [
            {
                "service_name": service.service_name,
                "service_type": service.service_type,
                "last_used": (
                    service.last_used.isoformat() if service.last_used else None
                ),
                "created_at": service.created_at.isoformat(),
            }
            for service in active_services
        ]

    def _get_api_call_summary(self) -> Dict[str, Any]:
        """Get summary of recent API calls."""
        # Get calls from the last hour
        one_hour_ago = timezone.now() - timezone.timedelta(hours=1)
        recent_calls = InternalAPICall.objects.filter(created_at__gte=one_hour_ago)

        # Group by status
        status_counts = {}
        for call in recent_calls:
            status_counts[call.status] = status_counts.get(call.status, 0) + 1

        # Calculate average duration
        total_duration = sum(call.duration_ms for call in recent_calls)
        avg_duration = total_duration / len(recent_calls) if recent_calls else 0

        return {
            "total_calls_last_hour": len(recent_calls),
            "status_breakdown": status_counts,
            "average_duration_ms": round(avg_duration, 2),
            "period": "last_hour",
        }

    def _get_rate_limit_status(self) -> list[Dict[str, Any]]:
        """Get current rate limit status for all services."""
        rate_limits = InternalRateLimit.objects.all()
        return [
            {
                "service_name": limit.service_token.service_name,
                "calls_this_minute": limit.calls_this_minute,
                "rate_limit": limit.service_token.rate_limit_per_minute,
                "total_calls": limit.total_calls,
                "violations_count": limit.violations_count,
                "last_call": (
                    limit.last_call_at.isoformat() if limit.last_call_at else None
                ),
            }
            for limit in rate_limits
        ]

    def _get_system_metrics(self) -> Dict[str, Any]:
        """Get basic system metrics."""
        return {
            "active_users_count": User.objects.filter(is_active=True).count(),
            "total_api_calls": InternalAPICall.objects.count(),
            "active_services_count": InternalServiceToken.objects.filter(
                is_active=True
            ).count(),
        }


# Standalone function-based views for simple endpoints


@api_view(["GET"])
@permission_classes([IsInternalService])
def ping_view(request: HttpRequest) -> Response:
    """
    Simple ping endpoint for basic connectivity testing.

    Returns:
        JSON response with pong message and timestamp
    """
    service = getattr(request, "internal_service", None)
    return Response(
        {
            "message": "pong",
            "timestamp": timezone.now().isoformat(),
            "service": service.service_name if service else "unknown",
        }
    )


@api_view(["GET"])
@permission_classes([IsInternalService])
def version_view(request: HttpRequest) -> Response:
    """
    Get API version information.

    Returns:
        JSON response with version information
    """
    import django
    from django.conf import settings

    return Response(
        {
            "api_version": getattr(settings, "INTERNAL_API_VERSION", "1.0"),
            "django_version": django.get_version(),
            "timestamp": timezone.now().isoformat(),
        }
    )


# class UserView(APIView):
#     """
#     Internal API for accessing user data from AI Engine.
#     """
#     permission_classes = [IsAIEngineService]

#     def get(self, request: HttpRequest, user_id: int) -> Response:
#         """
#         Get user data for AI Engine.
#         """
#         try:
#             user = User.objects.get(id=user_id)
#             serializer = UserSerializer(user)
#             profile = UserProfile.objects.get(user=user)
#             profile_serializer = UserProfileSerializer(profile)
#             data = serializer.data
#             data['profile'] = profile_serializer.data   
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         except User.DoesNotExist:
#             return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
#         except UserProfile.DoesNotExist:
#             return Response({"error": "User profile not found"}, status=status.HTTP_404_NOT_FOUND)

# -*- coding: utf-8 -*-
# Commentaires en français pour les futurs développeurs.
from django.conf import settings
from rest_framework import generics, permissions
from .serializers import UserSerializer
from user_management.models import User



class UserDataView(generics.RetrieveAPIView):
    """
    Endpoint /api/me/ (GET)
    Retourne l'utilisateur courant + profil associé (lecture seule).
    """
    permission_classes = [ permissions.IsAuthenticated ]
    serializer_class = UserSerializer
    lookup_field = "pk"        # par défaut déjà "pk"
    lookup_url_kwarg = "pk" 

    def get_object(self):
        # select_related pour éviter une requête supplémentaire sur le profil
        return (
            User.objects.select_related("profile")
        .only(
            # User fields:
            "id", "email", "first_name", "last_name", "user_type",
            "is_email_verified", "is_phone_verified", "is_2fa_enabled",
            "last_login", "last_login_ip", "created_at", "updated_at",
            # Profile fields used by your serializer:
            "profile__id",
            "profile__phone_number", "profile__date_of_birth", "profile__gender",
            "profile__address", "profile__city", "profile__state",
            "profile__country", "profile__postal_code",
            "profile__license_number", "profile__company_name",
            "profile__years_of_experience",
            "profile__preferred_language", "profile__notification_preferences",
            "profile__profile_image",
        )
        .get(id=self.kwargs["user_id"])
    )


class UserSearchHistoryView(generics.ListAPIView):
    """
    Endpoint /api/users/<user_id>/search-history/ (GET)
    Retourne l'historique des recherches de l'utilisateur spécifié.
    """
    permission_classes = [ permissions.IsAuthenticated ]
    serializer_class = UserSerializer  # Remplacez par le sérialiseur approprié pour l'historique des recherches

    def get_queryset(self):
        user_id = self.kwargs["user_id"]
        return UserSearchHistory.objects.filter(user__id=user_id).order_by("-timestamp")
    

class SearchHistoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    
    serializer_class = SearchHistorySerializer
    def get_queryset(self):
        user_id = self.kwargs["user_id"] 
        return UserSearchHistory.objects.select_related("user").filter(user_id=user_id).order_by("-created_at")

    def perform_create(self, serializer):
       
        serializer.save(user_id=self.kwargs["user_id"])