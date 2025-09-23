"""
Internal API Middleware

This module contains middleware for handling internal API authentication,
logging, and monitoring across all requests.
"""

import time
import json
import traceback
import logging
from typing import Callable, Optional, Any
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from django.conf import settings

from .models import InternalServiceToken, InternalAPICall

logger = logging.getLogger(__name__)


class InternalAPIMiddleware(MiddlewareMixin):
    """
    Middleware for handling internal API requests.

    This middleware:
    1. Identifies internal API requests
    2. Logs all internal API calls for monitoring
    3. Handles authentication and error logging
    4. Provides performance metrics
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]):
        """Initialize the middleware."""
        self.get_response = get_response
        super().__init__(get_response)

    def process_request(self, request: HttpRequest) -> Optional[HttpResponse]:
        """
        Process incoming requests before they reach the view.

        Args:
            request: The incoming HTTP request

        Returns:
            None to continue processing, or HttpResponse to short-circuit
        """
        # Check if this is an internal API request
        if not self._is_internal_api_request(request):
            return None

        # Start timing the request
        request._internal_api_start_time = time.time()

        # Try to identify the service making the request
        service_token = self._get_service_token(request)
        if service_token:
            try:
                token_obj = InternalServiceToken.objects.get(token=service_token)
                request._internal_service_token = token_obj
                logger.info(
                    f"Internal API request from {token_obj.service_name}: {request.method} {request.path}"
                )
            except InternalServiceToken.DoesNotExist:
                logger.warning(
                    f"Unknown service token in internal API request: {service_token[:8]}..."
                )
        else:
            logger.warning(
                f"Internal API request without service token: {request.method} {request.path}"
            )

        return None

    def process_response(
        self, request: HttpRequest, response: HttpResponse
    ) -> HttpResponse:
        """
        Process the response after the view has completed.

        Args:
            request: The HTTP request
            response: The HTTP response

        Returns:
            The potentially modified response
        """
        # Only process internal API requests
        if not self._is_internal_api_request(request):
            return response

        # Calculate request duration
        start_time = getattr(request, "_internal_api_start_time", time.time())
        duration_ms = int((time.time() - start_time) * 1000)

        # Log the API call
        self._log_api_call(request, response, duration_ms)

        # Add performance headers for internal services
        response["X-Internal-Duration-Ms"] = str(duration_ms)
        response["X-Internal-Timestamp"] = timezone.now().isoformat()

        return response

    def process_exception(
        self, request: HttpRequest, exception: Exception
    ) -> Optional[HttpResponse]:
        """
        Process exceptions that occur during request handling.

        Args:
            request: The HTTP request
            exception: The exception that occurred

        Returns:
            None to continue with default exception handling, or HttpResponse
        """
        # Only process internal API requests
        if not self._is_internal_api_request(request):
            return None

        # Calculate request duration
        start_time = getattr(request, "_internal_api_start_time", time.time())
        duration_ms = int((time.time() - start_time) * 1000)

        # Log the error
        error_message = str(exception)
        error_traceback = traceback.format_exc()

        logger.error(
            f"Internal API error: {error_message}\nTraceback:\n{error_traceback}"
        )

        # Create an error response
        error_response = JsonResponse(
            {
                "error": "Internal server error",
                "message": error_message if settings.DEBUG else "An error occurred",
                "status": "error",
            },
            status=500,
        )

        # Log the API call with error details
        self._log_api_call(
            request,
            error_response,
            duration_ms,
            error_message=error_message,
            error_traceback=error_traceback,
        )

        return error_response

    def _is_internal_api_request(self, request: HttpRequest) -> bool:
        """
        Check if this is an internal API request.

        Internal API requests are identified by:
        1. Path starting with /internal-api/
        2. Presence of X-Internal-Token header
        3. Authorization header with "Internal" scheme

        Args:
            request: The HTTP request

        Returns:
            True if this is an internal API request
        """
        # Check for internal API path
        if request.path.startswith("/internal-api/"):
            return True

        # Check for internal authentication headers
        if self._get_service_token(request):
            return True

        return False

    def _get_service_token(self, request: HttpRequest) -> Optional[str]:
        """
        Extract the service token from request headers.

        Args:
            request: The HTTP request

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
            return auth_header[9:].strip()

        return None

    def _log_api_call(
        self,
        request: HttpRequest,
        response: HttpResponse,
        duration_ms: int,
        error_message: str = "",
        error_traceback: str = "",
    ) -> None:
        """
        Log the API call to the database for monitoring.

        Args:
            request: The HTTP request
            response: The HTTP response
            duration_ms: Request duration in milliseconds
            error_message: Error message if an error occurred
            error_traceback: Full traceback if an error occurred
        """
        try:
            # Get the service token if available
            service_token = getattr(request, "_internal_service_token", None)
            if not service_token:
                # Try to look it up again
                token_str = self._get_service_token(request)
                if token_str:
                    try:
                        service_token = InternalServiceToken.objects.get(
                            token=token_str
                        )
                    except InternalServiceToken.DoesNotExist:
                        pass

            # If we still don't have a service token, we can't log the call
            if not service_token:
                logger.warning(
                    f"Cannot log internal API call - no valid service token: {request.method} {request.path}"
                )
                return

            # Prepare request data
            request_data = None
            if request.method in ["POST", "PUT", "PATCH"]:
                try:
                    if hasattr(request, "body") and request.body:
                        request_data = json.loads(request.body.decode("utf-8"))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    request_data = {"error": "Could not parse request body"}

            # Prepare response data
            response_data = None
            if hasattr(response, "content"):
                try:
                    response_content = response.content.decode("utf-8")
                    if response_content:
                        response_data = json.loads(response_content)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    response_data = {"error": "Could not parse response body"}

            # Determine status
            if error_message:
                status = "error"
            elif response.status_code >= 400:
                if response.status_code == 401:
                    status = "unauthorized"
                elif response.status_code == 429:
                    status = "rate_limited"
                else:
                    status = "error"
            else:
                status = "success"

            # Log the call
            InternalAPICall.log_call(
                service_token=service_token,
                endpoint=request.path,
                method=request.method,
                status=status,
                status_code=response.status_code,
                duration_ms=duration_ms,
                request_data=request_data,
                response_data=response_data,
                error_message=error_message,
                traceback=error_traceback,
            )

        except Exception as e:
            # Don't let logging errors break the request
            logger.error(f"Error logging internal API call: {e}")


class InternalAPISecurityMiddleware(MiddlewareMixin):
    """
    Security middleware specifically for internal API requests.

    This middleware adds extra security headers and validates
    internal requests for security compliance.
    """

    def process_response(
        self, request: HttpRequest, response: HttpResponse
    ) -> HttpResponse:
        """
        Add security headers to internal API responses.

        Args:
            request: The HTTP request
            response: The HTTP response

        Returns:
            The response with added security headers
        """
        # Only process internal API requests
        if not request.path.startswith("/internal-api/"):
            return response

        # Add security headers
        response["X-Content-Type-Options"] = "nosniff"
        response["X-Frame-Options"] = "DENY"
        response["X-XSS-Protection"] = "1; mode=block"
        response["Referrer-Policy"] = "no-referrer"
        response["Content-Security-Policy"] = "default-src 'none'"

        # Add internal API specific headers
        response["X-Internal-API"] = "true"
        response["X-Service-Version"] = getattr(settings, "INTERNAL_API_VERSION", "1.0")

        return response


class InternalAPIThrottleMiddleware(MiddlewareMixin):
    """
    Throttling middleware for internal API requests.

    This provides a backup throttling mechanism in addition to
    the permission-based rate limiting.
    """

    # Simple in-memory cache for request tracking
    # In production, this should use Redis or another shared cache
    _request_counts: dict[str, dict[str, Any]] = {}

    def process_request(self, request: HttpRequest) -> Optional[HttpResponse]:
        """
        Check if the request should be throttled.

        Args:
            request: The HTTP request

        Returns:
            None to continue, or HttpResponse to block the request
        """
        # Only throttle internal API requests
        if not request.path.startswith("/internal-api/"):
            return None

        # Get the service identifier
        service_token = self._get_service_token(request)
        if not service_token:
            # No token means it will be rejected by permissions anyway
            return None

        # Check throttle limits
        if self._is_throttled(service_token):
            logger.warning(
                f"Throttling internal API request from service {service_token[:8]}..."
            )
            return JsonResponse(
                {
                    "error": "Rate limit exceeded",
                    "message": "Too many requests. Please try again later.",
                    "status": "rate_limited",
                },
                status=429,
            )

        return None

    def _get_service_token(self, request: HttpRequest) -> Optional[str]:
        """Extract service token from request headers."""
        token = request.META.get("HTTP_X_INTERNAL_TOKEN")
        if token:
            return token.strip()

        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Internal "):
            return auth_header[9:].strip()

        return None

    def _is_throttled(self, service_token: str) -> bool:
        """
        Check if the service token is currently throttled.

        This is a simple implementation that tracks requests per minute.
        In production, use a more sophisticated caching solution.

        Args:
            service_token: The service token to check

        Returns:
            True if the request should be throttled
        """
        now = time.time()
        current_minute = int(now // 60)

        # Clean up old entries
        self._cleanup_old_entries(current_minute)

        # Get or create entry for this service
        if service_token not in self._request_counts:
            self._request_counts[service_token] = {"minute": current_minute, "count": 0}

        entry = self._request_counts[service_token]

        # Reset count if we're in a new minute
        if entry["minute"] != current_minute:
            entry["minute"] = current_minute
            entry["count"] = 0

        # Increment count
        entry["count"] += 1

        # Check limit (default 200 requests per minute for backup throttling)
        limit = getattr(settings, "INTERNAL_API_THROTTLE_LIMIT", 200)
        return entry["count"] > limit

    def _cleanup_old_entries(self, current_minute: int) -> None:
        """Clean up old entries from the request counts cache."""
        # Remove entries older than 2 minutes
        cutoff = current_minute - 2
        keys_to_remove = [
            key
            for key, value in self._request_counts.items()
            if value["minute"] < cutoff
        ]
        for key in keys_to_remove:
            del self._request_counts[key]
