"""
AI Engine Settings Configuration

Environment-based configuration management for the AI Engine.
Follows best practices with Pydantic Settings for type safety and validation.
"""

import os
from typing import Optional, List, Dict, Any
from pydantic import validator
from pydantic_settings import BaseSettings
from pathlib import Path


class AIEngineSettings(BaseSettings):
    """
    Main settings class for AI Engine configuration.

    Uses environment variables with sensible defaults.
    Supports both development and production environments.
    """

    # === SERVER CONFIGURATION ===
    server_host: str = "0.0.0.0"
    server_port: int = 8001
    debug: bool = False
    reload: bool = False
    workers: int = 1

    # === AI MODEL CONFIGURATION ===
    # Primary model preference (openai, google, or auto)
    primary_model_provider: str = "openai"

    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o"
    openai_temperature: float = 0.7
    openai_max_tokens: int = 1000

    # Google AI Configuration
    google_api_key: Optional[str] = None
    google_model: str = "gemini-pro"
    google_temperature: float = 0.7
    google_max_tokens: int = 1000

    # === DJANGO BACKEND INTEGRATION ===
    django_base_url: str = "http://localhost:8000"
    django_internal_api_key: Optional[str] = None
    django_timeout: int = 30

    # === RATE LIMITING ===
    rate_limit_requests_per_minute: int = 60
    rate_limit_tokens_per_minute: int = 50000

    # === LOGGING ===
    log_level: str = "INFO"
    log_format: str = "json"
    log_file: Optional[str] = None

    # === SECURITY ===
    # CORS origins allowed to call the AI Engine API. Added notebook/Jupyter ports
    # so the in-notebook web UI (served usually from :8888) can access the API.
    # For VS Code / Jupyter dev you can extend via env var AI_ENGINE_CORS_ORIGINS.
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8888",      # Jupyter Notebook (localhost form)
        "http://127.0.0.1:8888",      # Jupyter Notebook (127.0.0.1 form)
    ]
    allowed_hosts: List[str] = ["localhost", "127.0.0.1"]

    # === PERFORMANCE ===
    max_concurrent_requests: int = 10
    request_timeout: int = 300  # 5 minutes

    class Config:
        env_file = ".env"
        env_prefix = "AI_ENGINE_"
        case_sensitive = False

    @validator("openai_api_key")
    def validate_openai_key(cls, v, values):
        """Validate OpenAI API key if OpenAI is the primary provider."""
        if values.get("primary_model_provider") == "openai" and not v:
            raise ValueError(
                "OpenAI API key is required when using OpenAI as primary provider"
            )
        return v

    @validator("google_api_key")
    def validate_google_key(cls, v, values):
        """Validate Google API key if Google is the primary provider."""
        if values.get("primary_model_provider") == "google" and not v:
            raise ValueError(
                "Google API key is required when using Google as primary provider"
            )
        return v

    @validator("django_internal_api_key")
    def validate_django_key(cls, v):
        """Validate Django internal API key for backend communication."""
        if not v:
            raise ValueError(
                "Django internal API key is required for backend communication"
            )
        return v

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.debug or self.reload

    @property
    def server_url(self) -> str:
        """Get complete server URL."""
        return f"http://{self.server_host}:{self.server_port}"


class ModelConfiguration:
    """
    Model-specific configuration class.

    Provides structured access to model settings and capabilities.
    """

    def __init__(self, settings: AIEngineSettings):
        self.settings = settings

    @property
    def openai_config(self) -> Dict[str, Any]:
        """Get OpenAI model configuration."""
        return {
            "api_key": self.settings.openai_api_key,
            "model": self.settings.openai_model,
            "temperature": self.settings.openai_temperature,
            "max_tokens": self.settings.openai_max_tokens,
        }

    @property
    def google_config(self) -> Dict[str, Any]:
        """Get Google AI model configuration."""
        return {
            "api_key": self.settings.google_api_key,
            "model": self.settings.google_model,
            "temperature": self.settings.google_temperature,
            "max_tokens": self.settings.google_max_tokens,
        }

    @property
    def active_provider(self) -> str:
        """Get the currently active model provider."""
        return self.settings.primary_model_provider

    @property
    def active_config(self) -> Dict[str, Any]:
        """Get configuration for the active model provider."""
        if self.active_provider == "openai":
            return self.openai_config
        elif self.active_provider == "google":
            return self.google_config
        else:
            raise ValueError(f"Unknown model provider: {self.active_provider}")


# Global settings instance
settings = AIEngineSettings()

# Model configuration instance
model_config = ModelConfiguration(settings)


def get_settings() -> AIEngineSettings:
    """
    Get AI Engine settings instance.

    Returns:
        AIEngineSettings: Configured settings instance
    """
    return settings


def get_model_config() -> ModelConfiguration:
    """
    Get model configuration instance.

    Returns:
        ModelConfiguration: Model configuration instance
    """
    return model_config


# === ENVIRONMENT VALIDATION ===
def validate_environment():
    """
    Validate that all required environment variables are present.

    Raises:
        ValueError: If required environment variables are missing
    """
    errors = []

    # Check API keys based on provider
    if settings.primary_model_provider == "openai" and not settings.openai_api_key:
        errors.append("OpenAI API key (AI_ENGINE_OPENAI_API_KEY) is required")

    if settings.primary_model_provider == "google" and not settings.google_api_key:
        errors.append("Google AI API key (AI_ENGINE_GOOGLE_API_KEY) is required")

    # Check Django integration
    if not settings.django_internal_api_key:
        errors.append(
            "Django internal API key (AI_ENGINE_DJANGO_INTERNAL_API_KEY) is required"
        )

    if errors:
        raise ValueError(
            "Environment validation failed:\n"
            + "\n".join(f"- {error}" for error in errors)
        )


# === LOGGING CONFIGURATION ===
def setup_logging():
    """Set up structured logging for the AI Engine."""
    import structlog
    import logging

    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            (
                structlog.processors.JSONRenderer()
                if settings.log_format == "json"
                else structlog.dev.ConsoleRenderer()
            ),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure standard logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        filename=settings.log_file,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


if __name__ == "__main__":
    # Test configuration loading
    print("AI Engine Settings Configuration")
    print("=" * 40)
    print(f"Server: {settings.server_url}")
    print(f"Primary Provider: {settings.primary_model_provider}")
    print(f"Debug Mode: {settings.is_development}")
    print(f"Django URL: {settings.django_base_url}")

    try:
        validate_environment()
        print("✅ Environment validation passed")
    except ValueError as e:
        print(f"❌ Environment validation failed: {e}")
