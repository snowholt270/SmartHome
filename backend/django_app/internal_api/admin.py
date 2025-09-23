"""
Internal API Admin Configuration

Admin interface configuration for managing internal API tokens,
monitoring API calls, and viewing service statistics.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from typing import Any

from .models import InternalServiceToken, InternalAPICall, InternalRateLimit


@admin.register(InternalServiceToken)
class InternalServiceTokenAdmin(admin.ModelAdmin):
    """
    Admin interface for managing internal service tokens.

    Provides comprehensive management of service authentication tokens
    with security features and monitoring capabilities.
    """

    list_display = [
        "service_name",
        "service_type",
        "is_active",
        "rate_limit_per_minute",
        "last_used_display",
        "created_at",
        "token_preview",
    ]
    list_filter = ["service_type", "is_active", "created_at", "last_used"]
    search_fields = ["service_name", "description", "token"]
    readonly_fields = ["id", "token", "created_at", "last_used", "token_display"]

    fieldsets = [
        (
            "Service Information",
            {"fields": ["service_name", "service_type", "description"]},
        ),
        (
            "Authentication",
            {
                "fields": ["token_display", "is_active", "expires_at"],
                "description": "Token authentication and validity settings",
            },
        ),
        (
            "Access Control",
            {
                "fields": ["allowed_endpoints", "rate_limit_per_minute"],
                "description": "Configure what endpoints this service can access",
            },
        ),
        (
            "Audit Information",
            {
                "fields": ["id", "created_by", "created_at", "last_used"],
                "classes": ["collapse"],
            },
        ),
    ]

    def get_readonly_fields(self, request: Any, obj: Any = None) -> list[str]:
        """Make token read-only after creation."""
        if obj:  # Editing existing object
            return self.readonly_fields + ["service_name"]
        return self.readonly_fields

    def save_model(
        self, request: Any, obj: InternalServiceToken, form: Any, change: bool
    ) -> None:
        """Set created_by field when creating new tokens."""
        if not change:  # Creating new object
            obj.created_by = request.user
            if not obj.token:
                # Auto-generate token if not provided
                import secrets

                obj.token = secrets.token_urlsafe(32)
        super().save_model(request, obj, form, change)

    def token_preview(self, obj: InternalServiceToken) -> str:
        """Show a preview of the token for identification."""
        if obj.token:
            return f"{obj.token[:8]}...{obj.token[-4:]}"
        return "No token"

    token_preview.short_description = "Token Preview"

    def token_display(self, obj: InternalServiceToken) -> str:
        """Display the full token in a secure way."""
        if obj.token:
            return format_html(
                '<code style="background: #f0f0f0; padding: 4px; font-family: monospace;">{}</code>',
                obj.token,
            )
        return "No token generated"

    token_display.short_description = "Full Token"

    def last_used_display(self, obj: InternalServiceToken) -> str:
        """Display last used time in a user-friendly format."""
        if obj.last_used:
            time_diff = timezone.now() - obj.last_used
            if time_diff.days > 0:
                return f"{time_diff.days} days ago"
            elif time_diff.seconds > 3600:
                hours = time_diff.seconds // 3600
                return f"{hours} hours ago"
            elif time_diff.seconds > 60:
                minutes = time_diff.seconds // 60
                return f"{minutes} minutes ago"
            else:
                return "Just now"
        return "Never used"

    last_used_display.short_description = "Last Used"

    def get_queryset(self, request: Any) -> Any:
        """Optimize queryset with related fields."""
        return super().get_queryset(request).select_related("created_by")


@admin.register(InternalAPICall)
class InternalAPICallAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing internal API call logs.

    Provides detailed monitoring and analysis of internal service usage
    for debugging and performance optimization.
    """

    list_display = [
        "created_at",
        "service_name_display",
        "method",
        "endpoint",
        "status",
        "status_code",
        "duration_display",
        "request_size_display",
    ]
    list_filter = [
        "status",
        "method",
        "status_code",
        "created_at",
        "service_token__service_name",
    ]
    search_fields = ["endpoint", "service_token__service_name", "error_message"]
    readonly_fields = [
        "id",
        "service_token",
        "endpoint",
        "method",
        "request_data",
        "request_size",
        "status",
        "status_code",
        "response_data",
        "response_size",
        "duration_ms",
        "created_at",
        "error_message",
        "traceback",
    ]

    date_hierarchy = "created_at"
    ordering = ["-created_at"]

    fieldsets = [
        (
            "Request Information",
            {"fields": ["service_token", "endpoint", "method", "created_at"]},
        ),
        (
            "Request Data",
            {"fields": ["request_data", "request_size"], "classes": ["collapse"]},
        ),
        ("Response Information", {"fields": ["status", "status_code", "duration_ms"]}),
        (
            "Response Data",
            {"fields": ["response_data", "response_size"], "classes": ["collapse"]},
        ),
        (
            "Error Information",
            {"fields": ["error_message", "traceback"], "classes": ["collapse"]},
        ),
    ]

    def has_add_permission(self, request: Any) -> bool:
        """Disable manual creation of API call logs."""
        return False

    def has_change_permission(self, request: Any, obj: Any = None) -> bool:
        """Make API call logs read-only."""
        return False

    def service_name_display(self, obj: InternalAPICall) -> str:
        """Display the service name that made the call."""
        return obj.service_token.service_name

    service_name_display.short_description = "Service"
    service_name_display.admin_order_field = "service_token__service_name"

    def duration_display(self, obj: InternalAPICall) -> str:
        """Display duration in a user-friendly format."""
        if obj.duration_ms < 1000:
            return f"{obj.duration_ms}ms"
        else:
            return f"{obj.duration_ms / 1000:.2f}s"

    duration_display.short_description = "Duration"
    duration_display.admin_order_field = "duration_ms"

    def request_size_display(self, obj: InternalAPICall) -> str:
        """Display request size in a user-friendly format."""
        size = obj.request_size
        if size < 1024:
            return f"{size}B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f}KB"
        else:
            return f"{size / (1024 * 1024):.1f}MB"

    request_size_display.short_description = "Request Size"
    request_size_display.admin_order_field = "request_size"

    def get_queryset(self, request: Any) -> Any:
        """Optimize queryset with related fields."""
        return super().get_queryset(request).select_related("service_token")


@admin.register(InternalRateLimit)
class InternalRateLimitAdmin(admin.ModelAdmin):
    """
    Admin interface for monitoring rate limits.

    Provides real-time monitoring of service rate limits and
    violation tracking for performance management.
    """

    list_display = [
        "service_name_display",
        "calls_this_minute",
        "rate_limit_display",
        "total_calls",
        "violations_count",
        "last_call_display",
    ]
    list_filter = ["violations_count", "last_call_at"]
    search_fields = ["service_token__service_name"]
    readonly_fields = [
        "service_token",
        "current_minute",
        "calls_this_minute",
        "total_calls",
        "last_call_at",
        "violations_count",
        "last_violation_at",
    ]

    fieldsets = [
        ("Service Information", {"fields": ["service_token"]}),
        ("Current Rate Limiting", {"fields": ["current_minute", "calls_this_minute"]}),
        ("Historical Data", {"fields": ["total_calls", "last_call_at"]}),
        (
            "Violations",
            {
                "fields": ["violations_count", "last_violation_at"],
                "classes": ["collapse"],
            },
        ),
    ]

    def has_add_permission(self, request: Any) -> bool:
        """Disable manual creation of rate limit records."""
        return False

    def has_change_permission(self, request: Any, obj: Any = None) -> bool:
        """Make rate limit records read-only."""
        return False

    def service_name_display(self, obj: InternalRateLimit) -> str:
        """Display the service name."""
        return obj.service_token.service_name

    service_name_display.short_description = "Service"
    service_name_display.admin_order_field = "service_token__service_name"

    def rate_limit_display(self, obj: InternalRateLimit) -> str:
        """Display rate limit with current usage."""
        limit = obj.service_token.rate_limit_per_minute
        current = obj.calls_this_minute
        percentage = (current / limit) * 100 if limit > 0 else 0

        color = "green"
        if percentage > 80:
            color = "red"
        elif percentage > 60:
            color = "orange"

        return format_html(
            '<span style="color: {};">{}/{} ({}%)</span>',
            color,
            current,
            limit,
            round(percentage, 1),
        )

    rate_limit_display.short_description = "Rate Limit Usage"

    def last_call_display(self, obj: InternalRateLimit) -> str:
        """Display last call time in a user-friendly format."""
        if obj.last_call_at:
            time_diff = timezone.now() - obj.last_call_at
            if time_diff.days > 0:
                return f"{time_diff.days} days ago"
            elif time_diff.seconds > 3600:
                hours = time_diff.seconds // 3600
                return f"{hours} hours ago"
            elif time_diff.seconds > 60:
                minutes = time_diff.seconds // 60
                return f"{minutes} minutes ago"
            else:
                return "Just now"
        return "Never"

    last_call_display.short_description = "Last Call"

    def get_queryset(self, request: Any) -> Any:
        """Optimize queryset with related fields."""
        return super().get_queryset(request).select_related("service_token")
