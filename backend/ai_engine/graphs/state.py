"""
LangGraph Workflow State Definitions

This module defines the state schema for LangGraph workflows in the SmartHome AI Engine.
Following Kaggle best practices for structured state management and type safety.

The ConversationState TypedDict defines all fields needed for the complete AI workflow
from user input parsing through property search, recommendations, and response formatting.

Author: Nariman Jafari
Date: September 15, 2025
"""

from typing import Any, Dict, List, Optional, TypedDict
from datetime import datetime


class ConversationState(TypedDict):
    """
    Complete state schema for LangGraph workflow processing.

    This state is passed through all workflow nodes and contains:
    - User input and session data
    - Parsed intent and search parameters
    - Processing results (properties, recommendations)
    - Formatted output responses
    - Workflow metadata and error handling

    All fields are designed to be JSON-serializable for Redis persistence.
    """

    # === INPUT DATA ===
    user_message: str  # Original user message
    user_id: Optional[str]  # User identifier (Telegram ID, session ID, etc.)
    platform: str  # "telegram", "web", "api"
    session_id: Optional[str]  # Conversation session identifier
    request_id: Optional[str]  # Unique request identifier for tracking
    timestamp: Optional[float]  # Request timestamp for session management

    # === PARSED DATA ===
    intent: Optional[
        str
    ]  # Detected intent: "search", "details", "market", "affordability"
    search_params: Optional[
        Dict[str, Any]
    ]  # Extracted search parameters (location, price, etc.)
    context: Optional[Dict[str, Any]]  # Conversation context and user preferences
    confidence: Optional[float]  # Intent detection confidence score

    # === USER DATA ===
    user_preferences: Optional[Dict[str, Any]]  # User preferences from Django backend
    user_profile: Optional[Dict[str, Any]]  # User profile information
    search_history: Optional[
        List[Dict[str, Any]]
    ]  # Recent search history for personalization

    # === PROCESSING RESULTS ===
    properties: Optional[List[Dict[str, Any]]]  # Property search results
    services: Optional[Dict[str, Any]]  # Nearby service search results
    recommendations: Optional[List[Dict[str, Any]]]  # Personalized recommendations
    market_data: Optional[Dict[str, Any]]  # Market summary and analysis
    affordability_analysis: Optional[Dict[str, Any]]  # Affordability calculations

    # === TOOL RESULTS ===
    tool_calls: Optional[List[Dict[str, Any]]]  # History of tool invocations
    tool_results: Optional[Dict[str, Any]]  # Results from tool executions
    tool_errors: Optional[List[str]]  # Any tool execution errors

    # === OUTPUT DATA ===
    response: Optional[str]  # Final text response for user
    formatted_response: Optional[Dict[str, Any]]  # Platform-specific formatted response
    response_metadata: Optional[Dict[str, Any]]  # Response generation metadata

    # === WORKFLOW METADATA ===
    processing_steps: List[str]  # Step-by-step processing log
    current_node: Optional[str]  # Current workflow node for debugging
    next_node: Optional[str]  # Next node to execute (for conditional routing)
    workflow_path: Optional[List[str]]  # Path taken through workflow
    execution_time: Optional[float]  # Total execution time in seconds

    # === ERROR HANDLING ===
    error: Optional[str]  # Primary error message
    error_details: Optional[Dict[str, Any]]  # Detailed error information
    error_recovery: Optional[str]  # Error recovery strategy
    warnings: Optional[List[str]]  # Non-fatal warnings

    # === PERFORMANCE TRACKING ===
    node_timings: Optional[Dict[str, float]]  # Execution time per node
    memory_usage: Optional[Dict[str, int]]  # Memory usage tracking
    api_calls: Optional[int]  # Number of external API calls
    cache_hits: Optional[int]  # Number of cache hits

    # === FEATURE FLAGS ===
    enable_ai_enhancement: Optional[bool]  # Use AI for input enhancement
    enable_personalization: Optional[bool]  # Use user data for personalization
    enable_streaming: Optional[bool]  # Enable response streaming
    debug_mode: Optional[bool]  # Enable detailed debugging

    # === CONDITIONAL ROUTING ===
    should_search: Optional[bool]  # Should execute property search
    should_recommend: Optional[bool]  # Should generate recommendations
    should_format: Optional[bool]  # Should format response
    should_end: Optional[bool]  # Should end workflow

    # === STREAMING SUPPORT ===
    stream_chunks: Optional[List[str]]  # Streaming response chunks
    streaming_active: Optional[bool]  # Is streaming currently active

    # === RATE LIMITING ===
    rate_limit_remaining: Optional[int]  # Remaining API calls for user
    rate_limit_reset: Optional[float]  # Rate limit reset timestamp


class WorkflowConfig(TypedDict):
    """Configuration for workflow execution"""

    # Model settings
    model_name: Optional[str]  # AI model to use (gpt-4o, gemini-pro, etc.)
    temperature: Optional[float]  # Model temperature setting
    max_tokens: Optional[int]  # Maximum tokens for AI responses

    # Performance settings
    timeout: Optional[float]  # Workflow timeout in seconds
    max_retries: Optional[int]  # Maximum retry attempts
    enable_caching: Optional[bool]  # Enable result caching

    # Platform settings
    response_format: Optional[str]  # Response format preference
    include_debug: Optional[bool]  # Include debug information

    # Feature toggles
    use_ai_enhancement: Optional[bool]  # Use AI for input enhancement
    use_personalization: Optional[bool]  # Use user data for personalization
    use_market_data: Optional[bool]  # Include market analysis


class NodeResult(TypedDict):
    """Result from individual node execution"""

    node_name: str  # Name of the executed node
    success: bool  # Whether execution was successful
    execution_time: float  # Execution time in seconds
    output: Optional[Dict[str, Any]]  # Node output data
    error: Optional[str]  # Error message if failed
    next_node: Optional[str]  # Suggested next node


# === STATE UTILITY FUNCTIONS ===


def create_initial_state(
    user_message: str,
    user_id: Optional[str] = None,
    platform: str = "telegram",
    session_id: Optional[str] = None,
    request_id: Optional[str] = None,
    config: Optional[WorkflowConfig] = None,
) -> ConversationState:
    """
    Create an initial conversation state for workflow execution.

    Args:
        user_message: The user's input message
        user_id: User identifier
        platform: Platform type (telegram, web, api)
        session_id: Session identifier
        request_id: Unique request identifier
        config: Workflow configuration

    Returns:
        ConversationState: Initial state for workflow
    """
    # Create the base state with explicit fields
    state = ConversationState(
        # Input data
        user_message=user_message,
        user_id=user_id,
        platform=platform,
        session_id=session_id,
        request_id=request_id or f"req_{datetime.now().timestamp()}",
        timestamp=datetime.now().timestamp(),
        # Parsed data (initially None)
        intent=None,
        search_params=None,
        context=None,
        confidence=None,
        # User data (initially None)
        user_preferences=None,
        user_profile=None,
        search_history=None,
        # Processing results (initially None)
        properties=None,
        services=None,
        recommendations=None,
        market_data=None,
        affordability_analysis=None,
        # Tool results (initially None/empty)
        tool_calls=None,
        tool_results=None,
        tool_errors=None,
        # Output data (initially None)
        response=None,
        formatted_response=None,
        response_metadata=None,
        # Workflow metadata (initialize collections and current node)
        processing_steps=[],
        current_node=None,
        next_node=None,
        workflow_path=[],
        execution_time=None,
        # Error handling (initialize empty lists/None)
        error=None,
        error_details=None,
        error_recovery=None,
        warnings=[],
        # Performance tracking (initially None)
        node_timings=None,
        memory_usage=None,
        api_calls=0,
        cache_hits=0,
        # Feature flags (from config or defaults)
        enable_ai_enhancement=(
            config.get("use_ai_enhancement", True) if config else True
        ),
        enable_personalization=(
            config.get("use_personalization", True) if config else True
        ),
        enable_streaming=False,
        debug_mode=config.get("include_debug", False) if config else False,
        # Conditional routing (initialize)
        should_search=False,
        should_recommend=False,
        should_format=True,
        should_end=False,
        # Streaming support (initially None/False)
        stream_chunks=None,
        streaming_active=False,
        # Rate limiting (initially None)
        rate_limit_remaining=None,
        rate_limit_reset=None,
    )

    return state


def validate_state(state: ConversationState) -> bool:
    """
    Validate that a conversation state has required fields.

    Args:
        state: The state to validate

    Returns:
        bool: True if state is valid
    """
    required_fields = ["user_message", "platform", "processing_steps"]

    for field in required_fields:
        if field not in state or state[field] is None:
            return False

    # Validate platform value
    if state["platform"] not in ["telegram", "web", "api"]:
        return False

    return True


def add_processing_step(state: ConversationState, step: str) -> None:
    """
    Add a processing step to the state.

    Args:
        state: The conversation state
        step: The step description to add
    """
    if "processing_steps" not in state:
        state["processing_steps"] = []
    state["processing_steps"].append(step)


def add_workflow_node(state: ConversationState, node_name: str) -> None:
    """
    Add a node to the workflow path.

    Args:
        state: The conversation state
        node_name: The name of the node being executed
    """
    if "workflow_path" not in state:
        state["workflow_path"] = []
    state["workflow_path"].append(node_name)
    state["current_node"] = node_name


def set_error(
    state: ConversationState, error: str, details: Optional[Dict[str, Any]] = None
) -> None:
    """
    Set an error in the state.

    Args:
        state: The conversation state
        error: The error message
        details: Optional detailed error information
    """
    state["error"] = error
    if details:
        state["error_details"] = details
    add_processing_step(state, f"❌ Error: {error}")


def add_warning(state: ConversationState, warning: str) -> None:
    """
    Add a warning to the state.

    Args:
        state: The conversation state
        warning: The warning message
    """
    if "warnings" not in state:
        state["warnings"] = []
    state["warnings"].append(warning)
    add_processing_step(state, f"⚠️ Warning: {warning}")


# Export all state-related classes and functions
__all__ = [
    "ConversationState",
    "WorkflowConfig",
    "NodeResult",
    "create_initial_state",
    "validate_state",
    "add_processing_step",
    "add_workflow_node",
    "set_error",
    "add_warning",
]
