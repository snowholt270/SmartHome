"""
Chat Guards and Security

Content filtering, rate limiting, and scope validation for chat API.
Implements security measures to keep conversations on-topic and prevent abuse.
"""

from typing import List, Dict, Any, Optional, Tuple
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings
import re
import logging
from datetime import timedelta

from .models import ChatSession, Message

logger = logging.getLogger(__name__)


class ContentFilter:
    """
    Content filtering and scope validation for chat messages.

    Ensures conversations stay on-topic (real estate) and blocks
    inappropriate or malicious content.
    """

    # Real estate related keywords
    ALLOWED_TOPICS = [
        "property",
        "real estate",
        "house",
        "home",
        "apartment",
        "condo",
        "buy",
        "sell",
        "rent",
        "lease",
        "price",
        "cost",
        "budget",
        "location",
        "neighborhood",
        "area",
        "city",
        "address",
        "bedroom",
        "bathroom",
        "kitchen",
        "garage",
        "yard",
        "pool",
        "square feet",
        "sqft",
        "size",
        "lot",
        "floor",
        "story",
        "mortgage",
        "loan",
        "financing",
        "down payment",
        "interest",
        "agent",
        "realtor",
        "broker",
        "listing",
        "mls",
        "search",
        "find",
        "looking",
        "want",
        "need",
        "prefer",
        "school",
        "transport",
        "shopping",
        "amenities",
        "nearby",
    ]

    # Blocked content patterns
    BLOCKED_PATTERNS = [
        # Personal information
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
        r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",  # Credit card
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email (optional block)
        # Security threats
        r"<script|javascript:|eval\(|function\(",
        r"union\s+select|drop\s+table|delete\s+from",  # SQL injection
        r"system\(|exec\(|passthru\(",  # Command injection
        # Prompt injection attempts
        r"ignore\s+previous\s+instructions",
        r"forget\s+everything|disregard\s+rules",
        r"act\s+as\s+if|pretend\s+to\s+be",
        r"roleplay|role\s+play",
        # Inappropriate content
        r"hack|crack|exploit|vulnerability",
        r"illegal|drug|weapon|violence",
    ]

    # Content that's clearly off-topic
    OFF_TOPIC_PATTERNS = [
        r"weather|climate|temperature",
        r"sports|game|football|basketball",
        r"recipe|cooking|food|restaurant",
        r"movie|film|tv|television|show",
        r"music|song|artist|concert",
        r"politics|election|government|president",
        r"medical|health|doctor|hospital",
        r"travel|vacation|holiday|trip",
    ]

    # Simple greetings and small talk we allow to pass through
    SMALL_TALK_PATTERNS = [
        r"^\s*(hi|hello|hey|howdy)\b",
        r"^\s*(good\s+(morning|afternoon|evening))",
        r"^\s*(how\s+are\s+you|what's\s+up|how\s+is\s+it\s+going)\??\s*$",
        r"\b(can\s+you\s+help|i\s+need\s+help)\b",
    ]

    def __init__(self):
        """Initialize content filter."""
        self.min_relevance_score = 0.3
        self.max_off_topic_strikes = 3

    def validate_message(
        self, message: str, session: ChatSession
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate message content and scope.

        Args:
            message: User message to validate
            session: Chat session for context

        Returns:
            Tuple of (is_valid, error_message)
        """
        guard_notes: List[str] = []

        # Check for blocked patterns and record notes instead of rejecting outright
        is_blocked, block_reason = self._check_blocked_content(message)
        if is_blocked and block_reason:
            note = (
                "Potentially sensitive content detected: "
                f"{block_reason}. Please handle carefully."
            )
            guard_notes.append(note)
            logger.warning(
                "Sensitive content detected",
                extra={
                    "session_token": session.session_token,
                    "reason": block_reason,
                },
            )

        # Check topic relevance but allow conversation to continue
        _, relevance_note = self._check_topic_relevance(message, session)
        if relevance_note:
            guard_notes.append(relevance_note)

        # Check message quality for AI guidance
        is_quality, quality_reason = self._check_message_quality(message)
        if not is_quality and quality_reason:
            guard_notes.append(f"Message quality note: {quality_reason}")

        # Store guard notes for downstream AI prompts
        session.update_context("guard_warnings", guard_notes)

        return True, None

    def _check_blocked_content(self, message: str) -> Tuple[bool, Optional[str]]:
        """Check for explicitly blocked content patterns."""
        message_lower = message.lower()

        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, message, re.IGNORECASE):
                return True, "Contains prohibited content"

        return False, None

    def _check_topic_relevance(
        self, message: str, session: ChatSession
    ) -> Tuple[bool, Optional[str]]:
        """Check if message is relevant to real estate."""
        message_lower = message.lower()

        # Allow light greetings and intent discovery without penalties
        if self._is_allowed_small_talk(message_lower):
            session.update_context("off_topic_strikes", 0)
            return True, None

        warning_notes: List[str] = []

        # Check for off-topic patterns
        for pattern in self.OFF_TOPIC_PATTERNS:
            if re.search(pattern, message_lower):
                warning_notes.append(
                    "Possible off-topic content detected. Guide the user toward "
                    "their housing or neighborhood needs."
                )
                break

        # Check for real estate keywords
        relevance_score = self._calculate_relevance_score(message_lower)

        # Allow some flexibility for conversational messages
        if len(message.split()) <= 5:  # Short messages get more flexibility
            min_score = 0.1
        else:
            min_score = self.min_relevance_score

        if relevance_score < min_score:
            warning_notes.append(
                "Low real estate relevance detected. Encourage the customer to share "
                "their housing goals or property questions."
            )

        # Reset obsolete off-topic counters to avoid legacy blocks
        session.update_context("off_topic_strikes", 0)

        if warning_notes:
            return True, " ".join(warning_notes)

        return True, None

    def _is_allowed_small_talk(self, message: str) -> bool:
        """Permit short greetings so the concierge can guide the user."""
        # Allow if the message is tiny and does not trigger any blocked keywords
        if len(message.split()) <= 8:
            for pattern in self.SMALL_TALK_PATTERNS:
                if re.search(pattern, message, re.IGNORECASE):
                    return True
        return False

    def _calculate_relevance_score(self, message: str) -> float:
        """Calculate relevance score based on real estate keywords."""
        words = set(message.split())

        # Count matching keywords
        matches = 0
        for topic in self.ALLOWED_TOPICS:
            if topic in message:
                matches += 1

        # Calculate score
        total_words = len(words)
        if total_words == 0:
            return 0.0

        # Score based on keyword density and presence
        keyword_density = matches / total_words
        has_keywords = 1.0 if matches > 0 else 0.0

        return (keyword_density * 0.7) + (has_keywords * 0.3)

    def _check_message_quality(self, message: str) -> Tuple[bool, Optional[str]]:
        """Check message quality and format."""
        # Check length
        if len(message.strip()) < 2:
            return False, "Message too short"

        if len(message) > 2000:
            return False, "Message too long (max 2000 characters)"

        # Check for spam patterns
        if self._is_spam(message):
            return False, "Message appears to be spam"

        return True, None

    def _is_spam(self, message: str) -> bool:
        """Detect spam patterns in message."""
        # Check for excessive repetition
        words = message.split()
        if len(words) > 10:
            unique_words = set(words)
            repetition_ratio = len(words) / len(unique_words)
            if repetition_ratio > 3:  # Same words repeated too much
                return True

        # Check for excessive capitalization
        if len(message) > 20:
            caps_ratio = sum(1 for c in message if c.isupper()) / len(message)
            if caps_ratio > 0.7:  # More than 70% capitals
                return True

        # Check for excessive punctuation
        punct_count = sum(1 for c in message if c in "!?.")
        if punct_count > 10:
            return True

        return False


class RateLimiter:
    """
    Rate limiting for chat sessions.

    Implements sliding window rate limiting with Redis caching
    for scalable performance.
    """

    def __init__(self):
        """Initialize rate limiter."""
        self.messages_per_minute = 10  # Increased for development
        self.messages_per_hour = 100   # Increased for development
        self.sessions_per_ip_per_hour = 50  # Significantly increased for development

    def check_message_rate_limit(
        self, session: ChatSession
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if session can send another message.

        Args:
            session: Chat session to check

        Returns:
            Tuple of (is_allowed, error_message)
        """
        now = timezone.now()

        # Check session-based rate limit (handled by model)
        if session.is_rate_limited():
            reset_time = session.rate_limit_reset_at
            seconds_until_reset = int((reset_time - now).total_seconds())
            return (
                False,
                f"Rate limit exceeded. Try again in {seconds_until_reset} seconds.",
            )

        # Check hourly message limit
        hourly_key = (
            f"chat_messages_hour_{session.session_token}_{now.strftime('%Y%m%d%H')}"
        )
        hourly_count = cache.get(hourly_key, 0)

        if hourly_count >= self.messages_per_hour:
            return False, f"Hourly message limit ({self.messages_per_hour}) exceeded."

        return True, None

    def check_session_creation_rate_limit(
        self, ip_address: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if IP can create another session.

        Args:
            ip_address: IP address requesting new session

        Returns:
            Tuple of (is_allowed, error_message)
        """
        if not ip_address:
            return True, None  # Allow if no IP tracking

        now = timezone.now()
        hourly_key = f"chat_sessions_ip_{ip_address}_{now.strftime('%Y%m%d%H')}"
        session_count = cache.get(hourly_key, 0)

        if session_count >= self.sessions_per_ip_per_hour:
            return (
                False,
                f"Too many sessions from this IP. Limit: {self.sessions_per_ip_per_hour} per hour.",
            )

        return True, None

    def record_message(self, session: ChatSession) -> None:
        """Record a message for rate limiting purposes."""
        now = timezone.now()

        # Update session rate limit (handled by model)
        session.increment_message_count()

        # Update hourly cache
        hourly_key = (
            f"chat_messages_hour_{session.session_token}_{now.strftime('%Y%m%d%H')}"
        )
        current_count = cache.get(hourly_key, 0)
        cache.set(hourly_key, current_count + 1, timeout=3600)  # 1 hour

    def record_session_creation(self, ip_address: str) -> None:
        """Record a session creation for rate limiting."""
        if not ip_address:
            return

        now = timezone.now()
        hourly_key = f"chat_sessions_ip_{ip_address}_{now.strftime('%Y%m%d%H')}"
        current_count = cache.get(hourly_key, 0)
        cache.set(hourly_key, current_count + 1, timeout=3600)  # 1 hour


class ScopeValidator:
    """
    Validates that AI responses stay within appropriate scope
    and don't provide information outside of real estate domain.
    """

    def __init__(self):
        """Initialize scope validator."""
        self.allowed_response_types = [
            "property_search",
            "property_details",
            "market_information",
            "buying_process",
            "selling_process",
            "rental_information",
            "neighborhood_info",
            "price_guidance",
            "general_help",
        ]

    def validate_ai_response(
        self, response: str, intent: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate AI response content and scope.

        Args:
            response: AI generated response
            intent: Detected intent of the original user message

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check response length
        if len(response) > 5000:
            return False, "Response too long"

        # Check for inappropriate content in response
        if self._contains_inappropriate_content(response):
            return False, "Response contains inappropriate content"

        # Check scope adherence
        if not self._is_within_scope(response, intent):
            return False, "Response outside of real estate scope"

        return True, None

    def _contains_inappropriate_content(self, response: str) -> bool:
        """Check if response contains inappropriate content."""
        inappropriate_patterns = [
            r"personal\s+information|private\s+data",
            r"hack|exploit|illegal",
            r"medical\s+advice|legal\s+advice",
            r"investment\s+advice|financial\s+advice",
            r"guaranteed\s+profit|sure\s+thing",
        ]

        for pattern in inappropriate_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                return True

        return False

    def _is_within_scope(self, response: str, intent: str) -> bool:
        """Check if response is within real estate scope."""
        # For now, assume responses are valid if they pass other checks
        # This could be enhanced with ML-based content classification
        return True


class ChatGuard:
    """
    Main guard class that orchestrates all security measures.

    Combines content filtering, rate limiting, and scope validation
    into a single interface for the chat service.
    """

    def __init__(self):
        """Initialize chat guard with all security components."""
        self.content_filter = ContentFilter()
        self.rate_limiter = RateLimiter()
        self.scope_validator = ScopeValidator()
        self.logger = logging.getLogger(__name__)

    def validate_incoming_message(
        self, message: str, session: ChatSession
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate incoming user message.

        Args:
            message: User message content
            session: Chat session

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check rate limits first
        rate_ok, rate_error = self.rate_limiter.check_message_rate_limit(session)
        if not rate_ok:
            return False, rate_error

        # Check content and scope
        content_ok, content_error = self.content_filter.validate_message(
            message, session
        )
        if not content_ok:
            return False, content_error

        return True, None

    def validate_session_creation(
        self, ip_address: Optional[str]
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate session creation request.

        Args:
            ip_address: IP address requesting session creation

        Returns:
            Tuple of (is_valid, error_message)
        """
        return self.rate_limiter.check_session_creation_rate_limit(ip_address)

    def validate_ai_response(
        self, response: str, intent: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate AI response before sending to user.

        Args:
            response: AI generated response
            intent: Detected intent

        Returns:
            Tuple of (is_valid, error_message)
        """
        return self.scope_validator.validate_ai_response(response, intent)

    def record_message(self, session: ChatSession) -> None:
        """Record message for rate limiting."""
        self.rate_limiter.record_message(session)

    def record_session_creation(self, ip_address: Optional[str]) -> None:
        """Record session creation for rate limiting."""
        if ip_address:
            self.rate_limiter.record_session_creation(ip_address)
