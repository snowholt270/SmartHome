"""
Conversation-specific data models and schemas for ConversationAgent
Provides data validation and state management for conversation workflows
"""

from typing import Dict, Any, Optional, List, Union
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from enum import Enum

from src.agents.base_agent import BaseAgentState
from src.models.property import BotUserState


class UserIntent(str, Enum):
    """User intent categories for conversation routing"""
    GREETING = "greeting"
    SEARCH = "search"
    RECOMMENDATION = "recommendation"
    HELP = "help"
    CONTACT = "contact"
    GENERAL_QUESTION = "general_question"
    PROPERTY_INQUIRY = "property_inquiry"
    PREFERENCE_UPDATE = "preference_update"
    OTHER = "other"


class ConversationMode(str, Enum):
    """Conversation interaction modes"""
    ONBOARDING = "onboarding"
    ACTIVE_CHAT = "active_chat"
    AGENT_ROUTING = "agent_routing"
    HELP_SESSION = "help_session"
    IDLE = "idle"


class IntentClassification(BaseModel):
    """Classified user intent with confidence and extracted entities"""
    intent: UserIntent = Field(..., description="Classified user intent")
    confidence: float = Field(..., description="Classification confidence (0.0-1.0)")
    entities: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities from message")
    reasoning: str = Field(default="", description="AI reasoning for classification")
    should_route: bool = Field(default=False, description="Whether to route to specialist agent")
    target_agent: Optional[str] = Field(default=None, description="Target agent for routing")
    
    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        return v


class ConversationContext(BaseModel):
    """Context information for conversation continuity"""
    last_topics: List[str] = Field(default_factory=list, description="Recent conversation topics")
    current_focus: Optional[str] = Field(default=None, description="Current conversation focus")
    mentioned_properties: List[int] = Field(default_factory=list, description="Recently mentioned property IDs")
    user_preferences_mentioned: Dict[str, Any] = Field(default_factory=dict, description="Preferences mentioned in conversation")
    conversation_flow: List[str] = Field(default_factory=list, description="Conversation flow history")
    last_agent_used: Optional[str] = Field(default=None, description="Last specialized agent used")
    requires_followup: bool = Field(default=False, description="Whether conversation requires follow-up")
    
    def add_topic(self, topic: str, max_topics: int = 5) -> None:
        """Add topic to conversation context"""
        if topic and topic not in self.last_topics:
            self.last_topics.insert(0, topic)
            self.last_topics = self.last_topics[:max_topics]
    
    def add_flow_step(self, step: str, max_steps: int = 10) -> None:
        """Add step to conversation flow"""
        if step:
            self.conversation_flow.append(step)
            self.conversation_flow = self.conversation_flow[-max_steps:]
    
    def mention_property(self, property_id: int, max_mentioned: int = 5) -> None:
        """Add property to mentioned list"""
        if property_id not in self.mentioned_properties:
            self.mentioned_properties.insert(0, property_id)
            self.mentioned_properties = self.mentioned_properties[:max_mentioned]


class ConversationAgentState(BaseAgentState):
    """
    State model for ConversationAgent
    Extends BaseAgentState with conversation-specific information
    """
    # Message and intent processing
    current_message: str = Field(default="", description="Current user message")
    intent_classification: Optional[IntentClassification] = Field(default=None, description="Classified intent")
    
    # Conversation context and history
    conversation_context: ConversationContext = Field(default_factory=ConversationContext, description="Conversation context")
    conversation_mode: ConversationMode = Field(default=ConversationMode.IDLE, description="Current conversation mode")
    message_history: List[Dict[str, Any]] = Field(default_factory=list, description="Recent message history")
    
    # Response generation
    response_message: str = Field(default="", description="Generated response message")
    response_suggestions: List[str] = Field(default_factory=list, description="Response suggestions for user")
    
    # Agent routing
    should_route_to_agent: bool = Field(default=False, description="Whether to route to specialist agent")
    target_agent_type: Optional[str] = Field(default=None, description="Target agent type for routing")
    routing_context: Dict[str, Any] = Field(default_factory=dict, description="Context for agent routing")
    
    # User state integration
    user_session_data: Optional[Dict[str, Any]] = Field(default=None, description="Integration with existing session")
    
    def add_message_to_history(self, message: str, message_type: str, max_history: int = 10) -> None:
        """Add message to conversation history"""
        message_entry = {
            "message": message,
            "type": message_type,  # "user" or "bot"
            "timestamp": datetime.now().isoformat(),
            "intent": self.intent_classification.intent.value if self.intent_classification else None
        }
        self.message_history.append(message_entry)
        self.message_history = self.message_history[-max_history:]
    
    def update_conversation_context(self, new_context: Dict[str, Any]) -> None:
        """Update conversation context with new information"""
        for key, value in new_context.items():
            if hasattr(self.conversation_context, key):
                setattr(self.conversation_context, key, value)


class ConversationRequest(BaseModel):
    """Request model for conversation operations"""
    message: str = Field(..., description="User message to process")
    user_id: int = Field(..., description="User ID from Telegram")
    chat_id: int = Field(..., description="Chat ID from Telegram")
    conversation_mode: Optional[ConversationMode] = Field(default=None, description="Override conversation mode")
    context_override: Optional[Dict[str, Any]] = Field(default=None, description="Context override for testing")
    
    @field_validator("message")
    @classmethod
    def validate_message(cls, v):
        if not v or not v.strip():
            raise ValueError("Message cannot be empty")
        return v.strip()


class ConversationResponse(BaseModel):
    """Response model for conversation operations"""
    success: bool = Field(..., description="Whether conversation processing was successful")
    response_message: str = Field(..., description="Generated response message")
    intent_classification: Optional[IntentClassification] = Field(default=None, description="Classified intent")
    conversation_context: Optional[ConversationContext] = Field(default=None, description="Updated conversation context")
    suggestions: List[str] = Field(default_factory=list, description="Suggested responses or actions")
    
    # Agent routing information
    should_route: bool = Field(default=False, description="Whether to route to specialist agent")
    target_agent: Optional[str] = Field(default=None, description="Target agent for routing")
    routing_data: Optional[Dict[str, Any]] = Field(default=None, description="Data for agent routing")
    
    # Response metadata
    response_type: str = Field(default="general", description="Type of response (greeting, help, routing, etc.)")
    requires_followup: bool = Field(default=False, description="Whether response requires follow-up")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    workflow_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Workflow execution metadata")


class UserOnboardingState(BaseModel):
    """State model for user onboarding process"""
    is_new_user: bool = Field(default=True, description="Whether user is new to the system")
    onboarding_step: str = Field(default="welcome", description="Current onboarding step")
    has_set_preferences: bool = Field(default=False, description="Whether user has set preferences")
    has_completed_tutorial: bool = Field(default=False, description="Whether user completed tutorial")
    preferences_collected: Dict[str, Any] = Field(default_factory=dict, description="Preferences collected during onboarding")
    
    def mark_step_completed(self, step: str) -> None:
        """Mark onboarding step as completed"""
        if step == "preferences":
            self.has_set_preferences = True
        elif step == "tutorial":
            self.has_completed_tutorial = True
        
        # Update onboarding step
        if step == "welcome":
            self.onboarding_step = "preferences"
        elif step == "preferences":
            self.onboarding_step = "tutorial"
        elif step == "tutorial":
            self.onboarding_step = "completed"
    
    def is_onboarding_complete(self) -> bool:
        """Check if onboarding is complete"""
        return self.onboarding_step == "completed" and self.has_set_preferences


class HelpContext(BaseModel):
    """Context for help and support interactions"""
    help_category: str = Field(default="general", description="Category of help requested")
    available_commands: List[str] = Field(default_factory=list, description="Available bot commands")
    user_confusion_topics: List[str] = Field(default_factory=list, description="Topics user seems confused about")
    help_session_active: bool = Field(default=False, description="Whether help session is active")
    
    def add_confusion_topic(self, topic: str, max_topics: int = 3) -> None:
        """Add topic user seems confused about"""
        if topic and topic not in self.user_confusion_topics:
            self.user_confusion_topics.insert(0, topic)
            self.user_confusion_topics = self.user_confusion_topics[:max_topics]


# Response templates for common conversation scenarios
CONVERSATION_TEMPLATES = {
    "greeting": {
        "new_user": "Hi there! 👋 Welcome to SmartHome Property Bot! I'm here to help you find your perfect property. Let me show you what I can do!",
        "returning_user": "Welcome back! 🏠 How can I help you with your property search today?",
        "casual": "Hey! What can I do for you today?"
    },
    "help": {
        "general": "I can help you search for properties, get recommendations, and answer questions about real estate! Try asking me something like 'Find 3 bedroom houses under $500k' or 'Help me find properties in Miami'.",
        "search": "To search for properties, you can tell me things like:\n• 'Find houses under $400k'\n• '3 bedroom apartments in downtown'\n• 'Properties with a pool'\n\nJust describe what you're looking for in natural language!",
        "commands": "Here are some things you can do:\n• Search for properties by describing what you want\n• Get personalized recommendations\n• Ask questions about properties\n• Save properties you're interested in\n\nJust type naturally - I understand conversational language!"
    },
    "error": {
        "understanding": "I'm not quite sure what you're looking for. Could you rephrase that? You can ask me to search for properties, get recommendations, or help with general questions.",
        "technical": "I'm having some technical difficulties right now. Please try again in a moment.",
        "no_results": "I couldn't find what you're looking for, but I can help you refine your search or suggest alternatives."
    },
    "routing": {
        "to_search": "I'll help you search for properties! Let me process your request...",
        "to_recommendation": "Let me get some personalized recommendations for you based on your preferences...",
        "to_help": "I'll provide you with detailed help information..."
    }
}
