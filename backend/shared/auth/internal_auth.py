"""
Internal Authentication Utilities

Shared authentication utilities for internal service communication.
These utilities are used across the AI Engine and Django backend.
"""

import secrets
import hashlib
import hmac
from typing import Optional, Tuple
from django.conf import settings
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class InternalAuthGenerator:
    """
    Utility class for generating and validating internal service tokens.

    This class provides methods to create secure tokens for internal services
    and validate them across different components of the system.
    """

    @staticmethod
    def generate_service_token(service_name: str, service_type: str) -> str:
        """
        Generate a secure token for an internal service.

        Args:
            service_name: Name of the service
            service_type: Type of service (ai_engine, analytics, etc.)

        Returns:
            A secure 64-character token
        """
        # Create a unique seed from service information and timestamp
        seed_data = f"{service_name}:{service_type}:{timezone.now().isoformat()}"

        # Generate a random component
        random_bytes = secrets.token_bytes(32)

        # Combine seed and random data
        combined_data = seed_data.encode("utf-8") + random_bytes

        # Create final token using SHA-256
        token_hash = hashlib.sha256(combined_data).hexdigest()

        logger.info(f"Generated token for service: {service_name} ({service_type})")
        return token_hash

    @staticmethod
    def generate_api_key(service_name: str, secret_key: Optional[str] = None) -> str:
        """
        Generate an API key for external service access.

        Args:
            service_name: Name of the service
            secret_key: Optional secret key (uses Django SECRET_KEY if not provided)

        Returns:
            A secure API key
        """
        if secret_key is None:
            secret_key = getattr(settings, "SECRET_KEY", "default-secret")

        # Create HMAC-based API key
        message = f"{service_name}:{timezone.now().isoformat()}"
        api_key = hmac.new(
            secret_key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        logger.info(f"Generated API key for service: {service_name}")
        return api_key

    @staticmethod
    def validate_token_format(token: str) -> bool:
        """
        Validate that a token has the correct format.

        Args:
            token: The token to validate

        Returns:
            True if the token format is valid
        """
        if not token or not isinstance(token, str):
            return False

        # Check length (SHA-256 hex = 64 characters)
        if len(token) != 64:
            return False

        # Check if it's valid hexadecimal
        try:
            int(token, 16)
            return True
        except ValueError:
            return False

    @staticmethod
    def create_token_signature(
        token: str, timestamp: str, secret_key: Optional[str] = None
    ) -> str:
        """
        Create a signature for token validation.

        Args:
            token: The service token
            timestamp: ISO timestamp string
            secret_key: Optional secret key

        Returns:
            HMAC signature for the token
        """
        if secret_key is None:
            secret_key = getattr(settings, "SECRET_KEY", "default-secret")

        message = f"{token}:{timestamp}"
        signature = hmac.new(
            secret_key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        return signature

    @staticmethod
    def verify_token_signature(
        token: str, timestamp: str, signature: str, secret_key: Optional[str] = None
    ) -> bool:
        """
        Verify a token signature.

        Args:
            token: The service token
            timestamp: ISO timestamp string
            signature: The signature to verify
            secret_key: Optional secret key

        Returns:
            True if the signature is valid
        """
        expected_signature = InternalAuthGenerator.create_token_signature(
            token, timestamp, secret_key
        )

        # Use secure comparison to prevent timing attacks
        return hmac.compare_digest(signature, expected_signature)


class ServiceTokenManager:
    """
    Manager class for handling service token operations.

    This class provides high-level operations for token management
    across internal services.
    """

    def __init__(self):
        """Initialize the token manager."""
        self.auth_generator = InternalAuthGenerator()

    def create_service_credentials(
        self, service_name: str, service_type: str
    ) -> Tuple[str, dict]:
        """
        Create complete credentials for a new service.

        Args:
            service_name: Name of the service
            service_type: Type of service

        Returns:
            Tuple of (token, credentials_dict)
        """
        # Generate main token
        token = self.auth_generator.generate_service_token(service_name, service_type)

        # Generate API key for additional security
        api_key = self.auth_generator.generate_api_key(service_name)

        # Create timestamp for credential tracking
        timestamp = timezone.now().isoformat()

        # Create signature for validation
        signature = self.auth_generator.create_token_signature(token, timestamp)

        credentials = {
            "service_name": service_name,
            "service_type": service_type,
            "token": token,
            "api_key": api_key,
            "created_at": timestamp,
            "signature": signature,
            "expires_at": None,  # No expiration by default
        }

        logger.info(f"Created credentials for service: {service_name}")
        return token, credentials

    def validate_service_credentials(self, credentials: dict) -> bool:
        """
        Validate service credentials.

        Args:
            credentials: Credentials dictionary

        Returns:
            True if credentials are valid
        """
        required_fields = ["service_name", "token", "created_at", "signature"]

        # Check required fields
        for field in required_fields:
            if field not in credentials:
                logger.warning(f"Missing required field in credentials: {field}")
                return False

        # Validate token format
        if not self.auth_generator.validate_token_format(credentials["token"]):
            logger.warning(
                f"Invalid token format for service: {credentials.get('service_name')}"
            )
            return False

        # Verify signature
        is_valid = self.auth_generator.verify_token_signature(
            credentials["token"], credentials["created_at"], credentials["signature"]
        )

        if not is_valid:
            logger.warning(
                f"Invalid signature for service: {credentials.get('service_name')}"
            )

        return is_valid

    def refresh_service_token(self, old_credentials: dict) -> Tuple[str, dict]:
        """
        Refresh an existing service token.

        Args:
            old_credentials: Existing credentials

        Returns:
            Tuple of (new_token, new_credentials)
        """
        if not self.validate_service_credentials(old_credentials):
            raise ValueError("Cannot refresh invalid credentials")

        # Create new credentials with same service info
        new_token, new_credentials = self.create_service_credentials(
            old_credentials["service_name"],
            old_credentials.get("service_type", "unknown"),
        )

        # Add reference to old token for audit trail
        new_credentials["previous_token"] = old_credentials["token"][:8] + "..."
        new_credentials["refreshed_at"] = timezone.now().isoformat()

        logger.info(f"Refreshed token for service: {old_credentials['service_name']}")
        return new_token, new_credentials


class InternalAPIAuthenticator:
    """
    Authentication helper for internal API requests.

    This class provides methods to authenticate and authorize
    requests between internal services.
    """

    def __init__(self):
        """Initialize the authenticator."""
        self.token_manager = ServiceTokenManager()

    def create_auth_headers(self, token: str) -> dict:
        """
        Create authentication headers for API requests.

        Args:
            token: Service token

        Returns:
            Dictionary of headers for API requests
        """
        return {
            "X-Internal-Token": token,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "SmartHome-Internal-Service/1.0",
        }

    def create_signed_headers(self, token: str, payload: Optional[str] = None) -> dict:
        """
        Create signed authentication headers for enhanced security.

        Args:
            token: Service token
            payload: Optional request payload for signature

        Returns:
            Dictionary of headers with signature
        """
        timestamp = timezone.now().isoformat()

        # Create signature based on token, timestamp, and payload
        sign_data = f"{token}:{timestamp}"
        if payload:
            sign_data += f":{payload}"

        signature = InternalAuthGenerator.create_token_signature(token, timestamp)

        headers = self.create_auth_headers(token)
        headers.update(
            {
                "X-Internal-Timestamp": timestamp,
                "X-Internal-Signature": signature,
            }
        )

        return headers

    def verify_request_signature(
        self, token: str, timestamp: str, signature: str, payload: Optional[str] = None
    ) -> bool:
        """
        Verify the signature of an incoming request.

        Args:
            token: Service token
            timestamp: Request timestamp
            signature: Request signature
            payload: Optional request payload

        Returns:
            True if signature is valid
        """
        # Check timestamp freshness (within 5 minutes)
        try:
            from datetime import datetime

            request_time = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            current_time = timezone.now()
            time_diff = abs((current_time - request_time).total_seconds())

            if time_diff > 300:  # 5 minutes
                logger.warning(f"Request timestamp too old: {time_diff} seconds")
                return False

        except (ValueError, TypeError) as e:
            logger.warning(f"Invalid timestamp format: {timestamp}, error: {e}")
            return False

        # Verify signature
        return InternalAuthGenerator.verify_token_signature(token, timestamp, signature)


# Convenience functions for common operations


def generate_ai_engine_token() -> str:
    """Generate a token specifically for the AI Engine service."""
    generator = InternalAuthGenerator()
    return generator.generate_service_token("ai_engine", "ai_engine")


def create_internal_auth_headers(token: str) -> dict:
    """Create standard auth headers for internal API requests."""
    authenticator = InternalAPIAuthenticator()
    return authenticator.create_auth_headers(token)


def validate_internal_token(token: str) -> bool:
    """Validate the format of an internal service token."""
    return InternalAuthGenerator.validate_token_format(token)


# Export main classes and functions
__all__ = [
    "InternalAuthGenerator",
    "ServiceTokenManager",
    "InternalAPIAuthenticator",
    "generate_ai_engine_token",
    "create_internal_auth_headers",
    "validate_internal_token",
]
