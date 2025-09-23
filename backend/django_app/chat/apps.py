"""
Chat App Configuration

Django app configuration for the user-facing chat API.
"""

from django.apps import AppConfig


class ChatConfig(AppConfig):
    """Chat application configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "chat"
    verbose_name = "User Chat API"

    def ready(self) -> None:
        """Initialize chat app when Django starts."""
        # Import signals if we have any
        # from . import signals
        pass
