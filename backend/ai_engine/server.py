"""
AI Engine FastAPI Server

Main FastAPI application for the SmartHome AI Engine.
Provides RESTful API endpoints for AI processing requests.

This server follows best practices:
- Clean separation of concerns
- Proper error handling and logging
- Health monitoring and metrics
- Security and CORS configuration
- Integration with Django backend
"""

import asyncio
import json
import time
from contextlib import asynccontextmanager
from textwrap import dedent
from typing import Dict, Any, Optional, List

import structlog
from fastapi import FastAPI, HTTPException, Depends, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, validator

from config.settings import get_settings, setup_logging, validate_environment
from config.models import get_model_manager, ModelManager, ModelProvider, ModelResponse

# Setup logging first
setup_logging()
logger = structlog.get_logger(__name__)

# Import node functions for workflow integration
try:
    from nodes import (
        parse_user_input,
        search_properties_node,
        generate_recommendations_node,
        format_response_node,
    )
    from graphs import (
        ConversationState,
        WorkflowConfig,
        create_initial_state,
        execute_workflow,
        stream_workflow,
        visualize_workflow,
        get_workflow_stats,
        compiled_workflow,
    )

    NODES_AVAILABLE = True
    WORKFLOW_AVAILABLE = True
    logger.info("✅ Node functions and workflow imported successfully")
except ImportError as e:
    NODES_AVAILABLE = False
    WORKFLOW_AVAILABLE = False
    logger.warning(f"⚠️ Node functions and workflow not available: {e}")

# Global settings
settings = get_settings()


# === REQUEST/RESPONSE MODELS ===


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    timestamp: float
    version: str
    uptime_seconds: float
    providers: Dict[str, bool]
    stats: Dict[str, Any]


class AIRequest(BaseModel):
    """AI processing request model."""

    prompt: str
    system_message: Optional[str] = None
    provider: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    stream: bool = False

    @validator("prompt")
    def validate_prompt(cls, v):
        if not v or not v.strip():
            raise ValueError("Prompt cannot be empty")
        if len(v) > 10000:
            raise ValueError("Prompt too long (max 10000 characters)")
        return v.strip()

    @validator("provider")
    def validate_provider(cls, v):
        if v and v not in ["openai", "google"]:
            raise ValueError("Provider must be 'openai' or 'google'")
        return v


class AIResponse(BaseModel):
    """AI processing response model."""

    content: str
    provider: str
    model: str
    tokens_used: Optional[int] = None
    response_time_ms: Optional[float] = None
    request_id: str
    timestamp: float


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None
    request_id: Optional[str] = None
    timestamp: float


# === NODE WORKFLOW MODELS ===


class ChatRequest(BaseModel):
    """Chat request model for node-based workflow."""

    message: str
    user_id: Optional[str] = None
    platform: str = "api"
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

    @validator("message")
    def validate_message(cls, v):
        if not v or not v.strip():
            raise ValueError("Message cannot be empty")
        if len(v) > 5000:
            raise ValueError("Message too long (max 5000 characters)")
        return v.strip()

    @validator("platform")
    def validate_platform(cls, v):
        if v not in ["telegram", "web", "api"]:
            raise ValueError("Platform must be 'telegram', 'web', or 'api'")
        return v


class ChatResponse(BaseModel):
    """Chat response model for node-based workflow."""

    response: str
    intent: Optional[str] = None
    search_params: Optional[Dict[str, Any]] = None
    properties: Optional[List[Dict[str, Any]]] = None
    services: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    formatted_response: Optional[Dict[str, Any]] = None
    processing_steps: List[str] = []
    request_id: str
    timestamp: float
    platform: str


class WorkflowRequest(BaseModel):
    """Advanced workflow request for step-by-step processing."""

    message: str
    user_id: Optional[str] = None
    platform: str = "api"
    session_id: Optional[str] = None
    include_steps: bool = False
    include_debug: bool = False


class WorkflowResponse(BaseModel):
    """Advanced workflow response with detailed processing information."""

    final_response: str
    intent: Optional[str] = None
    search_params: Optional[Dict[str, Any]] = None
    properties_found: int = 0
    recommendations_count: int = 0
    processing_steps: List[str] = []
    execution_time_ms: float
    request_id: str
    timestamp: float

    # Optional detailed data
    properties: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    debug_info: Optional[Dict[str, Any]] = None


# === APPLICATION LIFECYCLE ===


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting AI Engine Server", version=app.version)

    try:
        # Validate environment
        validate_environment()
        logger.info("Environment validation passed")

        # Initialize model manager
        model_manager = await get_model_manager()
        logger.info(
            "AI Engine initialized successfully",
            providers=len(model_manager.clients),
            primary_provider=(
                model_manager.primary_provider.value
                if model_manager.primary_provider
                else None
            ),
        )

        # Store startup time
        app.state.startup_time = time.time()

    except Exception as e:
        logger.error("Failed to initialize AI Engine", error=str(e))
        raise

    yield  # Application runs here

    # Shutdown
    logger.info("Shutting down AI Engine Server")


# === APPLICATION SETUP ===

app = FastAPI(
    title="SmartHome AI Engine",
    description="AI processing engine for SmartHome property search and recommendations",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# === MIDDLEWARE ===


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Request/response logging middleware."""
    start_time = time.time()
    request_id = f"req_{int(start_time * 1000)}"

    # Add request ID to state
    request.state.request_id = request_id

    logger.info(
        "Request started",
        request_id=request_id,
        method=request.method,
        url=str(request.url),
        client_ip=request.client.host if request.client else None,
    )

    try:
        response = await call_next(request)
        response_time = (time.time() - start_time) * 1000

        logger.info(
            "Request completed",
            request_id=request_id,
            status_code=response.status_code,
            response_time_ms=response_time,
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id

        return response

    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        logger.error(
            "Request failed",
            request_id=request_id,
            error=str(e),
            response_time_ms=response_time,
        )
        raise


# === DEPENDENCY INJECTION ===


async def get_request_id(request: Request) -> str:
    """Get request ID from middleware."""
    return getattr(request.state, "request_id", "unknown")


# === API ENDPOINTS ===


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with basic API information."""
    return {
        "service": "SmartHome AI Engine",
        "version": app.version,
        "status": "online",
        "docs": "/docs" if settings.debug else "disabled",
        "health": "/health",
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Comprehensive health check endpoint.

    Returns system status, provider availability, and performance metrics.
    """
    try:
        model_manager = await get_model_manager()
        uptime = time.time() - app.state.startup_time

        # Get provider status
        providers = {}
        for provider in model_manager.get_available_providers():
            providers[provider.value] = True

        # Get performance stats
        stats = model_manager.get_stats()
        formatted_stats = {}
        for provider, stat in stats.items():
            formatted_stats[provider] = {
                "total_requests": stat.total_requests,
                "success_rate": (
                    stat.successful_requests / stat.total_requests
                    if stat.total_requests > 0
                    else 0
                ),
                "avg_response_time_ms": stat.average_response_time_ms,
                "total_tokens": stat.total_tokens,
            }

        return HealthResponse(
            status="healthy",
            timestamp=time.time(),
            version=app.version,
            uptime_seconds=uptime,
            providers=providers,
            stats=formatted_stats,
        )

    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(status_code=503, detail="Service unhealthy")


@app.post("/ai/generate", response_model=AIResponse)
async def generate_ai_response(
    request: AIRequest, request_id: str = Depends(get_request_id)
):
    """
    Generate AI response for given prompt.

    Supports multiple providers with automatic failover.
    """
    try:
        model_manager = await get_model_manager()

        # Parse provider
        provider = None
        if request.provider:
            provider = ModelProvider(request.provider)

        # Build kwargs for model
        model_kwargs = {}
        if request.temperature is not None:
            model_kwargs["temperature"] = request.temperature
        if request.max_tokens is not None:
            model_kwargs["max_tokens"] = request.max_tokens

        # Generate response
        response = await model_manager.generate_response(
            prompt=request.prompt,
            system_message=request.system_message,
            provider=provider,
            **model_kwargs,
        )

        logger.info(
            "AI response generated",
            request_id=request_id,
            provider=response.provider.value,
            tokens=response.tokens_used,
            response_time_ms=response.response_time_ms,
        )

        return AIResponse(
            content=response.content,
            provider=response.provider.value,
            model=response.model,
            tokens_used=response.tokens_used,
            response_time_ms=response.response_time_ms,
            request_id=request_id,
            timestamp=time.time(),
        )

    except ValueError as e:
        logger.warning("Invalid request", request_id=request_id, error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.error("AI generation failed", request_id=request_id, error=str(e))
        raise HTTPException(status_code=500, detail="AI processing failed")


@app.post("/ai/stream")
async def stream_ai_response(
    request: AIRequest, request_id: str = Depends(get_request_id)
):
    """
    Stream AI response tokens as they're generated.

    Returns Server-Sent Events (SSE) stream.
    """
    if not request.stream:
        raise HTTPException(status_code=400, detail="Stream flag must be true")

    async def generate_stream():
        try:
            model_manager = await get_model_manager()

            # Parse provider
            provider = None
            if request.provider:
                provider = ModelProvider(request.provider)

            # Stream response
            async for chunk in model_manager.stream_response(
                prompt=request.prompt,
                system_message=request.system_message,
                provider=provider,
            ):
                yield f"data: {chunk}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error("Streaming failed", request_id=request_id, error=str(e))
            yield f'data: {{"error": "{str(e)}"}}\n\n'

    return StreamingResponse(
        generate_stream(), media_type="text/plain", headers={"X-Request-ID": request_id}
    )


@app.get("/ai/providers", response_model=List[str])
async def get_available_providers():
    """Get list of available AI providers."""
    try:
        model_manager = await get_model_manager()
        return [provider.value for provider in model_manager.get_available_providers()]
    except Exception as e:
        logger.error("Failed to get providers", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get provider list")


@app.get("/ai/stats", response_model=Dict[str, Any])
async def get_ai_stats():
    """Get AI usage statistics."""
    try:
        model_manager = await get_model_manager()
        return model_manager.get_stats()
    except Exception as e:
        logger.error("Failed to get stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get statistics")


# === NODE-BASED WORKFLOW ENDPOINTS ===


@app.post("/chat", response_model=ChatResponse)
@app.post("/ai/chat/", response_model=ChatResponse)  # Django compatibility alias
async def process_chat_message(
    request: ChatRequest, request_id: str = Depends(get_request_id)
):
    """
    Process chat message using node-based workflow.
    
    Available at both /chat and /ai/chat/ endpoints for compatibility.

    This endpoint processes user messages through the complete AI workflow:
    1. Parse user input to extract intent and parameters
    2. Search for properties based on parsed criteria
    3. Generate personalized recommendations
    4. Format response for the target platform

    Returns formatted response ready for the user's platform.
    """
    if not NODES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Node-based workflow not available")

    start_time = time.time()

    try:
        # Create initial conversation state
        state = ConversationState(
            user_message=request.message,
            user_id=request.user_id,
            platform=request.platform,
            session_id=request.session_id,
            intent=None,
            search_params=None,
            context=request.context or {},
            properties=None,
            recommendations=None,
            response=None,
            formatted_response=None,
            processing_steps=[],
            error=None,
        )

        logger.info(
            "Processing chat message",
            request_id=request_id,
            user_id=request.user_id,
            platform=request.platform,
            message_length=len(request.message),
        )

        # Step 1: Parse user input
        state = await parse_user_input(state)
        if state.get("error"):
            raise HTTPException(
                status_code=400, detail=f"Input parsing failed: {state['error']}"
            )

        # Step 2: Search for properties (if applicable)
        intent = state.get("intent")
        if intent in [
            "search",
            "find",
            "show",
            "list",
            "details",
            "market",
            "affordability",
        ]:
            state = await search_properties_node(state)
            # Continue even if search fails (might be using mock data)

        # Step 3: Generate recommendations (if we have properties)
        if state.get("properties"):
            state = await generate_recommendations_node(state)

        # Step 4: Format response
        state = await format_response_node(state)
        if not state.get("response"):
            raise HTTPException(status_code=500, detail="Failed to generate response")

        execution_time = (time.time() - start_time) * 1000

        logger.info(
            "Chat message processed successfully",
            request_id=request_id,
            intent=state.get("intent"),
            properties_count=len(state.get("properties") or []),
            recommendations_count=len(state.get("recommendations") or []),
            execution_time_ms=execution_time,
        )

        return ChatResponse(
            response=state["response"],
            intent=state.get("intent"),
            search_params=state.get("search_params"),
            properties=state.get("properties"),
            services=state.get("services"),
            recommendations=state.get("recommendations"),
            formatted_response=state.get("formatted_response"),
            processing_steps=state.get("processing_steps", []),
            request_id=request_id,
            timestamp=time.time(),
            platform=request.platform,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Chat processing failed", request_id=request_id, error=str(e), exc_info=True
        )
        raise HTTPException(status_code=500, detail="Chat processing failed")


@app.post("/workflow", response_model=WorkflowResponse)
async def process_workflow_request(
    request: WorkflowRequest, request_id: str = Depends(get_request_id)
):
    """
    Advanced workflow processing with detailed step information.

    This endpoint provides more detailed control and information about
    the workflow processing, including timing, debug info, and step-by-step results.

    Useful for:
    - Debugging workflow issues
    - Performance analysis
    - Integration testing
    - Development and monitoring
    """
    if not NODES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Node-based workflow not available")

    start_time = time.time()
    step_timings = {}

    try:
        # Create initial conversation state
        state = ConversationState(
            user_message=request.message,
            user_id=request.user_id,
            platform=request.platform,
            session_id=request.session_id,
            intent=None,
            search_params=None,
            context={},
            properties=None,
            recommendations=None,
            response=None,
            formatted_response=None,
            processing_steps=[],
            error=None,
        )

        logger.info(
            "Processing workflow request",
            request_id=request_id,
            user_id=request.user_id,
            platform=request.platform,
            include_steps=request.include_steps,
            include_debug=request.include_debug,
        )

        # Step 1: Parse user input
        step_start = time.time()
        state = await parse_user_input(state)
        step_timings["parse_input"] = (time.time() - step_start) * 1000

        if state.get("error"):
            raise HTTPException(
                status_code=400, detail=f"Input parsing failed: {state['error']}"
            )

        # Step 2: Search for properties (if applicable)
        intent = state.get("intent")
        if intent in [
            "search",
            "find",
            "show",
            "list",
            "details",
            "market",
            "affordability",
        ]:
            step_start = time.time()
            state = await search_properties_node(state)
            step_timings["property_search"] = (time.time() - step_start) * 1000

        # Step 3: Generate recommendations (if we have properties)
        if state.get("properties"):
            step_start = time.time()
            state = await generate_recommendations_node(state)
            step_timings["recommendations"] = (time.time() - step_start) * 1000

        # Step 4: Format response
        step_start = time.time()
        state = await format_response_node(state)
        step_timings["format_response"] = (time.time() - step_start) * 1000

        if not state.get("response"):
            raise HTTPException(status_code=500, detail="Failed to generate response")

        total_execution_time = (time.time() - start_time) * 1000

        # Prepare response
        response_data = {
            "final_response": state["response"],
            "intent": state.get("intent"),
            "search_params": state.get("search_params"),
            "properties_found": len(state.get("properties") or []),
            "recommendations_count": len(state.get("recommendations") or []),
            "processing_steps": state.get("processing_steps", []),
            "execution_time_ms": total_execution_time,
            "request_id": request_id,
            "timestamp": time.time(),
        }

        # Include optional detailed data
        if request.include_steps:
            response_data["properties"] = state.get("properties")
            response_data["recommendations"] = state.get("recommendations")

        if request.include_debug:
            response_data["debug_info"] = {
                "step_timings": step_timings,
                "context": state.get("context"),
                "formatted_response": state.get("formatted_response"),
                "state_keys": list(state.keys()),
            }

        logger.info(
            "Workflow request processed successfully",
            request_id=request_id,
            intent=state.get("intent"),
            properties_count=len(state.get("properties") or []),
            recommendations_count=len(state.get("recommendations") or []),
            execution_time_ms=total_execution_time,
        )

        return WorkflowResponse(**response_data)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Workflow processing failed",
            request_id=request_id,
            error=str(e),
            exc_info=True,
        )
        raise HTTPException(status_code=500, detail="Workflow processing failed")


@app.get("/nodes/status", response_model=Dict[str, Any])
async def get_nodes_status():
    """Get status of node functions and workflow components."""

    try:
        status = {"nodes_available": NODES_AVAILABLE, "timestamp": time.time()}

        if NODES_AVAILABLE:
            # Test basic node imports
            node_status = {
                "parse_user_input": "available",
                "search_properties_node": "available",
                "generate_recommendations_node": "available",
                "format_response_node": "available",
            }

            status["node_functions"] = node_status
            status["workflow_ready"] = True
        else:
            status["workflow_ready"] = False
            status["error"] = "Node functions not imported"

        return status

    except Exception as e:
        logger.error("Failed to get node status", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get node status")


# === DJANGO INTEGRATION ENDPOINTS ===


class PropertySearchRequest(BaseModel):
    """Property search request model."""

    user_id: str
    search_criteria: Dict[str, Any]
    include_recommendations: bool = True
    max_results: int = 20


class PropertySearchResponse(BaseModel):
    """Property search response model."""

    properties: List[Dict[str, Any]]
    recommendations: Optional[List[Dict[str, Any]]] = None
    user_preferences: Optional[Dict[str, Any]] = None
    search_summary: Dict[str, Any]
    request_id: str
    timestamp: float


class ChatProcessRequest(BaseModel):
    """Chat processing request model."""

    user_id: str
    message: str
    conversation_history: Optional[List[Dict[str, str]]] = None
    context: Optional[Dict[str, Any]] = None


class ChatProcessResponse(BaseModel):
    """Chat processing response model."""

    response: str
    actions_taken: List[str]
    data_retrieved: Optional[Dict[str, Any]] = None
    suggestions: Optional[List[str]] = None
    request_id: str
    timestamp: float


def _safe_serialize_for_prompt(data: Any) -> str:
    """Serialize prompt context safely without raising serialization errors."""

    try:
        return json.dumps(data, ensure_ascii=False, default=str)
    except Exception:  # noqa: BLE001 - ensure prompt serialization never raises
        return str(data)


@app.post("/api/search-properties", response_model=PropertySearchResponse)
async def search_properties_endpoint(
    request: PropertySearchRequest, request_id: str = Depends(get_request_id)
):
    """
    Enhanced property search with AI recommendations.

    Combines property search with user preferences and AI-powered recommendations.
    """
    try:
        from tools import (
            search_properties,
            fetch_user_preferences,
            generate_recommendations,
            save_search_history,
        )

        logger.info(
            "Property search started",
            request_id=request_id,
            user_id=request.user_id,
            criteria=request.search_criteria,
        )

        start_time = time.time()

        # 1. Fetch user preferences
        user_prefs_result = await fetch_user_preferences.ainvoke(
            {"user_id": request.user_id}
        )

        # 2. Perform property search
        search_result = await search_properties.ainvoke(request.search_criteria)

        # Parse the search results (this would need actual parsing)
        # For now, we'll simulate the structure
        properties = []  # This would be parsed from search_result

        # 3. Generate recommendations if requested
        recommendations = None
        if request.include_recommendations and properties:
            # Get user preferences in proper format for recommendations
            user_preferences = {}  # This would be parsed from user_prefs_result

            rec_result = await generate_recommendations.ainvoke(
                {
                    "user_preferences": user_preferences,
                    "properties": properties[:10],  # Limit for recommendation analysis
                    "max_recommendations": 5,
                }
            )

            # Parse recommendations
            recommendations = []  # This would be parsed from rec_result

        # 4. Save search history
        await save_search_history.ainvoke(
            {
                "user_id": request.user_id,
                "search_filters": request.search_criteria,
                "results_count": len(properties),
            }
        )

        response_time = (time.time() - start_time) * 1000

        logger.info(
            "Property search completed",
            request_id=request_id,
            properties_found=len(properties),
            recommendations_generated=len(recommendations) if recommendations else 0,
            response_time_ms=response_time,
        )

        return PropertySearchResponse(
            properties=properties,
            recommendations=recommendations,
            user_preferences=(
                user_preferences if "user_preferences" in locals() else None
            ),
            search_summary={
                "total_results": len(properties),
                "search_criteria": request.search_criteria,
                "response_time_ms": response_time,
            },
            request_id=request_id,
            timestamp=time.time(),
        )

    except Exception as e:
        logger.error("Property search failed", request_id=request_id, error=str(e))
        raise HTTPException(status_code=500, detail="Property search failed")


@app.post("/api/process-chat", response_model=ChatProcessResponse)
async def process_chat_endpoint(
    request: ChatProcessRequest, request_id: str = Depends(get_request_id)
):
    """
    Process chat messages with AI agent workflow.

    Handles natural language property search and provides intelligent responses.
    """
    try:
        from tools import (
            search_properties,
            fetch_user_preferences,
            analyze_user_behavior,
            get_search_history,
        )

        logger.info(
            "Chat processing started",
            request_id=request_id,
            user_id=request.user_id,
            message_length=len(request.message),
        )

        start_time = time.time()
        actions_taken = []
        data_retrieved = {}

        intent = (
            request.context.get("intent_hint")
            if request.context and isinstance(request.context, dict)
            else "general"
        )
        if intent:
            data_retrieved["intent_hint"] = intent

        # This is a simplified implementation
        # In a full implementation, you'd use LangGraph to orchestrate the AI workflow

        # 1. Gather any existing session context so the AI can decide how to respond
        if request.context:
            data_retrieved["session_context"] = request.context

        # 2. Proactively fetch useful personalization data so the AI can reference it
        try:
            user_prefs = await fetch_user_preferences.ainvoke(
                {"user_id": request.user_id}
            )
            data_retrieved["user_preferences"] = user_prefs
            actions_taken.append("Retrieved user preferences")
        except Exception as fetch_error:
            logger.warning(
                "Failed to fetch user preferences",
                request_id=request_id,
                user_id=request.user_id,
                error=str(fetch_error),
            )

        try:
            search_history = await get_search_history.ainvoke(
                {"user_id": request.user_id, "limit": 5}
            )
            data_retrieved["search_history"] = search_history
            actions_taken.append("Retrieved search history")
        except Exception as history_error:
            logger.warning(
                "Failed to fetch search history",
                request_id=request_id,
                user_id=request.user_id,
                error=str(history_error),
            )

        # 3. Generate AI response (placeholder)
        # This would use the AI model to generate a natural language response
        model_manager = await get_model_manager()

        history_excerpt = (
            request.conversation_history[-5:]
            if request.conversation_history
            else []
        )

        history_json = _safe_serialize_for_prompt(history_excerpt)
        context_json = _safe_serialize_for_prompt(data_retrieved)
        ai_prompt = dedent(
            f"""
            You are the SmartHome virtual concierge who assists customers with home and
            real estate needs.

            Customer message: {request.message!r}
            Conversation history (most recent entries): {history_json}
            Known context: {context_json}

            Guidelines:
            1. Greet the customer warmly and acknowledge any small-talk or general requests.
            2. If the message is not about real estate yet, invite them to share their goals
               instead of refusing to help.
            3. When housing, service, or market needs are mentioned, offer helpful next steps
               or clarifying questions.
            4. Keep responses concise (under 120 words), upbeat, and professional.
            5. Always offer further assistance related to buying, renting, or exploring
               neighborhoods.
            6. If guard_warnings are present in the context, address them gently in your
               reply and steer the conversation safely.
            """
        ).strip()

        ai_response = await model_manager.generate_response(
            prompt=ai_prompt,
            system_message=(
                "You are the SmartHome virtual concierge. You help with real estate, respond "
                "warmly to greetings, and keep conversations moving without refusing service."
            ),
            max_tokens=500,
            temperature=0.7,
        )

        actions_taken.append("Generated AI response")

        # 4. Generate suggestions for follow-up
        suggestions = [
            "Tell me about the type of place or neighborhood you're considering.",
            "Share your budget or timeline so I can tailor some ideas.",
            "Ask about buying, renting, or market trends - I'm happy to help.",
        ]

        response_time = (time.time() - start_time) * 1000

        logger.info(
            "Chat processing completed",
            request_id=request_id,
            actions_count=len(actions_taken),
            response_time_ms=response_time,
        )

        return ChatProcessResponse(
            response=ai_response.content,
            actions_taken=actions_taken,
            data_retrieved=data_retrieved,
            suggestions=suggestions,
            request_id=request_id,
            timestamp=time.time(),
        )

    except Exception as e:
        logger.error("Chat processing failed", request_id=request_id, error=str(e))
        raise HTTPException(status_code=500, detail="Chat processing failed")


@app.post("/internal/process-chat")
async def process_chat_request(
    request: Dict[str, Any], background_tasks: BackgroundTasks
):
    """
    Internal endpoint for Django chat processing.

    This endpoint will be called by Django's chat API to process user messages.
    """
    # Legacy endpoint - redirect to new chat processing
    chat_request = ChatProcessRequest(
        user_id=request.get("user_id", "unknown"),
        message=request.get("message", ""),
        conversation_history=request.get("conversation_history"),
        context=request.get("context"),
    )

    return await process_chat_endpoint(chat_request)


# === TOOL TESTING ENDPOINTS ===

if settings.debug:

    @app.post("/debug/test-tools")
    async def test_tools_endpoint():
        """Debug endpoint to test all AI tools (development only)."""
        try:
            from tools import (
                calculate_affordability,
                analyze_user_behavior,
                calculate_property_score,
            )

            results = {}

            # Test affordability calculation
            affordability_result = await calculate_affordability.ainvoke(
                {
                    "property_price": 400000,
                    "annual_income": 80000,
                    "down_payment": 80000,
                    "interest_rate": 6.5,
                    "loan_term": 30,
                }
            )
            results["affordability"] = affordability_result[:200] + "..."

            # Test behavior analysis
            behavior_result = await analyze_user_behavior.ainvoke(
                {"search_history": []}
            )
            results["behavior_analysis"] = behavior_result[:200] + "..."

            # Test property scoring
            sample_property = {
                "mls_number": "TEST123",
                "list_price": 450000,
                "address": {"city": "Austin", "state": "TX"},
                "details": {"num_bedrooms": 3, "property_type": "Single Family"},
            }

            score_result = await calculate_property_score.ainvoke(
                {
                    "property_data": sample_property,
                    "user_preferences": {"budget": {"min": 400000, "max": 500000}},
                }
            )
            results["property_score"] = score_result[:200] + "..."

            return {"status": "success", "tool_tests": results}

        except Exception as e:
            logger.error("Tool testing failed", error=str(e))
            return {"status": "error", "error": str(e)}


# === ERROR HANDLERS ===


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with proper logging."""
    request_id = getattr(request.state, "request_id", "unknown")

    logger.warning(
        "HTTP exception",
        request_id=request_id,
        status_code=exc.status_code,
        detail=exc.detail,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail, request_id=request_id, timestamp=time.time()
        ).dict(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with proper logging."""
    request_id = getattr(request.state, "request_id", "unknown")

    logger.error(
        "Unhandled exception", request_id=request_id, error=str(exc), exc_info=True
    )

    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc) if settings.debug else "An unexpected error occurred",
            request_id=request_id,
            timestamp=time.time(),
        ).dict(),
    )


# === LANGGRAPH WORKFLOW ENDPOINTS ===


@app.post("/workflow/v2", response_model=ChatResponse)
async def process_langgraph_workflow(
    request: ChatRequest, request_id: str = Depends(get_request_id)
):
    """
    Process chat request using LangGraph workflow (v2).

    This is the new implementation using StateGraph and ToolNode pattern
    following Kaggle best practices for visualizable workflows.

    Features:
    - Complete LangGraph workflow with conditional routing
    - Tool-based property search and recommendations
    - Multi-platform response formatting
    - Comprehensive error handling and logging
    """
    if not WORKFLOW_AVAILABLE:
        raise HTTPException(status_code=503, detail="LangGraph workflow not available")

    start_time = time.time()

    try:
        # Create initial conversation state
        state = create_initial_state(
            user_message=request.message,
            user_id=request.user_id,
            platform=request.platform,
            session_id=request.session_id,
            request_id=request_id,
        )

        logger.info(
            "Processing LangGraph workflow",
            request_id=request_id,
            user_id=request.user_id,
            platform=request.platform,
            message_length=len(request.message),
        )

        # Execute the complete workflow
        result_state = await execute_workflow(state, debug=settings.debug)

        # Calculate execution time
        execution_time = time.time() - start_time

        # CRITICAL FIX: Validate and ensure response is always a valid string
        response_text = result_state.get("response")
        if not response_text or not isinstance(response_text, str) or response_text.strip() == "":
            logger.error(f"Invalid response from workflow: {repr(response_text)} - using fallback")
            response_text = "I apologize, but I couldn't process your request properly. Please try again."
        
        # Return structured response
        response = ChatResponse(
            response=response_text,
            intent=result_state.get("intent"),
            search_params=result_state.get("search_params"),
            properties=result_state.get("properties"),
            services=result_state.get("services"),
            recommendations=result_state.get("recommendations"),
            formatted_response=result_state.get("formatted_response"),
            processing_steps=result_state.get("processing_steps", []),
            request_id=request_id,
            timestamp=time.time(),
            platform=request.platform,
        )

        logger.info(
            "LangGraph workflow completed",
            request_id=request_id,
            execution_time_ms=execution_time * 1000,
            intent=result_state.get("intent"),
            properties_count=len(result_state.get("properties") or []),
            recommendations_count=len(result_state.get("recommendations") or []),
        )

        return response

    except Exception as e:
        logger.error(
            "LangGraph workflow failed",
            request_id=request_id,
            error=str(e),
            execution_time_ms=(time.time() - start_time) * 1000,
        )

        # Return error response
        return ChatResponse(
            response=f"I apologize, but I encountered an error: {str(e)}",
            intent=None,
            properties=None,
            recommendations=None,
            formatted_response=None,
            processing_steps=[f"❌ Workflow failed: {str(e)}"],
            request_id=request_id,
            timestamp=time.time(),
            platform=request.platform,
        )


@app.post("/workflow/stream/v2")
async def stream_langgraph_workflow(
    request: ChatRequest, request_id: str = Depends(get_request_id)
):
    """
    Stream LangGraph workflow execution with intermediate results.

    Returns Server-Sent Events (SSE) stream of workflow execution
    showing step-by-step progress through the LangGraph workflow.

    Perfect for:
    - Real-time user feedback
    - Debugging workflow execution
    - Performance monitoring
    - Progressive response building
    """
    if not WORKFLOW_AVAILABLE:
        raise HTTPException(status_code=503, detail="LangGraph workflow not available")

    async def generate_stream():
        try:
            # Create initial conversation state
            state = create_initial_state(
                user_message=request.message,
                user_id=request.user_id,
                platform=request.platform,
                session_id=request.session_id,
                request_id=request_id,
            )

            logger.info(
                "Starting streaming LangGraph workflow",
                request_id=request_id,
                user_id=request.user_id,
            )

            # Stream workflow execution
            results = await stream_workflow(state)

            for i, result in enumerate(results):
                yield f"data: {json.dumps(result)}\n\n"

                # Add small delay for better user experience
                if i < len(results) - 1:
                    await asyncio.sleep(0.1)

            yield "data: [DONE]\n\n"

        except Exception as e:
            error_data = {
                "error": str(e),
                "request_id": request_id,
                "timestamp": time.time(),
            }
            yield f"data: {json.dumps(error_data)}\n\n"

    return StreamingResponse(
        generate_stream(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


@app.get("/workflow/visualize")
async def get_workflow_visualization():
    """
    Generate visual representation of the LangGraph workflow.

    Returns Mermaid diagram showing:
    - All workflow nodes and their connections
    - Conditional routing logic
    - Tool integration points
    - Entry and exit points

    Perfect for:
    - Documentation and onboarding
    - Debugging workflow logic
    - Architecture reviews
    - Team collaboration
    """
    if not WORKFLOW_AVAILABLE:
        raise HTTPException(status_code=503, detail="LangGraph workflow not available")

    try:
        # Generate workflow visualization
        mermaid_graph = visualize_workflow()

        return JSONResponse(
            {
                "visualization": mermaid_graph,
                "format": "mermaid",
                "workflow_stats": get_workflow_stats(),
                "generated_at": time.time(),
            }
        )

    except Exception as e:
        logger.error(f"Failed to generate workflow visualization: {e}")
        raise HTTPException(status_code=500, detail=f"Visualization failed: {str(e)}")


@app.get("/workflow/stats")
async def get_workflow_statistics():
    """
    Get comprehensive statistics about the LangGraph workflow.

    Returns:
    - Node count and types
    - Tool count and names
    - Possible execution paths
    - Performance characteristics
    - Configuration details
    """
    if not WORKFLOW_AVAILABLE:
        raise HTTPException(status_code=503, detail="LangGraph workflow not available")

    try:
        stats = get_workflow_stats()

        # Add runtime information
        stats.update(
            {
                "runtime_info": {
                    "nodes_available": NODES_AVAILABLE,
                    "workflow_available": WORKFLOW_AVAILABLE,
                    "debug_mode": settings.debug,
                    "environment": "development" if settings.debug else "production",
                },
                "performance": {
                    "estimated_avg_execution_time_ms": 2500,
                    "estimated_max_execution_time_ms": 10000,
                    "memory_usage_estimate_mb": "50-100",
                    "concurrent_requests_supported": 10,
                },
                "capabilities": {
                    "supports_streaming": True,
                    "supports_visualization": True,
                    "supports_multi_platform": True,
                    "supports_personalization": True,
                    "supports_rate_limiting": True,
                },
            }
        )

        return JSONResponse(stats)

    except Exception as e:
        logger.error(f"Failed to get workflow statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Statistics failed: {str(e)}")


# === DEVELOPMENT UTILITIES ===

if settings.debug:

    @app.get("/debug/config", response_model=Dict[str, Any])
    async def debug_config():
        """Debug endpoint to view current configuration (development only)."""
        return {
            "server": {
                "host": settings.server_host,
                "port": settings.server_port,
                "debug": settings.debug,
            },
            "providers": {
                "primary": settings.primary_model_provider,
                "openai_configured": bool(settings.openai_api_key),
                "google_configured": bool(settings.google_api_key),
            },
            "django": {
                "base_url": settings.django_base_url,
                "api_key_configured": bool(settings.django_internal_api_key),
            },
        }


# === SERVER ENTRY POINT ===

if __name__ == "__main__":
    import uvicorn

    logger.info("Starting AI Engine Server in standalone mode")

    uvicorn.run(
        "server:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=settings.reload,
        workers=settings.workers if not settings.reload else 1,
        log_level=settings.log_level.lower(),
        access_log=True,
    )
