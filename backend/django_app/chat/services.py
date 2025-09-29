"""
Chat Services

Business logic for chat functionality, including session management,
message processing, and integration with the AI Engine via internal API.
"""

from typing import Dict, Any, Optional, List, Tuple
from django.utils import timezone
from django.conf import settings
import logging
import json

try:
    import requests
except ImportError:
    requests = None
from datetime import timedelta

from .models import ChatSession, Message
from .serializers import ChatSessionSerializer, MessageSerializer
from .guards import ChatGuard

logger = logging.getLogger(__name__)


class ChatSessionService:
    """
    Service for managing chat sessions.

    Handles session creation, validation, and lifecycle management
    for anonymous and authenticated users.
    """

    def __init__(self):
        """Initialize session service."""
        self.guard = ChatGuard()
        self.session_timeout = timedelta(
            hours=2
        )  # Sessions expire after 2 hours of inactivity
        self.max_sessions_per_ip = 20  # Increased for development - Maximum concurrent sessions per IP

    def create_session(
        self, ip_address: Optional[str] = None, user_agent: Optional[str] = None
    ) -> Tuple[ChatSession, bool, Optional[str]]:
        """
        Create a new chat session.

        Args:
            ip_address: Client IP address (optional)
            user_agent: Client user agent (optional)

        Returns:
            Tuple of (session, success, error_message)
        """
        # Validate session creation
        can_create, error_msg = self.guard.validate_session_creation(ip_address)
        if not can_create:
            logger.warning(f"Session creation denied for IP {ip_address}: {error_msg}")
            return None, False, error_msg

        # Check concurrent sessions limit
        if ip_address:
            active_sessions = self._count_active_sessions_for_ip(ip_address)
            if active_sessions >= self.max_sessions_per_ip:
                return (
                    None,
                    False,
                    f"Too many active sessions. Maximum {self.max_sessions_per_ip} concurrent sessions per IP.",
                )

        try:
            # Create session
            session = ChatSession.objects.create(
                ip_address=ip_address,
                user_agent=user_agent,
                expires_at=timezone.now() + self.session_timeout,
            )

            # Record for rate limiting
            self.guard.record_session_creation(ip_address)

            logger.info(
                f"Created chat session {session.session_token} for IP {ip_address}"
            )
            return session, True, None

        except Exception as e:
            logger.error(f"Failed to create chat session: {str(e)}")
            return None, False, "Failed to create session"

    def get_session(self, session_token: str) -> Optional[ChatSession]:
        """
        Get chat session by token.

        Args:
            session_token: Session token

        Returns:
            ChatSession instance or None if not found/expired
        """
        try:
            session = ChatSession.objects.get(
                session_token=session_token, status="active"
            )

            # Check if session has expired
            if session.is_expired():
                session.status = "expired"
                session.save()
                logger.info(f"Session {session_token} expired and deactivated")
                return None

            return session

        except ChatSession.DoesNotExist:
            logger.warning(f"Session {session_token} not found")
            return None

    def extend_session(self, session: ChatSession) -> None:
        """
        Extend session expiration time.

        Args:
            session: Session to extend
        """
        session.expires_at = timezone.now() + self.session_timeout
        session.last_activity_at = timezone.now()
        session.save()

    def deactivate_session(self, session_token: str) -> bool:
        """
        Deactivate a chat session.

        Args:
            session_token: Session token to deactivate

        Returns:
            True if session was deactivated, False otherwise
        """
        try:
            session = ChatSession.objects.get(session_token=session_token)
            session.status = "expired"
            session.save()
            logger.info(f"Deactivated session {session_token}")
            return True

        except ChatSession.DoesNotExist:
            logger.warning(f"Cannot deactivate - session {session_token} not found")
            return False

    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions.

        Returns:
            Number of sessions cleaned up
        """
        now = timezone.now()
        expired_sessions = ChatSession.objects.filter(
            expires_at__lt=now, status="active"
        )

        count = expired_sessions.count()
        expired_sessions.update(status="expired")

        if count > 0:
            logger.info(f"Cleaned up {count} expired sessions")

        return count

    def _count_active_sessions_for_ip(self, ip_address: str) -> int:
        """Count active sessions for an IP address."""
        return ChatSession.objects.filter(
            ip_address=ip_address, status="active", expires_at__gt=timezone.now()
        ).count()


class ChatMessageService:
    """
    Service for processing chat messages.

    Handles message validation, AI interaction, and response generation.
    """

    def __init__(self):
        """Initialize message service."""
        self.guard = ChatGuard()
        self.session_service = ChatSessionService()
        self.ai_service = AIIntegrationService()

    def process_message(
        self, session_token: str, content: str, ip_address: Optional[str] = None
    ) -> Tuple[Dict[str, Any], bool, Optional[str]]:
        """
        Process incoming user message.

        Args:
            session_token: Session token
            content: Message content
            ip_address: Client IP for logging

        Returns:
            Tuple of (response_data, success, error_message)
        """
        # Get session
        session = self.session_service.get_session(session_token)
        if not session:
            return {}, False, "Invalid or expired session"

        # Validate message
        is_valid, validation_error = self.guard.validate_incoming_message(
            content, session
        )
        if not is_valid:
            return {}, False, validation_error

        try:
            # Create user message
            user_message = Message.objects.create(
                session=session, content=content, message_type="user"
            )

            # Record for rate limiting
            self.guard.record_message(session)

            # Extend session
            self.session_service.extend_session(session)

            # Get AI response
            ai_response, ai_success, ai_error = self.ai_service.get_ai_response(
                message=content,
                session=session,
                conversation_history=self._get_conversation_history(session),
            )

            if not ai_success:
                logger.error(
                    f"AI service failed for session {session_token}: {ai_error}"
                )

                # Create error response
                error_response = self._create_fallback_response(ai_error)
                ai_message = Message.objects.create(
                    session=session,
                    content=error_response,
                    message_type="ai",
                    status="failed",
                    error_message=ai_error,
                    error_code="ai_service",
                )

                return (
                    {
                        "user_message": MessageSerializer(user_message).data,
                        "assistant_message": MessageSerializer(ai_message).data,
                        "session": ChatSessionSerializer(session).data,
                    },
                    True,
                    None,
                )

            # Validate AI response
            intent = ai_response.get("intent", "general_help")
            response_content = ai_response.get("content", "")

            response_valid, response_error = self.guard.validate_ai_response(
                response_content, intent
            )
            if not response_valid:
                logger.warning(f"AI response validation failed: {response_error}")
                response_content = self._create_fallback_response(
                    "Response validation failed"
                )
                ai_response["error"] = True

            # Create AI message with safe defaults
            property_results = ai_response.get("property_results") or []
            search_filters = ai_response.get("search_filters") or {}
            
            ai_message = Message.objects.create(
                session=session,
                content=response_content,
                message_type="ai",
                intent=intent,
                confidence_score=ai_response.get("confidence_score"),
                model_used=ai_response.get("model", ""),
                tokens_used=ai_response.get("tokens_used"),
                property_results=property_results,
                search_filters=search_filters,
            )

            # Update session stats
            session.message_count += 2  # User + AI message
            session.save()

            logger.info(f"Processed message for session {session_token}")

            return (
                {
                    "user_message": MessageSerializer(user_message).data,
                    "assistant_message": MessageSerializer(ai_message).data,
                    "session": ChatSessionSerializer(session).data,
                },
                True,
                None,
            )

        except Exception as e:
            logger.error(
                f"Failed to process message for session {session_token}: {str(e)}"
            )
            return {}, False, "Failed to process message"

    def get_conversation_history(
        self, session_token: str, limit: int = 20
    ) -> Tuple[List[Dict[str, Any]], bool, Optional[str]]:
        """
        Get conversation history for a session.

        Args:
            session_token: Session token
            limit: Maximum number of messages to return

        Returns:
            Tuple of (messages, success, error_message)
        """
        session = self.session_service.get_session(session_token)
        if not session:
            return [], False, "Invalid or expired session"

        try:
            messages = Message.objects.filter(session=session).order_by("-created_at")[
                :limit
            ]

            # Reverse to get chronological order
            messages = list(reversed(messages))

            serialized_messages = MessageSerializer(messages, many=True).data

            return serialized_messages, True, None

        except Exception as e:
            logger.error(
                f"Failed to get conversation history for session {session_token}: {str(e)}"
            )
            return [], False, "Failed to get conversation history"

    def _get_conversation_history(
        self, session: ChatSession, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent conversation history for AI context."""
        messages = Message.objects.filter(session=session).order_by("-created_at")[
            :limit
        ]

        # Convert to format expected by AI service
        history = []
        for message in reversed(messages):  # Chronological order
            history.append(
                {
                    "role": "user" if message.message_type == "user" else "assistant",
                    "content": message.content,
                    "timestamp": message.created_at.isoformat(),
                }
            )

        return history

    def _create_fallback_response(self, error_reason: Optional[str] = None) -> str:
        """Create fallback response when AI service fails."""
        fallback_responses = [
            "I'm sorry, I'm having trouble processing your request right now. Could you please try rephrasing your question about real estate?",
            "I'm experiencing some technical difficulties. Please try again in a moment, or ask me something about properties, buying, or selling homes.",
            "Something went wrong on my end. I'm here to help with real estate questions - could you ask me about properties, neighborhoods, or the home buying process?",
        ]

        # Use a simple hash of the error to consistently pick a response
        if error_reason:
            response_index = hash(error_reason) % len(fallback_responses)
        else:
            response_index = 0

        return fallback_responses[response_index]


class AIIntegrationService:
    """
    Service for integrating with the AI Engine via internal API.

    Handles communication with LangGraph and other AI services
    through the secure internal API endpoints.
    """

    def __init__(self):
        """Initialize AI integration service."""
        # Direct AI Engine URL - bypassing internal API for now
        self.ai_engine_base_url = getattr(
            settings, "AI_ENGINE_BASE_URL", "http://localhost:8001"
        )
        self.service_token = getattr(settings, "INTERNAL_API_SERVICE_TOKEN", None)
        self.timeout = 60  # 60 second timeout for AI requests (increased for property search)

        logger.info(f"AI Engine configured at: {self.ai_engine_base_url}")
        if not self.service_token:
            logger.info(
                "No internal API service token configured - using direct AI Engine connection"
            )

    def get_ai_response(
        self,
        message: str,
        session: ChatSession,
        conversation_history: List[Dict[str, Any]],
    ) -> Tuple[Dict[str, Any], bool, Optional[str]]:
        """
        Get AI response via internal API.

        Args:
            message: User message
            session: Chat session
            conversation_history: Previous conversation context

        Returns:
            Tuple of (ai_response, success, error_message)
        """
        if not self.service_token:
            return {}, False, "AI service not configured"

        if requests is None:
            return {}, False, "Requests library not available"

        try:
            # Prepare request payload
            payload = {
                "message": message,
                "session_id": session.session_token,
                "conversation_history": conversation_history,
                "context": {
                    "session_duration": self._calculate_session_duration(session),
                    "message_count": session.message_count,
                    "user_preferences": session.get_context("preferences", {}),
                    "search_criteria": session.get_context("search_criteria", {}),
                    "guard_warnings": session.get_context("guard_warnings", []),
                },
            }

            # Make request to AI Engine directly
            headers = {
                "Content-Type": "application/json",
            }

            url = f"{self.ai_engine_base_url}/ai/chat/"

            logger.info(f"Sending AI request for session {session.session_token}")

            response = requests.post(
                url, json=payload, headers=headers, timeout=self.timeout
            )

            if response.status_code == 200:
                raw_response = response.json()
                logger.info(f"AI response received for session {session.session_token}")
                
                # Transform AI Engine response format to expected format
                ai_response = {
                    "content": raw_response.get("response", ""),
                    "intent": raw_response.get("intent", "general"),
                    "confidence_score": raw_response.get("confidence"),
                    "search_filters": raw_response.get("search_params") or {},
                    "property_results": raw_response.get("properties") or [],
                    "model": "AI Engine",
                    "tokens_used": None,
                }
                
                logger.info(f"Transformed response - Content length: {len(ai_response['content'])}")
                return ai_response, True, None

            elif response.status_code == 429:
                logger.warning(
                    f"AI rate limit exceeded for session {session.session_token}"
                )
                return {}, False, "Too many requests - please wait a moment"

            elif response.status_code in [503, 504]:
                logger.error(f"AI service unavailable: {response.status_code}")
                return {}, False, "AI service temporarily unavailable"

            else:
                logger.error(
                    f"AI request failed: {response.status_code} - {response.text}"
                )
                return {}, False, "AI service error"

        except requests.exceptions.Timeout:
            logger.error(f"AI request timeout for session {session.session_token}")
            return {}, False, "Request timeout - please try a simpler question"

        except requests.exceptions.ConnectionError:
            logger.error(
                f"Cannot connect to AI service for session {session.session_token}"
            )
            return {}, False, "Cannot connect to AI service"

        except Exception as e:
            logger.error(
                f"AI service error for session {session.session_token}: {str(e)}"
            )
            return {}, False, "AI service error"

    def _calculate_session_duration(self, session: ChatSession) -> int:
        """Calculate session duration in seconds."""
        now = timezone.now()
        duration = now - session.created_at
        return int(duration.total_seconds())


class ChatAnalyticsService:
    """
    Service for tracking chat analytics and metrics.

    Provides insights into user behavior, popular queries,
    and system performance for optimization.
    """

    def __init__(self):
        """Initialize analytics service."""
        pass

    def track_session_event(
        self,
        session: ChatSession,
        event_type: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Track session-level events.

        Args:
            session: Chat session
            event_type: Type of event (session_start, session_end, etc.)
            metadata: Additional event data
        """
        # This would typically send data to an analytics service
        # For now, just log the event
        logger.info(
            f"Session event: {event_type} for session {session.session_token}",
            extra={
                "session_token": session.session_token,
                "event_type": event_type,
                "metadata": metadata or {},
            },
        )

    def track_message_metrics(
        self, message: Message, response_time: Optional[float] = None
    ) -> None:
        """
        Track message-level metrics.

        Args:
            message: Message instance
            response_time: Time taken to generate response (seconds)
        """
        logger.info(
            f"Message metrics: {message.message_type} message",
            extra={
                "session_token": message.session.session_token,
                "message_type": message.message_type,
                "content_length": len(message.content),
                "response_time": response_time,
            },
        )

    def get_session_stats(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get session statistics for the last N hours.

        Args:
            hours: Number of hours to analyze

        Returns:
            Dictionary with session statistics
        """
        from django.utils import timezone
        from django.db.models import Count, Avg

        cutoff_time = timezone.now() - timedelta(hours=hours)

        # Get session statistics
        session_stats = ChatSession.objects.filter(
            created_at__gte=cutoff_time
        ).aggregate(
            total_sessions=Count("id"), avg_messages_per_session=Avg("message_count")
        )

        # Get message statistics
        message_stats = Message.objects.filter(created_at__gte=cutoff_time).aggregate(
            total_messages=Count("id"),
        )

        return {
            "time_period_hours": hours,
            "sessions": session_stats,
            "messages": message_stats,
            "generated_at": timezone.now().isoformat(),
        }
