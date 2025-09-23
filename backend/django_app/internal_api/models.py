"""
Internal API Models

This module defines models for internal API authentication and logging.
These models support secure communication between the AI Engine and Django backend.
"""

from django.db import models
# from django.contrib.auth.models import User
from django.utils import timezone
from typing import Optional
import uuid
from django.conf import settings


class InternalServiceToken(models.Model):
    """
    Authentication tokens for internal services (AI Engine, etc.).

    These tokens allow secure service-to-service communication without
    requiring user authentication. Each service gets a unique token.
    """

    SERVICE_TYPES = [
        ("ai_engine", "AI Engine"),
        ("analytics", "Analytics Service"),
        ("notification", "Notification Service"),
        ("cache_manager", "Cache Manager"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service_name = models.CharField(
        max_length=100, unique=True, help_text="Unique name for the service"
    )
    service_type = models.CharField(
        max_length=20, choices=SERVICE_TYPES, help_text="Type of service"
    )
    token = models.CharField(
        max_length=64, unique=True, help_text="Authentication token"
    )
    description = models.TextField(
        blank=True, help_text="Description of what this service does"
    )

    # Access control
    is_active = models.BooleanField(
        default=True, help_text="Whether this token is currently active"
    )
    allowed_endpoints = models.JSONField(
        default=list, help_text="List of allowed endpoint patterns"
    )
    rate_limit_per_minute = models.PositiveIntegerField(
        default=100, help_text="Maximum requests per minute"
    )

    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        help_text="Admin who created this token",
    )
    last_used = models.DateTimeField(
        null=True, blank=True, help_text="When this token was last used"
    )
    expires_at = models.DateTimeField(
        null=True, blank=True, help_text="Optional expiration date"
    )

    class Meta:
        db_table = "internal_service_tokens"
        verbose_name = "Internal Service Token"
        verbose_name_plural = "Internal Service Tokens"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.service_name} ({self.service_type})"

    def is_expired(self) -> bool:
        """Check if the token has expired."""
        if self.expires_at is None:
            return False
        return timezone.now() > self.expires_at

    def is_valid(self) -> bool:
        """Check if the token is valid for use."""
        return self.is_active and not self.is_expired()

    def update_last_used(self) -> None:
        """Update the last_used timestamp."""
        self.last_used = timezone.now()
        self.save(update_fields=["last_used"])


class InternalAPICall(models.Model):
    """
    Log of internal API calls for monitoring and debugging.

    Tracks all API calls made by internal services for security,
    debugging, and performance monitoring purposes.
    """

    STATUS_CHOICES = [
        ("success", "Success"),
        ("error", "Error"),
        ("unauthorized", "Unauthorized"),
        ("rate_limited", "Rate Limited"),
        ("timeout", "Timeout"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service_token = models.ForeignKey(
        InternalServiceToken,
        on_delete=models.CASCADE,
        help_text="Service that made the call",
    )

    # Request details
    endpoint = models.CharField(
        max_length=200, help_text="API endpoint that was called"
    )
    method = models.CharField(max_length=10, help_text="HTTP method (GET, POST, etc.)")
    request_data = models.JSONField(
        null=True, blank=True, help_text="Request payload (truncated if large)"
    )
    request_size = models.PositiveIntegerField(
        default=0, help_text="Size of request in bytes"
    )

    # Response details
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, help_text="Result status"
    )
    status_code = models.PositiveIntegerField(help_text="HTTP status code")
    response_data = models.JSONField(
        null=True, blank=True, help_text="Response payload (truncated if large)"
    )
    response_size = models.PositiveIntegerField(
        default=0, help_text="Size of response in bytes"
    )

    # Performance metrics
    duration_ms = models.PositiveIntegerField(
        help_text="Request duration in milliseconds"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, help_text="When the call was made"
    )

    # Error tracking
    error_message = models.TextField(
        blank=True, help_text="Error message if call failed"
    )
    traceback = models.TextField(blank=True, help_text="Full traceback for debugging")

    class Meta:
        db_table = "internal_api_calls"
        verbose_name = "Internal API Call"
        verbose_name_plural = "Internal API Calls"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["service_token", "created_at"]),
            models.Index(fields=["endpoint", "created_at"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.service_token.service_name} -> {self.method} {self.endpoint} ({self.status})"

    @classmethod
    def log_call(
        cls,
        service_token: InternalServiceToken,
        endpoint: str,
        method: str,
        status: str,
        status_code: int,
        duration_ms: int,
        request_data: Optional[dict] = None,
        response_data: Optional[dict] = None,
        error_message: str = "",
        traceback: str = "",
    ) -> "InternalAPICall":
        """
        Convenience method to log an API call.

        Args:
            service_token: The service that made the call
            endpoint: API endpoint
            method: HTTP method
            status: Call status (success, error, etc.)
            status_code: HTTP status code
            duration_ms: Duration in milliseconds
            request_data: Request payload (optional)
            response_data: Response payload (optional)
            error_message: Error message if failed
            traceback: Full traceback if failed

        Returns:
            Created InternalAPICall instance
        """
        # Truncate large payloads to prevent database bloat
        max_data_size = 10000  # 10KB limit

        if request_data and len(str(request_data)) > max_data_size:
            request_data = {"truncated": True, "size": len(str(request_data))}

        if response_data and len(str(response_data)) > max_data_size:
            response_data = {"truncated": True, "size": len(str(response_data))}

        return cls.objects.create(
            service_token=service_token,
            endpoint=endpoint,
            method=method,
            request_data=request_data,
            request_size=len(str(request_data)) if request_data else 0,
            status=status,
            status_code=status_code,
            response_data=response_data,
            response_size=len(str(response_data)) if response_data else 0,
            duration_ms=duration_ms,
            error_message=error_message,
            traceback=traceback,
        )


class InternalRateLimit(models.Model):
    """
    Rate limiting tracking for internal services.

    Tracks API call rates per service to prevent abuse and
    ensure fair resource usage across internal services.
    """

    service_token = models.OneToOneField(
        InternalServiceToken,
        on_delete=models.CASCADE,
        help_text="Service being tracked",
    )

    # Current minute tracking
    current_minute = models.DateTimeField(help_text="Current minute being tracked")
    calls_this_minute = models.PositiveIntegerField(
        default=0, help_text="Number of calls in current minute"
    )

    # Historical tracking
    total_calls = models.PositiveIntegerField(
        default=0, help_text="Total calls ever made"
    )
    last_call_at = models.DateTimeField(
        null=True, blank=True, help_text="When last call was made"
    )

    # Rate limit violations
    violations_count = models.PositiveIntegerField(
        default=0, help_text="Number of times rate limit was exceeded"
    )
    last_violation_at = models.DateTimeField(
        null=True, blank=True, help_text="When last violation occurred"
    )

    class Meta:
        db_table = "internal_rate_limits"
        verbose_name = "Internal Rate Limit"
        verbose_name_plural = "Internal Rate Limits"

    def __str__(self) -> str:
        return f"{self.service_token.service_name} - {self.calls_this_minute}/{self.service_token.rate_limit_per_minute} calls"

    def check_rate_limit(self) -> tuple[bool, int]:
        """
        Check if service is within rate limits.

        Returns:
            Tuple of (is_allowed, remaining_calls)
        """
        now = timezone.now()
        current_minute = now.replace(second=0, microsecond=0)

        # Reset counter if we're in a new minute
        if self.current_minute != current_minute:
            self.current_minute = current_minute
            self.calls_this_minute = 0
            self.save(update_fields=["current_minute", "calls_this_minute"])

        # Check if we're within limits
        limit = self.service_token.rate_limit_per_minute
        remaining = max(0, limit - self.calls_this_minute)
        is_allowed = self.calls_this_minute < limit

        return is_allowed, remaining

    def record_call(self) -> None:
        """Record a successful API call."""
        now = timezone.now()
        current_minute = now.replace(second=0, microsecond=0)

        # Ensure we're tracking the current minute
        if self.current_minute != current_minute:
            self.current_minute = current_minute
            self.calls_this_minute = 0

        # Increment counters
        self.calls_this_minute += 1
        self.total_calls += 1
        self.last_call_at = now

        self.save(
            update_fields=[
                "current_minute",
                "calls_this_minute",
                "total_calls",
                "last_call_at",
            ]
        )

    def record_violation(self) -> None:
        """Record a rate limit violation."""
        now = timezone.now()
        self.violations_count += 1
        self.last_violation_at = now
        self.save(update_fields=["violations_count", "last_violation_at"])
