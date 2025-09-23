"""
AI Model Management

Manages OpenAI and Google AI model instances following best practices.
Provides unified interface for different AI providers with automatic failover.
"""

import asyncio
import time
from typing import Optional, Dict, Any, List, Union, AsyncGenerator
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

import structlog
from pydantic import BaseModel

# AI Provider Imports
try:
    from openai import AsyncOpenAI

    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    AsyncOpenAI = None

try:
    import google.generativeai as genai

    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    genai = None

from .settings import get_settings, get_model_config

logger = structlog.get_logger(__name__)


class ModelProvider(str, Enum):
    """Supported AI model providers."""

    OPENAI = "openai"
    GOOGLE = "google"
    AUTO = "auto"


@dataclass
class ModelResponse:
    """
    Standardized response from AI models.

    Provides consistent interface regardless of underlying provider.
    """

    content: str
    provider: ModelProvider
    model: str
    tokens_used: Optional[int] = None
    response_time_ms: Optional[float] = None
    confidence: Optional[float] = None
    finish_reason: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ModelUsageStats(BaseModel):
    """Track model usage statistics."""

    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_tokens: int = 0
    total_response_time_ms: float = 0.0
    average_response_time_ms: float = 0.0
    last_request_at: Optional[float] = None


class BaseModelClient(ABC):
    """
    Abstract base class for AI model clients.

    Defines common interface for all model providers.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.stats = ModelUsageStats()
        self._client = None

    @abstractmethod
    async def initialize(self) -> bool:
        """Initialize the model client."""
        pass

    @abstractmethod
    async def generate_response(
        self, prompt: str, system_message: Optional[str] = None, **kwargs
    ) -> ModelResponse:
        """Generate a response to the given prompt."""
        pass

    @abstractmethod
    async def stream_response(
        self, prompt: str, system_message: Optional[str] = None, **kwargs
    ) -> AsyncGenerator[str, None]:
        """Stream response tokens as they're generated."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the model client is available and configured."""
        pass

    def update_stats(self, success: bool, tokens: int, response_time_ms: float):
        """Update usage statistics."""
        self.stats.total_requests += 1
        self.stats.last_request_at = time.time()

        if success:
            self.stats.successful_requests += 1
            self.stats.total_tokens += tokens
            self.stats.total_response_time_ms += response_time_ms
            self.stats.average_response_time_ms = (
                self.stats.total_response_time_ms / self.stats.successful_requests
            )
        else:
            self.stats.failed_requests += 1


class OpenAIModelClient(BaseModelClient):
    """
    OpenAI model client implementation.

    Handles GPT-4o and other OpenAI models.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.provider = ModelProvider.OPENAI

    async def initialize(self) -> bool:
        """Initialize OpenAI client."""
        if not OPENAI_AVAILABLE:
            logger.warning("OpenAI package not available")
            return False

        if not self.config.get("api_key"):
            logger.warning("OpenAI API key not provided")
            return False

        try:
            self._client = AsyncOpenAI(api_key=self.config["api_key"])
            logger.info("OpenAI client initialized", model=self.config.get("model"))
            return True
        except Exception as e:
            logger.error("Failed to initialize OpenAI client", error=str(e))
            return False

    def is_available(self) -> bool:
        """Check if OpenAI client is available."""
        return OPENAI_AVAILABLE and self._client is not None

    async def generate_response(
        self, prompt: str, system_message: Optional[str] = None, **kwargs
    ) -> ModelResponse:
        """Generate response using OpenAI API."""
        if not self.is_available():
            raise RuntimeError("OpenAI client not available")

        start_time = time.time()

        try:
            messages = []
            if system_message:
                messages.append({"role": "system", "content": system_message})
            messages.append({"role": "user", "content": prompt})

            # Build parameters safely without duplicates
            # Remove potentially conflicting parameters from kwargs first
            clean_kwargs = kwargs.copy()
            max_tokens_override = clean_kwargs.pop("max_tokens", None)
            temperature_override = clean_kwargs.pop("temperature", None)
            
            api_params = {
                "model": self.config.get("model", "gpt-4o"),
                "messages": messages,
                "temperature": temperature_override if temperature_override is not None else self.config.get("temperature", 0.7),
                "max_tokens": max_tokens_override if max_tokens_override is not None else self.config.get("max_tokens", 1000),
            }
            
            # Add any additional kwargs that don't conflict with core parameters
            reserved_params = {"model", "messages", "temperature", "max_tokens"}
            for key, value in clean_kwargs.items():
                if key not in reserved_params:
                    api_params[key] = value

            response = await self._client.chat.completions.create(**api_params)

            response_time_ms = (time.time() - start_time) * 1000

            choice = response.choices[0]
            content = choice.message.content
            tokens_used = response.usage.total_tokens if response.usage else None

            self.update_stats(True, tokens_used or 0, response_time_ms)

            return ModelResponse(
                content=content,
                provider=self.provider,
                model=self.config.get("model", "gpt-4o"),
                tokens_used=tokens_used,
                response_time_ms=response_time_ms,
                finish_reason=choice.finish_reason,
                metadata={"usage": response.usage.dict() if response.usage else None},
            )

        except Exception as e:
            response_time_ms = (time.time() - start_time) * 1000
            self.update_stats(False, 0, response_time_ms)
            logger.error(
                "OpenAI generation failed", error=str(e), prompt_length=len(prompt)
            )
            raise

    async def stream_response(
        self, prompt: str, system_message: Optional[str] = None, **kwargs
    ) -> AsyncGenerator[str, None]:
        """Stream response from OpenAI."""
        if not self.is_available():
            raise RuntimeError("OpenAI client not available")

        try:
            messages = []
            if system_message:
                messages.append({"role": "system", "content": system_message})
            messages.append({"role": "user", "content": prompt})

            # Filter out conflicting parameters to avoid duplicate arguments  
            reserved_params = {'model', 'messages', 'temperature', 'max_tokens', 'stream'}
            clean_kwargs = {k: v for k, v in kwargs.items() if k not in reserved_params}
            
            # Extract override values
            temperature_override = kwargs.get("temperature")
            max_tokens_override = kwargs.get("max_tokens")

            stream = await self._client.chat.completions.create(
                model=self.config.get("model", "gpt-4o"),
                messages=messages,
                temperature=temperature_override if temperature_override is not None else self.config.get("temperature", 0.7),
                max_tokens=max_tokens_override if max_tokens_override is not None else self.config.get("max_tokens", 1000),
                stream=True,
                **clean_kwargs,
            )

            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error("OpenAI streaming failed", error=str(e))
            raise


class GoogleModelClient(BaseModelClient):
    """
    Google AI model client implementation.

    Handles Gemini Pro and other Google AI models.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.provider = ModelProvider.GOOGLE

    async def initialize(self) -> bool:
        """Initialize Google AI client."""
        if not GOOGLE_AVAILABLE:
            logger.warning("Google AI package not available")
            return False

        if not self.config.get("api_key"):
            logger.warning("Google AI API key not provided")
            return False

        try:
            genai.configure(api_key=self.config["api_key"])
            self._client = genai.GenerativeModel(self.config.get("model", "gemini-pro"))
            logger.info("Google AI client initialized", model=self.config.get("model"))
            return True
        except Exception as e:
            logger.error("Failed to initialize Google AI client", error=str(e))
            return False

    def is_available(self) -> bool:
        """Check if Google AI client is available."""
        return GOOGLE_AVAILABLE and self._client is not None

    async def generate_response(
        self, prompt: str, system_message: Optional[str] = None, **kwargs
    ) -> ModelResponse:
        """Generate response using Google AI API."""
        if not self.is_available():
            raise RuntimeError("Google AI client not available")

        start_time = time.time()

        try:
            # Combine system message with prompt for Google AI
            full_prompt = prompt
            if system_message:
                full_prompt = f"{system_message}\n\nUser: {prompt}"

            # Run in thread pool since Google AI is sync
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, self._client.generate_content, full_prompt
            )

            response_time_ms = (time.time() - start_time) * 1000

            content = response.text
            tokens_used = (
                None  # Google AI doesn't provide token count in basic response
            )

            self.update_stats(True, tokens_used or 0, response_time_ms)

            return ModelResponse(
                content=content,
                provider=self.provider,
                model=self.config.get("model", "gemini-pro"),
                tokens_used=tokens_used,
                response_time_ms=response_time_ms,
                finish_reason="stop",
                metadata={"safety_ratings": getattr(response, "safety_ratings", None)},
            )

        except Exception as e:
            response_time_ms = (time.time() - start_time) * 1000
            self.update_stats(False, 0, response_time_ms)
            logger.error(
                "Google AI generation failed", error=str(e), prompt_length=len(prompt)
            )
            raise

    async def stream_response(
        self, prompt: str, system_message: Optional[str] = None, **kwargs
    ) -> AsyncGenerator[str, None]:
        """Stream response from Google AI (simulated - Google AI doesn't support streaming in basic SDK)."""
        # For now, generate full response and yield it in chunks
        response = await self.generate_response(prompt, system_message, **kwargs)

        # Simulate streaming by yielding words
        words = response.content.split()
        for word in words:
            yield word + " "
            await asyncio.sleep(0.05)  # Small delay to simulate streaming


class ModelManager:
    """
    Central model management class.

    Handles multiple providers, automatic failover, and load balancing.
    """

    def __init__(self):
        self.settings = get_settings()
        self.model_config = get_model_config()
        self.clients: Dict[ModelProvider, BaseModelClient] = {}
        self.primary_provider = None
        self._initialized = False

    async def initialize(self) -> bool:
        """Initialize all available model clients."""
        logger.info("Initializing AI Model Manager")

        # Initialize OpenAI client
        if self.settings.openai_api_key:
            openai_client = OpenAIModelClient(self.model_config.openai_config)
            if await openai_client.initialize():
                self.clients[ModelProvider.OPENAI] = openai_client
                logger.info("OpenAI client ready")

        # Initialize Google AI client
        if self.settings.google_api_key:
            google_client = GoogleModelClient(self.model_config.google_config)
            if await google_client.initialize():
                self.clients[ModelProvider.GOOGLE] = google_client
                logger.info("Google AI client ready")

        # Set primary provider
        primary = self.settings.primary_model_provider
        if primary in self.clients:
            self.primary_provider = ModelProvider(primary)
        elif self.clients:
            # Use first available provider
            self.primary_provider = list(self.clients.keys())[0]
        else:
            logger.error("No AI model providers available")
            return False

        logger.info(
            "Model Manager initialized",
            primary_provider=self.primary_provider.value,
            available_providers=[p.value for p in self.clients.keys()],
        )

        self._initialized = True
        return True

    def is_ready(self) -> bool:
        """Check if model manager is ready to process requests."""
        return self._initialized and bool(self.clients)

    async def generate_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        provider: Optional[ModelProvider] = None,
        **kwargs,
    ) -> ModelResponse:
        """
        Generate response using specified or primary provider.

        Includes automatic failover to other providers if primary fails.
        """
        if not self.is_ready():
            raise RuntimeError("Model manager not initialized")

        # Determine which provider to use
        target_provider = provider or self.primary_provider

        # Try primary provider first
        if target_provider in self.clients:
            try:
                return await self.clients[target_provider].generate_response(
                    prompt, system_message, **kwargs
                )
            except Exception as e:
                logger.warning(
                    "Primary provider failed, attempting failover",
                    provider=target_provider.value,
                    error=str(e),
                )

        # Failover to other providers
        for fallback_provider, client in self.clients.items():
            if fallback_provider != target_provider:
                try:
                    logger.info("Attempting failover", provider=fallback_provider.value)
                    return await client.generate_response(
                        prompt, system_message, **kwargs
                    )
                except Exception as e:
                    logger.warning(
                        "Failover provider failed",
                        provider=fallback_provider.value,
                        error=str(e),
                    )

        raise RuntimeError("All AI providers failed")

    async def stream_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        provider: Optional[ModelProvider] = None,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        """Stream response from specified or primary provider."""
        if not self.is_ready():
            raise RuntimeError("Model manager not initialized")

        target_provider = provider or self.primary_provider

        if target_provider not in self.clients:
            raise ValueError(f"Provider {target_provider.value} not available")

        async for chunk in self.clients[target_provider].stream_response(
            prompt, system_message, **kwargs
        ):
            yield chunk

    def get_available_providers(self) -> List[ModelProvider]:
        """Get list of available providers."""
        return list(self.clients.keys())

    def get_stats(self) -> Dict[str, ModelUsageStats]:
        """Get usage statistics for all providers."""
        return {
            provider.value: client.stats for provider, client in self.clients.items()
        }

    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of all model providers."""
        status = {
            "initialized": self._initialized,
            "primary_provider": (
                self.primary_provider.value if self.primary_provider else None
            ),
            "providers": {},
        }

        for provider, client in self.clients.items():
            status["providers"][provider.value] = {
                "available": client.is_available(),
                "stats": client.stats.dict(),
            }

        return status


# Global model manager instance
model_manager = ModelManager()


async def get_model_manager() -> ModelManager:
    """
    Get initialized model manager instance.

    Returns:
        ModelManager: Initialized model manager
    """
    if not model_manager.is_ready():
        await model_manager.initialize()
    return model_manager


# === TESTING AND VALIDATION ===
async def test_model_providers():
    """Test all available model providers."""
    manager = await get_model_manager()

    test_prompt = "Hello! Please respond with 'AI Engine is working correctly.'"

    for provider in manager.get_available_providers():
        try:
            response = await manager.generate_response(test_prompt, provider=provider)
            logger.info(
                "Provider test successful",
                provider=provider.value,
                response_length=len(response.content),
                response_time=response.response_time_ms,
            )
        except Exception as e:
            logger.error("Provider test failed", provider=provider.value, error=str(e))


if __name__ == "__main__":
    # Test model manager initialization
    async def main():
        try:
            manager = await get_model_manager()
            print(f"✅ Model Manager initialized with {len(manager.clients)} providers")
            print(f"Primary provider: {manager.primary_provider.value}")

            await test_model_providers()

        except Exception as e:
            print(f"❌ Model Manager initialization failed: {e}")

    asyncio.run(main())
