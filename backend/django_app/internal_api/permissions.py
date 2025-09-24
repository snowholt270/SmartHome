"""
Internal API Permissions

This module defines permission classes for internal API authentication.
Used to control access to internal endpoints between services.
"""

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import View
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from typing import Any, Optional
import re
import logging

from .models import InternalServiceToken, InternalRateLimit

logger = logging.getLogger(__name__)


class IsInternalService(BasePermission):
    """
    Permission class to allow access only to authenticated internal services.

    This permission checks for a valid internal service token in the request headers
    and verifies that the service is authorized to access the requested endpoint.
    """

    def has_permission(self, request: Request, view: View) -> bool:
        """
        Check if the request has valid internal service authentication.

        Args:
            request: The incoming request
            view: The view being accessed

        Returns:
            True if permission is granted, False otherwise
        """
        # Get the service token from headers
        service_token = self._get_service_token(request)
        if not service_token:
            logger.warning(
                f"Internal API access attempted without token from {request.META.get('REMOTE_ADDR')}"
            )
            return False

        # Validate the token
        token_obj = self._validate_token(service_token)
        if not token_obj:
            logger.warning(
                f"Internal API access attempted with invalid token: {service_token[:8]}..."
            )
            return False

        # Check endpoint permissions
        if not self._check_endpoint_permission(token_obj, request):
            logger.warning(
                f"Service {token_obj.service_name} attempted to access unauthorized endpoint: {request.path}"
            )
            return False

        # Check rate limits
        if not self._check_rate_limit(token_obj):
            logger.warning(f"Service {token_obj.service_name} exceeded rate limit")
            return False

        # Store the service token in the request for use in views
        request.internal_service = token_obj

        # Update last used timestamp
        token_obj.update_last_used()

        logger.info(f"Internal API access granted to service: {token_obj.service_name}")
        return True

    def _get_service_token(self, request: Request) -> Optional[str]:
        """
        Extract the service token from request headers.

        Looks for token in multiple header formats:
        - X-Internal-Token: <token>
        - Authorization: Internal <token>

        Args:
            request: The incoming request

        Returns:
            The service token if found, None otherwise
        """
        # Check X-Internal-Token header
        token = request.META.get("HTTP_X_INTERNAL_TOKEN")
        if token:
            return token.strip()

        # Check Authorization header with "Internal" scheme
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Internal "):
            return auth_header[9:].strip()  # Remove "Internal " prefix

        return None

    def _validate_token(self, token: str) -> Optional[InternalServiceToken]:
        """
        Validate the service token against the database.

        Args:
            token: The service token to validate

        Returns:
            InternalServiceToken object if valid, None otherwise
        """
        try:
            token_obj = InternalServiceToken.objects.get(token=token)

            # Check if token is valid (active and not expired)
            if not token_obj.is_valid():
                logger.warning(
                    f"Invalid token used: {token_obj.service_name} (active: {token_obj.is_active}, expired: {token_obj.is_expired()})"
                )
                return None

            return token_obj

        except InternalServiceToken.DoesNotExist:
            logger.warning(f"Unknown service token attempted: {token[:8]}...")
            return None

    def _check_endpoint_permission(
        self, token_obj: InternalServiceToken, request: Request
    ) -> bool:
        """
        Check if the service is allowed to access the requested endpoint.

        Args:
            token_obj: The validated service token
            request: The incoming request

        Returns:
            True if access is allowed, False otherwise
        """
        # If no specific endpoints are configured, allow all
        if not token_obj.allowed_endpoints:
            return True

        endpoint_path = request.path
        request_method = request.method.upper()

        # Check each allowed endpoint pattern
        for pattern in token_obj.allowed_endpoints:
            if self._matches_endpoint_pattern(pattern, endpoint_path, request_method):
                return True

        return False

    def _matches_endpoint_pattern(self, pattern: str, path: str, method: str) -> bool:
        """
        Check if a path/method combination matches an endpoint pattern.

        Pattern formats:
        - "/path/to/endpoint" (any method)
        - "GET /path/to/endpoint" (specific method)
        - "/path/*/wildcard" (wildcard matching)
        - "POST /api/v1/*" (method + wildcard)

        Args:
            pattern: The endpoint pattern to match against
            path: The request path
            method: The request method

        Returns:
            True if the pattern matches, False otherwise
        """
        # Parse pattern for method specification
        if " " in pattern:
            pattern_method, pattern_path = pattern.split(" ", 1)
            # If method is specified, it must match
            if pattern_method.upper() != method:
                return False
        else:
            pattern_path = pattern

        # Convert pattern to regex
        # Replace * with regex wildcard
        regex_pattern = pattern_path.replace("*", "[^/]*")
        regex_pattern = "^" + regex_pattern + "$"

        try:
            return bool(re.match(regex_pattern, path))
        except re.error:
            logger.error(f"Invalid endpoint pattern regex: {pattern}")
            return False

    def _check_rate_limit(self, token_obj: InternalServiceToken) -> bool:
        """
        Check if the service is within its rate limits.

        Args:
            token_obj: The service token to check

        Returns:
            True if within limits, False if rate limited
        """
        try:
            # Get or create rate limit tracker
            rate_limit, created = InternalRateLimit.objects.get_or_create(
                service_token=token_obj,
                defaults={
                    "current_minute": timezone.now().replace(second=0, microsecond=0),
                    "calls_this_minute": 0,
                },
            )

            # Check if within limits
            is_allowed, remaining = rate_limit.check_rate_limit()

            if is_allowed:
                # Record the call
                rate_limit.record_call()
                return True
            else:
                # Record the violation
                rate_limit.record_violation()
                logger.warning(
                    f"Rate limit exceeded for service {token_obj.service_name}: {rate_limit.calls_this_minute}/{token_obj.rate_limit_per_minute}"
                )
                return False

        except Exception as e:
            logger.error(f"Error checking rate limit for {token_obj.service_name}: {e}")
            # Allow the request if we can't check rate limits (fail open for availability)
            return True


class IsInternalServiceOrAuthenticated(BasePermission):
    """
    Permission class that allows access to either internal services or authenticated users.

    This is useful for endpoints that should be accessible to both internal services
    and regular authenticated users (like user management endpoints).
    """

    def has_permission(self, request: Request, view: View) -> bool:
        """
        Check if the request has either internal service or user authentication.

        Args:
            request: The incoming request
            view: The view being accessed

        Returns:
            True if permission is granted, False otherwise
        """
        # First check for internal service authentication
        internal_permission = IsInternalService()
        if internal_permission.has_permission(request, view):
            return True

        # Then check for regular user authentication
        if (
            request.user
            and not isinstance(request.user, AnonymousUser)
            and request.user.is_authenticated
        ):
            logger.info(
                f"API access granted to authenticated user: {request.user.username}"
            )
            return True

        logger.warning(
            f"API access denied - no valid authentication from {request.META.get('REMOTE_ADDR')}"
        )
        return False


class IsInternalServiceWithEndpoint(IsInternalService):
    """
    Permission class that restricts internal services to specific endpoints.

    This class allows you to specify allowed endpoints directly in the permission class,
    overriding any configuration in the database.
    """

    allowed_endpoints: list[str] = []  # Override this in subclasses

    def _check_endpoint_permission(
        self, token_obj: InternalServiceToken, request: Request
    ) -> bool:
        """
        Check endpoint permission using the class-level allowed_endpoints.

        Args:
            token_obj: The validated service token
            request: The incoming request

        Returns:
            True if access is allowed, False otherwise
        """
        if not self.allowed_endpoints:
            # Fall back to database configuration
            return super()._check_endpoint_permission(token_obj, request)

        endpoint_path = request.path
        request_method = request.method.upper()

        # Check each allowed endpoint pattern
        for pattern in self.allowed_endpoints:
            if self._matches_endpoint_pattern(pattern, endpoint_path, request_method):
                return True

        return False


# Specific permission classes for common use cases


class IsAIEngineService(IsInternalServiceWithEndpoint):
    """Permission class specifically for AI Engine service."""

    allowed_endpoints = [
        "GET /users/profile/*",
        "PATCH /users/preferences/*",
        "POST /users/search-history/",
        "GET /listing/listings/",
        "GET /listing/listings/*",
        "POST /internal-api/ai/chat/",
        "GET /internal-api/ai/health/",
    ]


class IsAnalyticsService(IsInternalServiceWithEndpoint):
    """Permission class specifically for Analytics service."""

    allowed_endpoints = [
        "GET /users/search-history/",
        "GET /users/preferences/",
        "GET /listing/listings/",
        "POST /internal-api/analytics/events/",
        "GET /internal-api/analytics/health/",
    ]


class IsNotificationService(IsInternalServiceWithEndpoint):
    """Permission class specifically for Notification service."""

    allowed_endpoints = [
        "GET /users/profile/*",
        "GET /users/preferences/*",
        "POST /internal-api/notifications/send/",
        "GET /internal-api/notifications/health/",
    ]


class IsSelfOrAdmin(BasePermission):
    """
    Autorise l'accès si l'utilisateur connecté est admin
    ou si l'ID demandé correspond à lui-même.
    """

    def has_permission(self, request, view):
        # Récupère l'user_id depuis URL kwargs ou query params ou body (POST)
        user_id = (
            getattr(view, "kwargs", {}).get("user_id")
            or request.query_params.get("user_id")
            or (request.data.get("user_id") if isinstance(getattr(request, "data", None), dict) else None)
        )
        if user_id is None:
            # Pour GET liste, on exige user_id. Pour POST aussi.
            return False
        if not request.user.is_authenticated:
            return False
        return request.user.is_staff or str(request.user.pk) == str(user_id)