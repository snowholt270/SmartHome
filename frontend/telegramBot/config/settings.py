"""
Configuration management for the SmartHome Telegram Bot.

This module provides a centralized configuration system using environment variables
and pydantic for validation and type safety.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Telegram Bot Configuration
    telegram_bot_token: str = Field(..., env="TELEGRAM_BOT_TOKEN")
    bot_username: str = Field("SmartHomeBot", env="BOT_USERNAME")
    
    # Google Gemini AI Configuration
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    
    # Django Backend Configuration
    django_api_base_url: str = Field(
        "http://localhost:8000", 
        env="DJANGO_API_BASE_URL"
    )
    
    # Bot Behavior Configuration
    default_page_size: int = Field(10, env="DEFAULT_PAGE_SIZE")
    max_properties_per_message: int = Field(5, env="MAX_PROPERTIES_PER_MESSAGE")
    
    # Logging Configuration
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )
    
    # Cache Configuration
    cache_ttl_seconds: int = Field(300, env="CACHE_TTL_SECONDS")
    
    # Development Settings
    debug: bool = Field(True, env="DEBUG")
    environment: str = Field("development", env="ENVIRONMENT")
    
    @field_validator("telegram_bot_token")
    @classmethod
    def validate_telegram_token(cls, v):
        if not v or v.strip() == "":
            raise ValueError("Telegram bot token is required")
        return v
    
    @field_validator("gemini_api_key")
    @classmethod
    def validate_gemini_key(cls, v):
        if not v or v.strip() == "":
            raise ValueError("Gemini API key is required")
        return v
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v):
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of: {valid_levels}")
        return v.upper()
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


def get_settings() -> Settings:
    """Get application settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()


class APIEndpoints:
    """API endpoint configurations."""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
    
    @property
    def listings(self) -> str:
        """Listings endpoint."""
        return f"{self.base_url}/listing/listings/"
    
    @property 
    def listing_detail(self) -> str:
        """Listing detail endpoint (requires ID)."""
        return f"{self.base_url}/listing/listings/"
    
    @property
    def filter_summary(self) -> str:
        """Filter summary endpoint."""
        return f"{self.base_url}/listing/listings/filter_summary/"
    
    @property
    def nearby_search(self) -> str:
        """Nearby search endpoint."""
        return f"{self.base_url}/listing/listings/nearby_search/"
    
    @property
    def price_range_search(self) -> str:
        """Price range search endpoint."""
        return f"{self.base_url}/listing/listings/price_range_search/"
    
    @property
    def address_search(self) -> str:
        """Address search endpoint."""
        return f"{self.base_url}/listing/listings/address_search/"
    
    @property
    def property_details_search(self) -> str:
        """Property details search endpoint."""
        return f"{self.base_url}/listing/listings/property_details_search/"


# Global API endpoints instance
api_endpoints = APIEndpoints(settings.django_api_base_url)
