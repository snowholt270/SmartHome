"""
Service layer for the SmartHome Telegram bot.

This package contains services for external API communication,
data processing, and business logic.
"""

from .api_client import PropertyAPIService

__all__ = ['PropertyAPIService']
