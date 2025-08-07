"""
LangGraph Configuration for SmartHome Real Estate Bot
Manages LangGraph-specific settings and Google Gemini integration
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
import os
from .settings import Settings


class AgentSystemConfig(BaseModel):
    """Configuration for agent system behavior"""
    max_iterations: int = Field(default=10, description="Maximum iterations for agent workflows")
    timeout_seconds: int = Field(default=30, description="Timeout for agent operations")
    max_concurrent_agents: int = Field(default=5, description="Maximum concurrent agents")
    enable_debugging: bool = Field(default=False, description="Enable detailed agent debugging")
    agent_retry_attempts: int = Field(default=3, description="Number of retry attempts for failed agent operations")


class GeminiModelConfig(BaseModel):
    """Configuration for Google Gemini model integration"""
    model_name: str = Field(default="gemini-2.0-flash-exp", description="Gemini model version")
    temperature: float = Field(default=0.7, description="Model temperature for response creativity")
    max_tokens: int = Field(default=1000, description="Maximum tokens per response")
    top_p: float = Field(default=0.9, description="Nucleus sampling parameter")
    top_k: int = Field(default=40, description="Top-k sampling parameter")
    safety_settings: Dict[str, str] = Field(
        default_factory=lambda: {
            "HARM_CATEGORY_HARASSMENT": "BLOCK_MEDIUM_AND_ABOVE",
            "HARM_CATEGORY_HATE_SPEECH": "BLOCK_MEDIUM_AND_ABOVE", 
            "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_MEDIUM_AND_ABOVE",
            "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_MEDIUM_AND_ABOVE"
        },
        description="Gemini safety settings"
    )


class AgentRoutingConfig(BaseModel):
    """Configuration for agent routing and orchestration"""
    default_agent: str = Field(default="conversation", description="Default agent for unclassified requests")
    routing_confidence_threshold: float = Field(default=0.8, description="Minimum confidence for agent routing")
    enable_agent_handoffs: bool = Field(default=True, description="Enable handoffs between agents")
    handoff_context_size: int = Field(default=5, description="Number of previous messages to include in handoffs")


class LangGraphConfig(BaseSettings):
    """
    LangGraph Configuration Settings
    Integrates with existing Settings class for unified configuration management
    """
    
    # LangGraph Core Settings
    langraph_api_key: Optional[str] = Field(
        default=None, 
        description="LangGraph API key (if using LangGraph Cloud)"
    )
    
    # Agent System Configuration
    agent_system: AgentSystemConfig = Field(default_factory=AgentSystemConfig)
    
    # Gemini Model Configuration
    gemini_model: GeminiModelConfig = Field(default_factory=GeminiModelConfig)
    
    # Agent Routing Configuration
    agent_routing: AgentRoutingConfig = Field(default_factory=AgentRoutingConfig)
    
    # Performance Settings
    enable_caching: bool = Field(default=True, description="Enable response caching")
    cache_ttl_seconds: int = Field(default=300, description="Cache time-to-live in seconds")
    enable_metrics: bool = Field(default=True, description="Enable agent performance metrics")
    
    # Development Settings
    enable_agent_logs: bool = Field(default=True, description="Enable detailed agent logging")
    log_agent_state: bool = Field(default=False, description="Log agent state transitions (debug only)")
    
    class Config:
        env_prefix = "LANGRAPH_"
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra environment variables


class IntegratedConfig:
    """
    Integrated configuration combining existing Settings with LangGraph settings
    Provides unified access to all bot configuration
    """
    
    def __init__(self):
        self.settings = Settings()
        self.langraph = LangGraphConfig()
    
    @property
    def gemini_api_key(self) -> str:
        """Get Gemini API key from existing settings"""
        return self.settings.gemini_api_key
    
    @property
    def bot_token(self) -> str:
        """Get bot token from existing settings"""
        return self.settings.telegram_bot_token
    
    @property
    def backend_base_url(self) -> str:
        """Get backend URL from existing settings"""
        return self.settings.django_api_base_url
    
    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific agent
        
        Args:
            agent_name: Name of the agent ('search', 'conversation', 'recommendation')
            
        Returns:
            Dictionary with agent-specific configuration
        """
        base_config = {
            "model_name": self.langraph.gemini_model.model_name,
            "temperature": self.langraph.gemini_model.temperature,
            "max_tokens": self.langraph.gemini_model.max_tokens,
            "api_key": self.gemini_api_key,
            "max_iterations": self.langraph.agent_system.max_iterations,
            "timeout": self.langraph.agent_system.timeout_seconds,
        }
        
        # Agent-specific overrides
        agent_overrides = {
            "search": {
                "temperature": 0.3,  # More focused for search
                "max_tokens": 800,
            },
            "conversation": {
                "temperature": 0.8,  # More creative for conversation
                "max_tokens": 1200,
            },
            "recommendation": {
                "temperature": 0.5,  # Balanced for recommendations
                "max_tokens": 1000,
            }
        }
        
        if agent_name in agent_overrides:
            base_config.update(agent_overrides[agent_name])
            
        return base_config
    
    def validate_configuration(self) -> List[str]:
        """
        Validate all configuration settings
        
        Returns:
            List of validation errors (empty if all valid)
        """
        errors = []
        
        # Validate existing settings
        if not self.settings.telegram_bot_token:
            errors.append("TELEGRAM_BOT_TOKEN is required")
        
        if not self.settings.gemini_api_key:
            errors.append("GEMINI_API_KEY is required")
            
        if not self.settings.django_api_base_url:
            errors.append("DJANGO_API_BASE_URL is required")
        
        # Validate LangGraph settings
        if self.langraph.agent_system.max_iterations < 1:
            errors.append("Agent max_iterations must be >= 1")
            
        if self.langraph.agent_system.timeout_seconds < 5:
            errors.append("Agent timeout must be >= 5 seconds")
            
        if not (0.0 <= self.langraph.gemini_model.temperature <= 1.0):
            errors.append("Gemini temperature must be between 0.0 and 1.0")
            
        return errors


# Global configuration instance
config = IntegratedConfig()
