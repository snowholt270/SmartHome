"""
Chat API Views

REST API endpoints for chat functionality with session management,
message processing, and real-time conversation handling.
"""

from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.http import JsonResponse
import logging
import json
from typing import Dict, Any, Optional
import requests

from .models import ChatSession, Message
from .serializers import (
    ChatSessionSerializer,
    MessageSerializer,
    CreateSessionSerializer,
    SendMessageSerializer,
)
from .services import ChatSessionService, ChatMessageService, ChatAnalyticsService
from .guards import ChatGuard

logger = logging.getLogger(__name__)


def get_client_ip(request) -> Optional[str]:
    """Extract client IP address from request."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


@method_decorator(csrf_exempt, name="dispatch")
class ChatSessionView(APIView):
    """
    Chat session management endpoints.

    Handles session creation, retrieval, and lifecycle management
    for anonymous chat functionality.
    """

    permission_classes = [AllowAny]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session_service = ChatSessionService()
        self.analytics_service = ChatAnalyticsService()

    def post(self, request) -> Response:
        """
        Create a new chat session.

        Request body (optional):
        {
            "user_preferences": {},
            "context": {}
        }

        Response:
        {
            "session": {
                "session_token": "uuid",
                "expires_at": "2024-01-01T12:00:00Z",
                "created_at": "2024-01-01T10:00:00Z"
            }
        }
        """
        try:
            # Get client info
            ip_address = get_client_ip(request)
            user_agent = request.META.get("HTTP_USER_AGENT", "")

            # Create session
            session, success, error_msg = self.session_service.create_session(
                ip_address=ip_address, user_agent=user_agent
            )

            if not success:
                return Response(
                    {"error": error_msg},
                    status=(
                        status.HTTP_429_TOO_MANY_REQUESTS
                        if "rate limit" in error_msg.lower()
                        or "too many" in error_msg.lower()
                        else status.HTTP_400_BAD_REQUEST
                    ),
                )

            # Set initial context if provided
            if request.data:
                serializer = CreateSessionSerializer(data=request.data)
                if serializer.is_valid():
                    validated_data = serializer.validated_data

                    if validated_data.get("user_preferences"):
                        session.update_context(
                            "preferences", validated_data["user_preferences"]
                        )

                    if validated_data.get("context"):
                        for key, value in validated_data["context"].items():
                            session.update_context(key, value)

            # Track analytics
            self.analytics_service.track_session_event(
                session,
                "session_created",
                {"ip_address": ip_address, "user_agent": user_agent},
            )

            # Serialize response
            session_data = ChatSessionSerializer(session).data

            logger.info(
                f"Created chat session {session.session_token} for IP {ip_address}"
            )

            return Response({"session": session_data}, status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(f"Failed to create chat session: {str(e)}")
            return Response(
                {"error": "Failed to create session"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def get(self, request) -> Response:
        """
        Get session information.

        Query parameters:
        - session_token: Session token to retrieve

        Response:
        {
            "session": {
                "session_token": "uuid",
                "expires_at": "2024-01-01T12:00:00Z",
                "message_count": 5,
                "is_active": true
            }
        }
        """
        session_token = request.query_params.get("session_token")
        if not session_token:
            return Response(
                {"error": "session_token is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session = self.session_service.get_session(session_token)
        if not session:
            return Response(
                {"error": "Session not found or expired"},
                status=status.HTTP_404_NOT_FOUND,
            )

        session_data = ChatSessionSerializer(session).data

        return Response({"session": session_data})

    def delete(self, request) -> Response:
        """
        Deactivate a chat session.

        Query parameters:
        - session_token: Session token to deactivate

        Response:
        {
            "message": "Session deactivated"
        }
        """
        session_token = request.query_params.get("session_token")
        if not session_token:
            return Response(
                {"error": "session_token is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        success = self.session_service.deactivate_session(session_token)
        if not success:
            return Response(
                {"error": "Session not found"}, status=status.HTTP_404_NOT_FOUND
            )

        # Track analytics
        session = ChatSession.objects.filter(session_token=session_token).first()
        if session:
            self.analytics_service.track_session_event(
                session, "session_ended", {"ended_by": "user_request"}
            )

        return Response({"message": "Session deactivated"})


@method_decorator(csrf_exempt, name="dispatch")
class ChatMessageView(APIView):
    """
    Chat message endpoints.

    Handles message sending, conversation history, and real-time
    interaction with the AI assistant.
    """

    permission_classes = [AllowAny]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.message_service = ChatMessageService()
        self.analytics_service = ChatAnalyticsService()

    def post(self, request) -> Response:
        """
        Send a message and get AI response.

        Request body:
        {
            "session_token": "uuid",
            "content": "I'm looking for a 3-bedroom house in downtown"
        }

        Response:
        {
            "user_message": {
                "id": 1,
                "content": "I'm looking for a 3-bedroom house in downtown",
                "message_type": "user",
                "created_at": "2024-01-01T12:00:00Z"
            },
            "assistant_message": {
                "id": 2,
                "content": "I'd be happy to help you find a 3-bedroom house downtown...",
                "message_type": "assistant",
                "created_at": "2024-01-01T12:00:01Z",
                "metadata": {
                    "intent": "property_search",
                    "confidence": 0.95
                }
            },
            "session": {
                "session_token": "uuid",
                "message_count": 2
            }
        }
        """
        start_time = timezone.now()

        # Validate request data
        serializer = SendMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid request data", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated_data = serializer.validated_data
        session_token = validated_data["session_token"]
        content = validated_data["message"]

        # Get client IP for logging
        ip_address = get_client_ip(request)

        try:
            # Process message
            response_data, success, error_msg = self.message_service.process_message(
                session_token=session_token, content=content, ip_address=ip_address
            )

            if not success:
                status_code = (
                    status.HTTP_429_TOO_MANY_REQUESTS
                    if "rate limit" in error_msg.lower()
                    else status.HTTP_400_BAD_REQUEST
                )
                return Response({"error": error_msg}, status=status_code)

            # Calculate response time
            end_time = timezone.now()
            response_time = (end_time - start_time).total_seconds()

            # Track analytics
            if response_data.get("user_message"):
                user_message_id = response_data["user_message"]["id"]
                user_message = Message.objects.get(id=user_message_id)
                self.analytics_service.track_message_metrics(user_message)

            if response_data.get("assistant_message"):
                assistant_message_id = response_data["assistant_message"]["id"]
                assistant_message = Message.objects.get(id=assistant_message_id)
                self.analytics_service.track_message_metrics(
                    assistant_message, response_time
                )

            logger.info(
                f"Processed message for session {session_token} in {response_time:.2f}s"
            )

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(
                f"Failed to process message for session {session_token}: {str(e)}"
            )
            return Response(
                {"error": "Failed to process message"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def get(self, request) -> Response:
        """
        Get conversation history.

        Query parameters:
        - session_token: Session token
        - limit: Maximum number of messages (default: 20, max: 100)

        Response:
        {
            "messages": [
                {
                    "id": 1,
                    "content": "Hello",
                    "message_type": "user",
                    "created_at": "2024-01-01T12:00:00Z"
                },
                {
                    "id": 2,
                    "content": "Hi! How can I help you with real estate today?",
                    "message_type": "assistant",
                    "created_at": "2024-01-01T12:00:01Z"
                }
            ],
            "total_count": 2,
            "session_token": "uuid"
        }
        """
        session_token = request.query_params.get("session_token")
        if not session_token:
            return Response(
                {"error": "session_token is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get limit parameter
        try:
            limit = int(request.query_params.get("limit", 20))
            limit = min(limit, 100)  # Cap at 100 messages
        except (ValueError, TypeError):
            limit = 20

        try:
            messages, success, error_msg = (
                self.message_service.get_conversation_history(
                    session_token=session_token, limit=limit
                )
            )

            if not success:
                return Response(
                    {"error": error_msg},
                    status=(
                        status.HTTP_404_NOT_FOUND
                        if "session" in error_msg.lower()
                        else status.HTTP_400_BAD_REQUEST
                    ),
                )

            return Response(
                {
                    "messages": messages,
                    "total_count": len(messages),
                    "session_token": session_token,
                }
            )

        except Exception as e:
            logger.error(
                f"Failed to get conversation history for session {session_token}: {str(e)}"
            )
            return Response(
                {"error": "Failed to get conversation history"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


@method_decorator(csrf_exempt, name="dispatch")
class ChatHealthView(APIView):
    """
    Health check and status endpoints for chat service.

    Provides system status, analytics, and health monitoring
    for the chat functionality.
    """

    permission_classes = [AllowAny]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session_service = ChatSessionService()
        self.analytics_service = ChatAnalyticsService()

    def get(self, request) -> Response:
        """
        Get chat service health status.

        Response:
        {
            "status": "healthy",
            "timestamp": "2024-01-01T12:00:00Z",
            "services": {
                "database": "healthy",
                "ai_integration": "healthy",
                "cache": "healthy"
            },
            "stats": {
                "active_sessions": 42,
                "total_sessions_24h": 150,
                "total_messages_24h": 1200
            }
        }
        """
        try:
            # Check service health
            health_status = self._check_service_health()

            # Get analytics data
            stats = self.analytics_service.get_session_stats(hours=24)

            # Count active sessions
            active_sessions = ChatSession.objects.filter(
                status="active", expires_at__gt=timezone.now()
            ).count()

            response_data = {
                "status": health_status["overall"],
                "timestamp": timezone.now().isoformat(),
                "services": health_status["services"],
                "stats": {
                    "active_sessions": active_sessions,
                    "total_sessions_24h": stats["sessions"]["total_sessions"] or 0,
                    "total_messages_24h": stats["messages"]["total_messages"] or 0,
                    "avg_messages_per_session": stats["sessions"][
                        "avg_messages_per_session"
                    ]
                    or 0,
                },
            }

            status_code = (
                status.HTTP_200_OK
                if health_status["overall"] == "healthy"
                else status.HTTP_503_SERVICE_UNAVAILABLE
            )

            return Response(response_data, status=status_code)

        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return Response(
                {
                    "status": "unhealthy",
                    "timestamp": timezone.now().isoformat(),
                    "error": "Health check failed",
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

    def _check_service_health(self) -> Dict[str, Any]:
        """Check health of various service components."""
        services = {}

        # Check database
        try:
            ChatSession.objects.count()
            services["database"] = "healthy"
        except Exception:
            services["database"] = "unhealthy"

        # Check cache
        try:
            from django.core.cache import cache

            cache.set("health_check", "test", 30)
            if cache.get("health_check") == "test":
                services["cache"] = "healthy"
            else:
                services["cache"] = "unhealthy"
        except Exception:
            services["cache"] = "unhealthy"

        # Check AI integration (basic connectivity test)
        try:
            # This would ideally make a lightweight request to the AI service
            # For now, just check if the service is configured
            from django.conf import settings

            if (
                hasattr(settings, "INTERNAL_API_SERVICE_TOKEN")
                and settings.INTERNAL_API_SERVICE_TOKEN
            ):
                services["ai_integration"] = "healthy"
            else:
                services["ai_integration"] = "degraded"
        except Exception:
            services["ai_integration"] = "unhealthy"

        # Determine overall health
        unhealthy_services = [
            name for name, status in services.items() if status == "unhealthy"
        ]
        if unhealthy_services:
            overall_status = "unhealthy"
        elif any(status == "degraded" for status in services.values()):
            overall_status = "degraded"
        else:
            overall_status = "healthy"

        return {"overall": overall_status, "services": services}


@api_view(["POST"])
@permission_classes([AllowAny])
def cleanup_expired_sessions(request):
    """
    Cleanup endpoint for expired sessions.

    This endpoint can be called by a cron job or scheduled task
    to clean up expired chat sessions.

    Response:
    {
        "cleaned_up": 15,
        "message": "Cleaned up 15 expired sessions"
    }
    """
    try:
        session_service = ChatSessionService()
        cleaned_count = session_service.cleanup_expired_sessions()

        return JsonResponse(
            {
                "cleaned_up": cleaned_count,
                "message": f"Cleaned up {cleaned_count} expired sessions",
            }
        )

    except Exception as e:
        logger.error(f"Session cleanup failed: {str(e)}")
        return JsonResponse({"error": "Cleanup failed"}, status=500)


# Additional utility views


@api_view(["GET"])
@permission_classes([AllowAny])
def chat_info(request):
    """
    Get general information about the chat service.

    Response:
    {
        "service": "SmartHome Chat API",
        "version": "1.0",
        "features": ["anonymous_chat", "real_estate_ai", "session_management"],
        "limits": {
            "messages_per_minute": 5,
            "messages_per_hour": 50,
            "session_timeout_hours": 2
        }
    }
    """
    return JsonResponse(
        {
            "service": "SmartHome Chat API",
            "version": "1.0",
            "features": [
                "anonymous_chat",
                "real_estate_ai",
                "session_management",
                "conversation_history",
                "content_filtering",
                "rate_limiting",
            ],
            "limits": {
                "messages_per_minute": 5,
                "messages_per_hour": 50,
                "session_timeout_hours": 2,
                "max_sessions_per_ip": 5,
                "max_message_length": 2000,
            },
            "endpoints": {
                "create_session": "/chat/session/",
                "send_message": "/chat/message/",
                "get_history": "/chat/message/",
                "health_check": "/chat/health/",
            },
        }
    )
