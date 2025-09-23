"""
Chat Serializers

Serializers for chat API endpoints, handling message validation,
session management, and response formatting.
"""

from rest_framework import serializers
from django.utils import timezone
from typing import Dict, Any, List, Optional
import re

from .models import ChatSession, Message, SearchContext


class MessageRequestSerializer(serializers.Serializer):
    """Serializer for incoming user messages."""

    message = serializers.CharField(
        max_length=2000, min_length=1, help_text="User message content"
    )
    session_token = serializers.CharField(
        max_length=64, help_text="Session token for anonymous users"
    )
    platform = serializers.CharField(
        max_length=50,
        required=False,
        default="web",
        help_text="Platform sending the message (web, telegram, mobile)",
    )

    def validate_message(self, value: str) -> str:
        """Validate message content."""
        # Remove excessive whitespace
        value = " ".join(value.split())

        # Check for minimum meaningful content
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Message too short")

        # Basic content filtering (will be enhanced by guards)
        prohibited_patterns = [
            r"<script",
            r"javascript:",
            r"data:",
            r"eval\(",
            r"function\(",
        ]

        for pattern in prohibited_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                raise serializers.ValidationError("Message contains prohibited content")

        return value

    def validate_session_token(self, value: str) -> str:
        """Validate session token format."""
        if not re.match(r"^[a-f0-9]{32}$", value):
            raise serializers.ValidationError("Invalid session token format")
        return value


class MessageResponseSerializer(serializers.Serializer):
    """Serializer for AI response messages."""

    content = serializers.CharField(help_text="AI response content")
    formatted_content = serializers.CharField(
        required=False, help_text="Formatted content (markdown, etc.)"
    )
    intent = serializers.CharField(required=False, help_text="Detected user intent")
    confidence_score = serializers.FloatField(
        required=False, help_text="AI confidence score"
    )
    processing_time_ms = serializers.IntegerField(
        required=False, help_text="Processing time in milliseconds"
    )
    property_results = serializers.ListField(
        required=False, help_text="Property search results"
    )
    search_filters = serializers.DictField(
        required=False, help_text="Applied search filters"
    )
    suggestions = serializers.ListField(
        required=False, help_text="Follow-up suggestions"
    )


class SessionStartRequestSerializer(serializers.Serializer):
    """Serializer for starting a new chat session."""

    platform = serializers.CharField(
        max_length=50,
        required=False,
        default="web",
        help_text="Platform starting the session",
    )
    user_agent = serializers.CharField(
        max_length=500, required=False, help_text="User agent string"
    )
    initial_context = serializers.DictField(
        required=False, default=dict, help_text="Initial context data"
    )


class SessionResponseSerializer(serializers.ModelSerializer):
    """Serializer for chat session responses."""

    rate_limit_info = serializers.SerializerMethodField()
    session_info = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = [
            "session_token",
            "session_type",
            "status",
            "message_count",
            "created_at",
            "expires_at",
            "rate_limit_info",
            "session_info",
        ]
        read_only_fields = ["session_token", "created_at"]

    def get_rate_limit_info(self, obj: ChatSession) -> Dict[str, Any]:
        """Get rate limiting information."""
        now = timezone.now()

        # Handle case where rate_limit_reset_at might be None
        if obj.rate_limit_reset_at:
            seconds_until_reset = max(
                0, int((obj.rate_limit_reset_at - now).total_seconds())
            )
        else:
            seconds_until_reset = 0

        return {
            "messages_remaining": max(0, 5 - obj.messages_in_current_window),
            "reset_in_seconds": seconds_until_reset,
            "total_messages": obj.message_count,
        }

    def get_session_info(self, obj: ChatSession) -> Dict[str, Any]:
        """Get session information."""
        # Handle case where expires_at might be None (defensive programming)
        if obj.expires_at:
            hours_until_expiry = max(
                0, (obj.expires_at - timezone.now()).total_seconds() / 3600
            )
        else:
            hours_until_expiry = 0

        return {
            "is_expired": obj.is_expired(),
            "is_rate_limited": obj.is_rate_limited(),
            "hours_until_expiry": hours_until_expiry,
        }


class MessageListSerializer(serializers.ModelSerializer):
    """Serializer for listing messages in a session."""

    class Meta:
        model = Message
        fields = [
            "id",
            "message_type",
            "content",
            "formatted_content",
            "intent",
            "confidence_score",
            "property_results",
            "search_filters",
            "created_at",
            "status",
        ]
        read_only_fields = ["id", "created_at"]


class SearchContextSerializer(serializers.ModelSerializer):
    """Serializer for search context data."""

    current_filters = serializers.SerializerMethodField()

    class Meta:
        model = SearchContext
        fields = [
            "location",
            "property_type",
            "min_price",
            "max_price",
            "min_bedrooms",
            "max_bedrooms",
            "min_bathrooms",
            "budget_range",
            "lifestyle_preferences",
            "search_count",
            "current_filters",
        ]
        read_only_fields = ["search_count"]

    def get_current_filters(self, obj: SearchContext) -> Dict[str, Any]:
        """Get current search filters as dictionary."""
        return obj.get_search_filters()


class SearchRequestSerializer(serializers.Serializer):
    """Serializer for direct property search requests."""

    session_token = serializers.CharField(max_length=64)
    location = serializers.CharField(
        max_length=200, required=False, help_text="Search location"
    )
    property_type = serializers.CharField(
        max_length=50, required=False, help_text="Property type"
    )
    min_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, help_text="Minimum price"
    )
    max_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, help_text="Maximum price"
    )
    min_bedrooms = serializers.IntegerField(
        min_value=0, required=False, help_text="Minimum bedrooms"
    )
    max_bedrooms = serializers.IntegerField(
        min_value=0, required=False, help_text="Maximum bedrooms"
    )
    min_bathrooms = serializers.DecimalField(
        max_digits=3,
        decimal_places=1,
        min_value=0,
        required=False,
        help_text="Minimum bathrooms",
    )
    additional_filters = serializers.DictField(
        required=False, help_text="Additional search filters"
    )

    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate search request data."""
        # Ensure price range is logical
        min_price = data.get("min_price")
        max_price = data.get("max_price")

        if min_price and max_price and min_price > max_price:
            raise serializers.ValidationError(
                "Minimum price cannot be greater than maximum price"
            )

        # Ensure bedroom range is logical
        min_bedrooms = data.get("min_bedrooms")
        max_bedrooms = data.get("max_bedrooms")

        if min_bedrooms and max_bedrooms and min_bedrooms > max_bedrooms:
            raise serializers.ValidationError(
                "Minimum bedrooms cannot be greater than maximum bedrooms"
            )

        return data


class ChatHealthSerializer(serializers.Serializer):
    """Serializer for chat service health check."""

    status = serializers.CharField()
    timestamp = serializers.DateTimeField()
    active_sessions = serializers.IntegerField()
    total_messages_today = serializers.IntegerField()
    avg_response_time_ms = serializers.FloatField(required=False)
    rate_limit_violations = serializers.IntegerField()
    error_rate = serializers.FloatField()


class ErrorResponseSerializer(serializers.Serializer):
    """Serializer for error responses."""

    error = serializers.CharField(help_text="Error message")
    error_code = serializers.CharField(
        required=False, help_text="Error code for categorization"
    )
    details = serializers.DictField(
        required=False, help_text="Additional error details"
    )
    timestamp = serializers.DateTimeField(default=timezone.now)
    request_id = serializers.CharField(
        required=False, help_text="Request ID for debugging"
    )


class ConversationHistorySerializer(serializers.Serializer):
    """Serializer for conversation history response."""

    session = SessionResponseSerializer()
    messages = MessageListSerializer(many=True)
    search_context = SearchContextSerializer(required=False)
    total_messages = serializers.IntegerField()
    page = serializers.IntegerField(default=1)
    has_more = serializers.BooleanField(default=False)


# Additional serializers for views.py compatibility
class ChatSessionSerializer(SessionResponseSerializer):
    """Alias for SessionResponseSerializer to match views.py imports."""

    pass


class MessageSerializer(MessageListSerializer):
    """Alias for MessageListSerializer to match views.py imports."""

    pass


class CreateSessionSerializer(SessionStartRequestSerializer):
    """Alias for SessionStartRequestSerializer to match views.py imports."""

    pass


class SendMessageSerializer(MessageRequestSerializer):
    """Alias for MessageRequestSerializer to match views.py imports."""

    pass
