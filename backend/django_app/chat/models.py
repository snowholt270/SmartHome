"""
Chat Models

Models for managing user chat sessions, messages, and search contexts.
Supports both anonymous and authenticated users with session-based management.
"""
from django.conf import settings
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinLengthValidator, MaxLengthValidator
from typing import Dict, Any, Optional
import uuid
import json
from datetime import timedelta


def generate_session_token():
    """Generate a unique session token."""
    return str(uuid.uuid4()).replace("-", "")


def default_expiry_time():
    """Generate default expiry time (24 hours from now)."""
    return timezone.now() + timedelta(hours=24)


def default_rate_limit_reset():
    """Generate default rate limit reset time (1 minute from now)."""
    return timezone.now() + timedelta(minutes=1)
    """Generate default expiry time (24 hours from now)."""
    return timezone.now() + timedelta(hours=24)


class ChatSession(models.Model):
    """
    Chat session model for managing user conversations.

    Supports both anonymous users (via session_token) and authenticated users.
    Sessions automatically expire after 24 hours of inactivity.
    """

    SESSION_TYPES = [
        ("anonymous", "Anonymous User"),
        ("authenticated", "Authenticated User"),
        ("telegram", "Telegram User"),
    ]

    SESSION_STATUS = [
        ("active", "Active"),
        ("expired", "Expired"),
        ("blocked", "Blocked"),
        ("rate_limited", "Rate Limited"),
    ]

    # Core fields
    session_token = models.CharField(
        max_length=64,
        unique=True,
        default=generate_session_token,
        help_text="Unique session identifier for anonymous users",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Authenticated user (null for anonymous sessions)",
    )
    session_type = models.CharField(
        max_length=20,
        choices=SESSION_TYPES,
        default="anonymous",
        help_text="Type of user session",
    )
    status = models.CharField(
        max_length=20,
        choices=SESSION_STATUS,
        default="active",
        help_text="Current session status",
    )

    # Session metadata
    ip_address = models.GenericIPAddressField(
        null=True, blank=True, help_text="IP address of the user"
    )
    user_agent = models.TextField(
        blank=True, null=True, help_text="User agent string from browser/app"
    )
    platform = models.CharField(
        max_length=50, blank=True, help_text="Platform (web, telegram, mobile)"
    )

    # Rate limiting and usage
    message_count = models.PositiveIntegerField(
        default=0, help_text="Total messages sent in this session"
    )
    last_message_at = models.DateTimeField(
        null=True, blank=True, help_text="Timestamp of last message"
    )
    rate_limit_reset_at = models.DateTimeField(
        null=True, blank=True, help_text="When rate limit counter resets"
    )
    messages_in_current_window = models.PositiveIntegerField(
        default=0, help_text="Messages in current rate limit window"
    )

    # Session lifecycle
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(
        default=default_expiry_time, help_text="Session expiration time"
    )

    # Context and preferences
    context_data = models.JSONField(
        default=dict, help_text="Session context and user preferences"
    )
    search_preferences = models.JSONField(
        default=dict, help_text="User's search preferences and filters"
    )

    class Meta:
        db_table = "chat_sessions"
        indexes = [
            models.Index(fields=["session_token"]),
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["status", "expires_at"]),
            models.Index(fields=["ip_address", "created_at"]),
        ]

    def __str__(self) -> str:
        if self.user:
            return f"Chat Session: {self.user.username} ({self.session_token[:8]}...)"
        return f"Anonymous Session: {self.session_token[:8]}..."

    def is_expired(self) -> bool:
        """Check if session is expired."""
        if not self.expires_at:
            return True  # If no expiry time is set, consider it expired
        return timezone.now() > self.expires_at

    def is_rate_limited(self) -> bool:
        """Check if session is currently rate limited."""
        now = timezone.now()

        # Initialize rate_limit_reset_at if not set
        if self.rate_limit_reset_at is None:
            self.rate_limit_reset_at = now + timedelta(minutes=1)
            self.messages_in_current_window = 0
            self.save(
                update_fields=["messages_in_current_window", "rate_limit_reset_at"]
            )
            return False

        # Reset rate limit window if needed
        if now > self.rate_limit_reset_at:
            self.messages_in_current_window = 0
            self.rate_limit_reset_at = now + timedelta(minutes=1)
            self.save(
                update_fields=["messages_in_current_window", "rate_limit_reset_at"]
            )

        # Check if under rate limit (5 messages per minute)
        return self.messages_in_current_window >= 5

    def increment_message_count(self) -> None:
        """Increment message count and update timestamps."""
        now = timezone.now()
        self.message_count += 1
        self.last_message_at = now
        self.messages_in_current_window += 1
        self.save(
            update_fields=[
                "message_count",
                "last_message_at",
                "messages_in_current_window",
            ]
        )

    def extend_session(self) -> None:
        """Extend session expiration by 24 hours."""
        self.expires_at = timezone.now() + timedelta(hours=24)
        self.save(update_fields=["expires_at"])

    def update_context(self, key: str, value: Any) -> None:
        """Update session context data."""
        self.context_data[key] = value
        self.save(update_fields=["context_data"])

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get value from session context."""
        return self.context_data.get(key, default)


class Message(models.Model):
    """
    Individual message in a chat session.

    Stores both user messages and AI responses with metadata
    for debugging and analytics.
    """

    MESSAGE_TYPES = [
        ("user", "User Message"),
        ("ai", "AI Response"),
        ("system", "System Message"),
        ("error", "Error Message"),
    ]

    MESSAGE_STATUS = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("blocked", "Blocked"),
    ]

    # Core fields
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="messages",
        help_text="Chat session this message belongs to",
    )
    message_type = models.CharField(
        max_length=10, choices=MESSAGE_TYPES, help_text="Type of message"
    )
    status = models.CharField(
        max_length=15,
        choices=MESSAGE_STATUS,
        default="pending",
        help_text="Processing status of message",
    )

    # Message content
    content = models.TextField(
        validators=[MaxLengthValidator(2000)],
        help_text="Message content (max 2000 characters)",
    )
    formatted_content = models.TextField(
        blank=True, help_text="Formatted version for display (markdown, etc.)"
    )

    # Metadata
    intent = models.CharField(
        max_length=50,
        blank=True,
        help_text="Detected user intent (search, question, etc.)",
    )
    confidence_score = models.FloatField(
        null=True, blank=True, help_text="AI confidence score for response"
    )
    processing_time_ms = models.PositiveIntegerField(
        null=True, blank=True, help_text="Time taken to process message (milliseconds)"
    )

    # AI-specific fields
    model_used = models.CharField(
        max_length=50, blank=True, help_text="AI model used for response"
    )
    tokens_used = models.PositiveIntegerField(
        null=True, blank=True, help_text="Number of tokens consumed"
    )

    # Property search results (if applicable)
    property_results = models.JSONField(
        default=list, help_text="Property search results attached to this message"
    )
    search_filters = models.JSONField(
        default=dict, help_text="Search filters used for property queries"
    )

    # Error handling
    error_message = models.TextField(
        blank=True, help_text="Error message if processing failed"
    )
    error_code = models.CharField(
        max_length=50, blank=True, help_text="Error code for categorizing failures"
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(
        null=True, blank=True, help_text="When message processing completed"
    )

    class Meta:
        db_table = "chat_messages"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["session", "created_at"]),
            models.Index(fields=["message_type", "status"]),
            models.Index(fields=["intent", "created_at"]),
        ]

    def __str__(self) -> str:
        content_preview = (
            self.content[:50] + "..." if len(self.content) > 50 else self.content
        )
        return f"{self.message_type.title()}: {content_preview}"

    def mark_processing(self) -> None:
        """Mark message as being processed."""
        self.status = "processing"
        self.save(update_fields=["status"])

    def mark_completed(self, processing_time_ms: Optional[int] = None) -> None:
        """Mark message as completed with optional timing."""
        self.status = "completed"
        self.processed_at = timezone.now()
        if processing_time_ms is not None:
            self.processing_time_ms = processing_time_ms
        self.save(update_fields=["status", "processed_at", "processing_time_ms"])

    def mark_failed(self, error_message: str, error_code: str = "") -> None:
        """Mark message as failed with error details."""
        self.status = "failed"
        self.error_message = error_message
        self.error_code = error_code
        self.processed_at = timezone.now()
        self.save(
            update_fields=["status", "error_message", "error_code", "processed_at"]
        )

    def add_property_results(self, properties: list, filters: dict) -> None:
        """Add property search results to message."""
        self.property_results = properties
        self.search_filters = filters
        self.save(update_fields=["property_results", "search_filters"])


class SearchContext(models.Model):
    """
    Search context tracking for user sessions.

    Maintains user's current search criteria and preferences
    across multiple messages in a conversation.
    """

    session = models.OneToOneField(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="search_context",
        help_text="Associated chat session",
    )

    # Current search criteria
    location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Current search location (city, neighborhood, etc.)",
    )
    property_type = models.CharField(
        max_length=50,
        blank=True,
        help_text="Property type preference (house, condo, etc.)",
    )
    min_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Minimum price filter",
    )
    max_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Maximum price filter",
    )
    min_bedrooms = models.PositiveIntegerField(
        null=True, blank=True, help_text="Minimum bedrooms"
    )
    max_bedrooms = models.PositiveIntegerField(
        null=True, blank=True, help_text="Maximum bedrooms"
    )
    min_bathrooms = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="Minimum bathrooms",
    )

    # Advanced filters
    additional_filters = models.JSONField(
        default=dict, help_text="Additional search filters (pool, garage, etc.)"
    )

    # User preferences
    budget_range = models.CharField(
        max_length=50, blank=True, help_text="User's budget range description"
    )
    lifestyle_preferences = models.JSONField(
        default=list, help_text="Lifestyle preferences (quiet, walkable, etc.)"
    )

    # Search history
    search_count = models.PositiveIntegerField(
        default=0, help_text="Number of searches performed"
    )
    last_search_at = models.DateTimeField(
        null=True, blank=True, help_text="Timestamp of last search"
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "chat_search_contexts"
        indexes = [
            models.Index(fields=["location", "property_type"]),
            models.Index(fields=["min_price", "max_price"]),
        ]

    def __str__(self) -> str:
        if self.location and self.property_type:
            return f"Search: {self.property_type} in {self.location}"
        elif self.location:
            return f"Search: {self.location}"
        elif self.property_type:
            return f"Search: {self.property_type}"
        return f"Search Context: Session {self.session.session_token[:8]}..."

    def update_search_criteria(self, **criteria) -> None:
        """Update search criteria and increment search count."""
        for key, value in criteria.items():
            if hasattr(self, key):
                setattr(self, key, value)

        self.search_count += 1
        self.last_search_at = timezone.now()
        self.save()

    def get_search_filters(self) -> Dict[str, Any]:
        """Get current search filters as dictionary."""
        filters = {}

        if self.location:
            filters["location"] = self.location
        if self.property_type:
            filters["property_type"] = self.property_type
        if self.min_price:
            filters["min_price"] = float(self.min_price)
        if self.max_price:
            filters["max_price"] = float(self.max_price)
        if self.min_bedrooms:
            filters["min_bedrooms"] = self.min_bedrooms
        if self.max_bedrooms:
            filters["max_bedrooms"] = self.max_bedrooms
        if self.min_bathrooms:
            filters["min_bathrooms"] = float(self.min_bathrooms)

        # Add additional filters
        filters.update(self.additional_filters)

        return filters

    def clear_search_criteria(self) -> None:
        """Clear all search criteria."""
        self.location = ""
        self.property_type = ""
        self.min_price = None
        self.max_price = None
        self.min_bedrooms = None
        self.max_bedrooms = None
        self.min_bathrooms = None
        self.additional_filters = {}
        self.save()


class ChatAnalytics(models.Model):
    """
    Analytics tracking for chat sessions.

    Tracks usage patterns, popular queries, and system performance
    for improving the chat experience.
    """

    # Time period
    date = models.DateField(default=timezone.now, help_text="Analytics date")
    hour = models.PositiveIntegerField(help_text="Hour of day (0-23)")

    # Usage metrics
    total_sessions = models.PositiveIntegerField(
        default=0, help_text="Total chat sessions started"
    )
    total_messages = models.PositiveIntegerField(
        default=0, help_text="Total messages processed"
    )
    unique_users = models.PositiveIntegerField(
        default=0, help_text="Unique users (by IP for anonymous)"
    )

    # Performance metrics
    avg_response_time_ms = models.PositiveIntegerField(
        null=True, blank=True, help_text="Average response time in milliseconds"
    )
    error_count = models.PositiveIntegerField(
        default=0, help_text="Number of errors encountered"
    )
    rate_limit_hits = models.PositiveIntegerField(
        default=0, help_text="Number of rate limit violations"
    )

    # Popular queries
    top_intents = models.JSONField(default=dict, help_text="Most common user intents")
    popular_locations = models.JSONField(
        default=dict, help_text="Most searched locations"
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "chat_analytics"
        unique_together = ["date", "hour"]
        indexes = [
            models.Index(fields=["date", "hour"]),
        ]

    def __str__(self) -> str:
        return f"Analytics: {self.date} {self.hour:02d}:00 ({self.total_sessions} sessions)"
