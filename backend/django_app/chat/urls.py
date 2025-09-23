"""
Chat URL Configuration

URL patterns for chat API endpoints including session management,
message processing, and health monitoring.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

app_name = "chat"

# URL patterns for chat API
urlpatterns = [
    # Session management
    path("session/", views.ChatSessionView.as_view(), name="chat-session"),
    # Message handling
    path("message/", views.ChatMessageView.as_view(), name="chat-message"),
    # Health and monitoring
    path("health/", views.ChatHealthView.as_view(), name="chat-health"),
    # Utility endpoints
    path("info/", views.chat_info, name="chat-info"),
    path("cleanup/", views.cleanup_expired_sessions, name="cleanup-sessions"),
]
