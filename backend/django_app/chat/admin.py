"""
Chat Admin Configuration

Django admin interface for managing chat sessions, messages,
and monitoring chat service usage.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count
from django.urls import reverse
from django.utils.safestring import mark_safe
import json

from .models import ChatSession, Message


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """
    Admin interface for ChatSession model.

    Provides comprehensive session management with filtering,
    search, and analytics capabilities.
    """

    list_display = [
        "session_token_short",
        "status",
        "message_count",
        "created_at",
        "expires_at",
        "duration",
        "ip_address",
        "view_messages_link",
    ]

    list_filter = [
        "status",
        "session_type",
        "created_at",
        "expires_at",
        ("created_at", admin.DateFieldListFilter),
    ]

    search_fields = ["session_token", "ip_address", "user_agent"]

    readonly_fields = [
        "session_token",
        "created_at",
        "updated_at",
        "last_message_at",
        "rate_limit_reset_at",
        "messages_in_current_window",
        "context_display",
        "message_count_actual",
        "duration_display",
    ]

    fields = [
        "session_token",
        "status",
        "session_type",
        "user",
        "ip_address",
        "user_agent",
        "platform",
        "created_at",
        "updated_at",
        "expires_at",
        "last_message_at",
        "message_count",
        "message_count_actual",
        "duration_display",
        "rate_limit_reset_at",
        "messages_in_current_window",
        "context_display",
    ]

    ordering = ["-created_at"]

    actions = ["deactivate_sessions", "extend_sessions", "cleanup_sessions"]

    def session_token_short(self, obj):
        """Display shortened session token."""
        return f"{str(obj.session_token)[:8]}..."

    session_token_short.short_description = "Session"

    def duration(self, obj):
        """Calculate and display session duration."""
        if obj.last_message_at:
            delta = obj.last_message_at - obj.created_at
        else:
            delta = timezone.now() - obj.created_at

        hours = int(delta.total_seconds() // 3600)
        minutes = int((delta.total_seconds() % 3600) // 60)

        if hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"

    duration.short_description = "Duration"

    def view_messages_link(self, obj):
        """Create link to view messages for this session."""
        url = reverse("admin:chat_message_changelist")
        url += f"?session__session_token__exact={obj.session_token}"
        return format_html(
            '<a href="{}">View Messages ({})</a>', url, obj.message_count
        )

    view_messages_link.short_description = "Messages"

    def context_display(self, obj):
        """Display session context in formatted JSON."""
        if obj.context_data:
            formatted_json = json.dumps(obj.context_data, indent=2)
            return format_html(
                '<pre style="background: #f8f8f8; padding: 10px;">{}</pre>',
                formatted_json,
            )
        return "No context data"

    context_display.short_description = "Context Data"

    def message_count_actual(self, obj):
        """Get actual message count from database."""
        return obj.messages.count()

    message_count_actual.short_description = "Actual Message Count"

    def duration_display(self, obj):
        """Detailed duration display."""
        if obj.last_message_at:
            total_duration = obj.last_message_at - obj.created_at
            active_duration = obj.last_message_at - obj.created_at
        else:
            total_duration = timezone.now() - obj.created_at
            active_duration = total_duration

        def format_duration(delta):
            total_seconds = int(delta.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

        return f"Total: {format_duration(total_duration)}"

    duration_display.short_description = "Session Duration"

    def deactivate_sessions(self, request, queryset):
        """Admin action to deactivate selected sessions."""
        updated = queryset.update(status="expired")
        self.message_user(request, f"Deactivated {updated} sessions.")

    deactivate_sessions.short_description = "Deactivate selected sessions"

    def extend_sessions(self, request, queryset):
        """Admin action to extend selected sessions."""
        from datetime import timedelta

        new_expiry = timezone.now() + timedelta(hours=2)
        updated = queryset.filter(status="active").update(expires_at=new_expiry)
        self.message_user(request, f"Extended {updated} active sessions by 2 hours.")

    extend_sessions.short_description = "Extend selected sessions by 2 hours"

    def cleanup_sessions(self, request, queryset):
        """Admin action to cleanup expired sessions."""
        expired_sessions = queryset.filter(
            expires_at__lt=timezone.now(), status="active"
        )
        count = expired_sessions.count()
        expired_sessions.update(status="expired")
        self.message_user(request, f"Cleaned up {count} expired sessions.")

    cleanup_sessions.short_description = "Cleanup expired sessions"

    def get_queryset(self, request):
        """Optimize queryset with annotations."""
        return (
            super()
            .get_queryset(request)
            .annotate(actual_message_count=Count("messages"))
        )


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """
    Admin interface for Message model.

    Provides message viewing, filtering, and analysis capabilities
    with conversation context.
    """

    list_display = [
        "id",
        "session_token_short",
        "message_type",
        "content_preview",
        "created_at",
        "status",
        "has_metadata",
    ]

    list_filter = [
        "message_type",
        "status",
        "created_at",
        ("created_at", admin.DateFieldListFilter),
        "session__status",
    ]

    search_fields = ["content", "session__session_token", "intent"]

    readonly_fields = [
        "session",
        "created_at",
        "processed_at",
        "metadata_display",
        "content_length",
        "conversation_context",
    ]

    fields = [
        "session",
        "message_type",
        "status",
        "content",
        "content_length",
        "formatted_content",
        "intent",
        "confidence_score",
        "created_at",
        "processed_at",
        "processing_time_ms",
        "model_used",
        "tokens_used",
        "error_message",
        "error_code",
        "metadata_display",
        "conversation_context",
    ]

    ordering = ["-created_at"]

    raw_id_fields = ["session"]

    actions = ["export_conversation", "delete_user_data"]

    def session_token_short(self, obj):
        """Display shortened session token."""
        return f"{str(obj.session.session_token)[:8]}..."

    session_token_short.short_description = "Session"

    def content_preview(self, obj):
        """Display content preview with truncation."""
        content = obj.content
        if len(content) > 100:
            return f"{content[:100]}..."
        return content

    content_preview.short_description = "Content"

    def has_metadata(self, obj):
        """Check if message has metadata."""
        return bool(obj.property_results or obj.search_filters)

    has_metadata.boolean = True
    has_metadata.short_description = "Has Metadata"

    def metadata_display(self, obj):
        """Display message metadata in formatted JSON."""
        metadata = {
            "intent": obj.intent,
            "confidence_score": obj.confidence_score,
            "processing_time_ms": obj.processing_time_ms,
            "model_used": obj.model_used,
            "tokens_used": obj.tokens_used,
            "property_results": obj.property_results,
            "search_filters": obj.search_filters,
        }
        # Filter out None values
        metadata = {k: v for k, v in metadata.items() if v is not None}

        if metadata:
            formatted_json = json.dumps(metadata, indent=2)
            return format_html(
                '<pre style="background: #f8f8f8; padding: 10px;">{}</pre>',
                formatted_json,
            )
        return "No metadata"

    metadata_display.short_description = "Message Metadata"

    def content_length(self, obj):
        """Display content character count."""
        return len(obj.content)

    content_length.short_description = "Content Length"

    def conversation_context(self, obj):
        """Display conversation context around this message."""
        # Get 2 messages before and after for context
        session_messages = Message.objects.filter(session=obj.session).order_by(
            "created_at"
        )

        all_messages = list(session_messages)
        current_index = None

        for i, msg in enumerate(all_messages):
            if msg.id == obj.id:
                current_index = i
                break

        if current_index is None:
            return "Message not found in conversation"

        # Get context window
        start_idx = max(0, current_index - 2)
        end_idx = min(len(all_messages), current_index + 3)
        context_messages = all_messages[start_idx:end_idx]

        context_html = '<div style="background: #f8f8f8; padding: 10px; max-height: 300px; overflow-y: auto;">'

        for i, msg in enumerate(context_messages):
            is_current = msg.id == obj.id

            style = (
                "background: #fff3cd; margin: 5px 0; padding: 8px; border-radius: 4px;"
                if is_current
                else "margin: 5px 0; padding: 8px; border-radius: 4px; background: white;"
            )

            role_color = "#007bff" if msg.message_type == "user" else "#28a745"

            context_html += f"""
            <div style="{style}">
                <strong style="color: {role_color};">{msg.message_type.upper()}</strong>
                <span style="color: #666; font-size: 0.9em;">({msg.created_at.strftime('%H:%M:%S')})</span>
                <br>
                <span style="font-family: monospace;">{msg.content[:200]}{'...' if len(msg.content) > 200 else ''}</span>
            </div>
            """

        context_html += "</div>"

        return mark_safe(context_html)

    conversation_context.short_description = "Conversation Context"

    def export_conversation(self, request, queryset):
        """Admin action to export conversation data."""
        # This would typically generate a downloadable file
        # For now, just show a message
        sessions = set(msg.session for msg in queryset)
        self.message_user(
            request, f"Would export conversations from {len(sessions)} sessions."
        )

    export_conversation.short_description = "Export conversation data"

    def delete_user_data(self, request, queryset):
        """Admin action to delete user data for privacy compliance."""
        sessions = set(msg.session for msg in queryset)
        count = queryset.count()

        # In a real implementation, this would handle GDPR/privacy deletion
        self.message_user(
            request, f"Would delete {count} messages from {len(sessions)} sessions."
        )

    delete_user_data.short_description = "Delete user data (GDPR)"

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related("session")


# Register custom admin views
admin.site.site_header = "SmartHome Chat Administration"
admin.site.site_title = "SmartHome Chat Admin"
admin.site.index_title = "Chat Service Management"
