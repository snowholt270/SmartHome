"""
Base Property Agent for SmartHome Real Estate Bot
Provides common functionality and interface for all specialized agents
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
import asyncio
import structlog
from datetime import datetime
from langchain_core.language_models import BaseLanguageModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field

from config.langraph_config import config
from src.services.api_client import PropertyAPIService
from src.models.property import BotUserState, SearchFilters, Listing


logger = structlog.get_logger(__name__)


class AgentError(Exception):
    """Base exception for agent-related errors"""
    pass


class AgentTimeoutError(AgentError):
    """Raised when agent operation times out"""
    pass


class AgentConfigurationError(AgentError):
    """Raised when agent configuration is invalid"""
    pass


class BaseAgentState(BaseModel):
    """
    Base state model for all agents
    Contains common state information shared across agent workflows
    """
    user_id: int = Field(..., description="Telegram user ID")
    chat_id: Optional[int] = Field(default=None, description="Telegram chat ID") 
    current_step: str = Field(default="init", description="Current workflow step")
    error_count: int = Field(default=0, description="Number of errors encountered")
    last_activity: datetime = Field(default_factory=datetime.now, description="Last activity timestamp")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context data")
    
    # Agent workflow tracking
    agent_name: str = Field(..., description="Name of the current agent")
    workflow_id: str = Field(..., description="Unique workflow identifier")
    previous_agent: Optional[str] = Field(default=None, description="Previous agent in handoff chain")
    
    # User interaction data
    user_message: str = Field(default="", description="Current user message")
    bot_response: str = Field(default="", description="Generated bot response")
    
    class Config:
        arbitrary_types_allowed = True


class BasePropertyAgent(ABC):
    """
    Abstract base class for all property-related agents
    Provides common functionality, logging, error handling, and integration patterns
    """
    
    def __init__(
        self, 
        agent_name: str,
        api_service: PropertyAPIService,
        agent_config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize base property agent
        
        Args:
            agent_name: Name identifier for this agent
            api_service: PropertyAPIService instance for backend communication
            agent_config: Agent-specific configuration overrides
        """
        self.agent_name = agent_name
        self.api_service = api_service
        self.logger = logger.bind(agent=agent_name)
        
        # Get agent configuration
        self.config = config.get_agent_config(agent_name)
        if agent_config:
            self.config.update(agent_config)
        
        # Initialize language model
        self.llm = self._initialize_llm()
        
        # Initialize state graph (to be implemented by subclasses)
        self.workflow: Optional[StateGraph] = None
        
        # Performance tracking
        self.start_time: Optional[datetime] = None
        self.operation_count = 0
        
        self.logger.info("Agent initialized", config=self.config)
    
    def _initialize_llm(self) -> BaseLanguageModel:
        """
        Initialize the language model for this agent
        
        Returns:
            Configured language model instance
        """
        try:
            return ChatGoogleGenerativeAI(
                model=self.config["model_name"],
                temperature=self.config["temperature"],
                max_tokens=self.config["max_tokens"],
                google_api_key=self.config["api_key"],
            )
        except Exception as e:
            self.logger.error("Failed to initialize language model", error=str(e))
            raise AgentConfigurationError(f"Language model initialization failed: {e}")
    
    @abstractmethod
    async def process_request(
        self, 
        user_message: str, 
        user_state: BotUserState,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user request through this agent's workflow
        
        Args:
            user_message: User's input message
            user_state: Current user state and session data
            context: Additional context information
            
        Returns:
            Dictionary containing response and updated state
        """
        pass
    
    @abstractmethod
    def build_workflow(self) -> StateGraph:
        """
        Build the LangGraph workflow for this agent
        
        Returns:
            Configured StateGraph for agent workflow
        """
        pass
    
    def get_agent_info(self) -> Dict[str, Any]:
        """
        Get information about this agent
        
        Returns:
            Dictionary with agent metadata and capabilities
        """
        return {
            "name": self.agent_name,
            "description": self.__class__.__doc__ or "Property agent",
            "capabilities": self.get_capabilities(),
            "config": self.config,
            "status": "active" if self.workflow else "not_configured"
        }
    
    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """
        Get list of capabilities this agent provides
        
        Returns:
            List of capability strings
        """
        pass
    
    def can_handle_request(self, user_message: str, intent: Optional[str] = None) -> float:
        """
        Determine if this agent can handle a specific request
        
        Args:
            user_message: User's input message
            intent: Classified intent (if available)
            
        Returns:
            Confidence score (0.0 to 1.0) for handling this request
        """
        # Default implementation - should be overridden by subclasses
        return 0.0
    
    async def validate_input(self, user_message: str) -> bool:
        """
        Validate user input for this agent
        
        Args:
            user_message: User's input message
            
        Returns:
            True if input is valid for this agent
        """
        if not user_message or not user_message.strip():
            return False
        
        # Additional validation can be implemented by subclasses
        return True
    
    def create_base_state(
        self, 
        user_id: int, 
        chat_id: int, 
        user_message: str,
        workflow_id: Optional[str] = None
    ) -> BaseAgentState:
        """
        Create base agent state for workflow
        
        Args:
            user_id: Telegram user ID
            chat_id: Telegram chat ID
            user_message: Current user message
            workflow_id: Unique workflow identifier
            
        Returns:
            Initialized BaseAgentState instance
        """
        import uuid
        
        return BaseAgentState(
            user_id=user_id,
            chat_id=chat_id,
            user_message=user_message,
            agent_name=self.agent_name,
            workflow_id=workflow_id or str(uuid.uuid4()),
            last_activity=datetime.now()
        )
    
    async def handle_error(
        self, 
        error: Exception, 
        state: BaseAgentState,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Handle errors during agent processing
        
        Args:
            error: Exception that occurred
            state: Current agent state
            context: Additional context about the error
            
        Returns:
            Error response dictionary
        """
        self.logger.error(
            "Agent error occurred",
            error=str(error),
            error_type=type(error).__name__,
            context=context,
            workflow_id=state.workflow_id,
            user_id=state.user_id
        )
        
        # Update error count
        state.error_count += 1
        
        # Generate user-friendly error message
        if isinstance(error, AgentTimeoutError):
            error_message = "I'm taking longer than expected to process your request. Please try again."
        elif isinstance(error, AgentConfigurationError):
            error_message = "I'm experiencing some technical difficulties. Please try again later."
        else:
            error_message = "I encountered an issue processing your request. Please try rephrasing or try again."
        
        return {
            "success": False,
            "error": str(error),
            "user_message": error_message,
            "state": state,
            "needs_fallback": state.error_count >= config.langraph.agent_system.agent_retry_attempts
        }
    
    def start_operation(self) -> None:
        """Start timing an operation"""
        self.start_time = datetime.now()
        self.operation_count += 1
    
    def end_operation(self) -> Optional[float]:
        """
        End timing an operation
        
        Returns:
            Operation duration in seconds (None if not started)
        """
        if self.start_time:
            duration = (datetime.now() - self.start_time).total_seconds()
            self.logger.info(
                "Operation completed",
                duration_seconds=duration,
                operation_count=self.operation_count
            )
            self.start_time = None
            return duration
        return None
    
    async def execute_with_timeout(
        self, 
        coro, 
        timeout: Optional[int] = None
    ) -> Any:
        """
        Execute a coroutine with timeout protection
        
        Args:
            coro: Coroutine to execute
            timeout: Timeout in seconds (uses config default if None)
            
        Returns:
            Coroutine result
            
        Raises:
            AgentTimeoutError: If operation times out
        """
        timeout = timeout or self.config["timeout"]
        
        try:
            return await asyncio.wait_for(coro, timeout=timeout)
        except asyncio.TimeoutError:
            raise AgentTimeoutError(f"Operation timed out after {timeout} seconds")
    
    def log_workflow_step(
        self, 
        step_name: str, 
        state: BaseAgentState, 
        additional_info: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log workflow step for debugging and monitoring
        
        Args:
            step_name: Name of the workflow step
            state: Current agent state
            additional_info: Additional information to log
        """
        if config.langraph.enable_agent_logs:
            log_data = {
                "step": step_name,
                "workflow_id": state.workflow_id,
                "user_id": state.user_id,
                "agent": self.agent_name,
            }
            
            if additional_info:
                log_data.update(additional_info)
            
            if config.langraph.log_agent_state:
                log_data["state"] = state.dict()
                
            self.logger.info("Workflow step executed", **log_data)


class PropertyAgentRegistry:
    """
    Registry for managing available property agents
    Provides agent discovery and instantiation
    """
    
    def __init__(self):
        self._agents: Dict[str, BasePropertyAgent] = {}
        self._agent_classes: Dict[str, type] = {}
    
    def register_agent(
        self, 
        agent_name: str, 
        agent_class: type, 
        agent_instance: Optional[BasePropertyAgent] = None
    ) -> None:
        """
        Register an agent class or instance
        
        Args:
            agent_name: Name identifier for the agent
            agent_class: Agent class type
            agent_instance: Pre-initialized agent instance (optional)
        """
        self._agent_classes[agent_name] = agent_class
        if agent_instance:
            self._agents[agent_name] = agent_instance
    
    def get_agent(self, agent_name: str) -> Optional[BasePropertyAgent]:
        """
        Get agent instance by name
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Agent instance or None if not found
        """
        return self._agents.get(agent_name)
    
    def list_agents(self) -> List[str]:
        """
        List all registered agent names
        
        Returns:
            List of agent names
        """
        return list(self._agent_classes.keys())
    
    def get_agent_info(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific agent
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Agent information dictionary or None if not found
        """
        agent = self.get_agent(agent_name)
        return agent.get_agent_info() if agent else None


# Global agent registry
agent_registry = PropertyAgentRegistry()
