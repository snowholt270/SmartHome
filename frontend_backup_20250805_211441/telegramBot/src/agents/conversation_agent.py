"""
ConversationAgent using LangGraph for intelligent conversation management and agent routing
"""

import asyncio
from typing import Dict, Any, TypedDict, Optional, List, Annotated, Union
from datetime import datetime

import structlog
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

from src.agents.base_agent import BasePropertyAgent, AgentError
from src.agents.schemas.conversation_schemas import (
    ConversationAgentState, ConversationRequest, ConversationResponse,
    IntentClassification, ConversationContext, UserIntent, ConversationMode,
    UserOnboardingState, HelpContext, CONVERSATION_TEMPLATES
)
from src.agents.tools.conversation_tools import (
    classify_intent_tool, generate_response_tool, route_to_agent_tool,
    maintain_context_tool, create_onboarding_response, get_help_content
)
from src.utils.session_manager import SessionManager, ConversationState
from src.models.property import BotUserState

logger = structlog.get_logger(__name__)


class ConversationAgent(BasePropertyAgent):
    """
    LangGraph-based agent for conversation management and intent routing
    Handles general chat, intent classification, and routing to specialist agents
    """
    
    def __init__(
        self,
        session_manager: SessionManager,
        gemini_model: ChatGoogleGenerativeAI,
        enable_onboarding: bool = True,
        max_context_history: int = 10
    ):
        """
        Initialize ConversationAgent
        
        Args:
            session_manager: SessionManager for user state management
            gemini_model: Configured Gemini AI model
            enable_onboarding: Whether to enable user onboarding flow
            max_context_history: Maximum conversation history to maintain
        """
        super().__init__()
        self.session_manager = session_manager
        self.gemini_model = gemini_model
        self.enable_onboarding = enable_onboarding
        self.max_context_history = max_context_history
        
        # Build LangGraph workflow
        self.workflow = self._build_conversation_workflow()
        
        logger.info("ConversationAgent initialized", 
                   onboarding=enable_onboarding, 
                   max_context=max_context_history)
    
    def _build_conversation_workflow(self) -> StateGraph:
        """Build the LangGraph conversation workflow"""
        
        # Define workflow graph
        workflow = StateGraph(ConversationAgentState)
        
        # Add workflow nodes
        workflow.add_node("load_user_context", self._load_user_context)
        workflow.add_node("classify_intent", self._classify_intent)
        workflow.add_node("check_onboarding", self._check_onboarding)
        workflow.add_node("handle_onboarding", self._handle_onboarding)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("determine_routing", self._determine_routing)
        workflow.add_node("update_context", self._update_context)
        workflow.add_node("save_session", self._save_session)
        
        # Define workflow edges and conditional routing
        workflow.add_edge(START, "load_user_context")
        workflow.add_edge("load_user_context", "classify_intent")
        workflow.add_edge("classify_intent", "check_onboarding")
        
        # Conditional: Check if user needs onboarding
        workflow.add_conditional_edges(
            "check_onboarding",
            self._should_handle_onboarding,
            {
                "onboarding": "handle_onboarding",
                "normal_flow": "generate_response"
            }
        )
        
        workflow.add_edge("handle_onboarding", "update_context")
        workflow.add_edge("generate_response", "determine_routing")
        
        # Conditional: Check if should route to specialist agent
        workflow.add_conditional_edges(
            "determine_routing",
            self._should_route_to_agent,
            {
                "route": "update_context",
                "no_route": "update_context"
            }
        )
        
        workflow.add_edge("update_context", "save_session")
        workflow.add_edge("save_session", END)
        
        return workflow.compile()
    
    async def process_conversation(
        self,
        request: ConversationRequest
    ) -> ConversationResponse:
        """
        Process conversation request through LangGraph workflow
        
        Args:
            request: ConversationRequest with user message and context
            
        Returns:
            ConversationResponse with generated reply and routing information
        """
        try:
            logger.info("Processing conversation", 
                       user_id=request.user_id, 
                       message=request.message[:100])
            
            # Initialize state
            initial_state = ConversationAgentState(
                user_id=request.user_id,
                chat_id=request.chat_id,
                current_message=request.message,
                conversation_mode=request.conversation_mode or ConversationMode.ACTIVE_CHAT,
                context=request.context_override or {}
            )
            
            # Execute workflow
            result = await self.workflow.ainvoke(initial_state)
            
            # Extract response from final state
            response = ConversationResponse(
                success=True,
                response_message=result["response_message"],
                intent_classification=result["intent_classification"],
                conversation_context=result["conversation_context"],
                suggestions=result["response_suggestions"],
                should_route=result["should_route_to_agent"],
                target_agent=result["target_agent_type"],
                routing_data=result["routing_context"],
                response_type=result.get("response_type", "general"),
                requires_followup=result.get("requires_followup", False),
                workflow_metadata=result.get("workflow_metadata", {})
            )
            
            logger.info("Conversation processed successfully", 
                       intent=response.intent_classification.intent.value if response.intent_classification else "unknown",
                       should_route=response.should_route)
            
            return response
            
        except Exception as e:
            logger.error("Error processing conversation", error=str(e))
            return ConversationResponse(
                success=False,
                response_message=CONVERSATION_TEMPLATES["error"]["technical"],
                error_message=str(e),
                suggestions=["Try again", "Contact support"]
            )
    
    async def _load_user_context(self, state: ConversationAgentState) -> ConversationAgentState:
        """Load user session and conversation context"""
        try:
            # Get user session
            session = await self.session_manager.get_session(state.user_id)
            
            # Convert session data to dict for integration
            state.user_session_data = {
                "user_id": session.user_id,
                "username": session.username,
                "first_name": session.first_name,
                "state": session.state.value,
                "current_search": session.current_search,
                "search_history": session.search_history,
                "interested_properties": session.interested_properties,
                "preferences": session.preferences,
                "created_at": session.created_at,
                "last_activity": session.last_activity
            }
            
            # Initialize conversation context from session
            context = ConversationContext()
            
            # Load recent topics from search history
            for search_entry in session.search_history[:3]:
                if 'filters' in search_entry:
                    context.add_topic("search")
            
            # Load mentioned properties from interested list
            for prop_id in session.interested_properties[-5:]:
                context.mention_property(prop_id)
            
            # Set conversation focus based on current session state
            if session.state == ConversationState.SEARCHING:
                context.current_focus = "search"
            elif session.state == ConversationState.VIEWING_DETAILS:
                context.current_focus = "property_details"
            
            state.conversation_context = context
            state.current_step = "context_loaded"
            
            logger.debug("User context loaded", user_id=state.user_id, session_state=session.state.value)
            
        except Exception as e:
            logger.error("Error loading user context", error=str(e))
            # Initialize with minimal context
            state.conversation_context = ConversationContext()
            state.user_session_data = {"user_id": state.user_id}
        
        return state
    
    async def _classify_intent(self, state: ConversationAgentState) -> ConversationAgentState:
        """Classify user intent from message"""
        try:
            intent_classification = await classify_intent_tool(
                message=state.current_message,
                gemini_model=self.gemini_model,
                conversation_context=state.conversation_context
            )
            
            state.intent_classification = intent_classification
            state.current_step = "intent_classified"
            
            # Add message to history
            state.add_message_to_history(state.current_message, "user")
            
            logger.debug("Intent classified", 
                        intent=intent_classification.intent.value,
                        confidence=intent_classification.confidence)
            
        except Exception as e:
            logger.error("Error classifying intent", error=str(e))
            # Fallback intent
            state.intent_classification = IntentClassification(
                intent=UserIntent.OTHER,
                confidence=0.1,
                entities={},
                reasoning=f"Error in classification: {str(e)}"
            )
        
        return state
    
    async def _check_onboarding(self, state: ConversationAgentState) -> ConversationAgentState:
        """Check if user needs onboarding"""
        try:
            if not self.enable_onboarding:
                state.current_step = "onboarding_skipped"
                return state
            
            session_data = state.user_session_data or {}
            
            # Check if user is new (created recently or no search history)
            is_new_user = (
                not session_data.get('search_history') and
                not session_data.get('preferences') and
                state.intent_classification.intent == UserIntent.GREETING
            )
            
            # Check if user seems confused or needs help
            needs_onboarding = (
                is_new_user or
                state.intent_classification.intent == UserIntent.HELP or
                state.intent_classification.confidence < 0.3
            )
            
            state.context["needs_onboarding"] = needs_onboarding
            state.context["is_new_user"] = is_new_user
            state.current_step = "onboarding_checked"
            
            logger.debug("Onboarding check", needs_onboarding=needs_onboarding, is_new_user=is_new_user)
            
        except Exception as e:
            logger.error("Error checking onboarding", error=str(e))
            state.context["needs_onboarding"] = False
        
        return state
    
    def _should_handle_onboarding(self, state: ConversationAgentState) -> str:
        """Determine if should handle onboarding"""
        if state.context.get("needs_onboarding", False):
            return "onboarding"
        return "normal_flow"
    
    async def _handle_onboarding(self, state: ConversationAgentState) -> ConversationAgentState:
        """Handle user onboarding flow"""
        try:
            is_new_user = state.context.get("is_new_user", False)
            intent = state.intent_classification.intent
            
            if is_new_user and intent == UserIntent.GREETING:
                # Welcome new user
                response_message = create_onboarding_response("welcome")
                suggestions = ["Search for properties", "Tell me your preferences", "Get help"]
                state.conversation_mode = ConversationMode.ONBOARDING
                
            elif intent == UserIntent.HELP:
                # Provide comprehensive help
                help_content = get_help_content("general")
                response_message = help_content["content"]
                suggestions = help_content["commands"]
                state.conversation_mode = ConversationMode.HELP_SESSION
                
            else:
                # General guidance for confused users
                response_message = ("I'm here to help you find properties! "
                                  "You can ask me to search for specific properties, "
                                  "get recommendations, or ask questions about real estate.")
                suggestions = ["Search for properties", "Get recommendations", "Ask for help"]
            
            state.response_message = response_message
            state.response_suggestions = suggestions
            state.current_step = "onboarding_handled"
            
            # Skip normal response generation
            state.context["skip_normal_response"] = True
            
            logger.debug("Onboarding handled", mode=state.conversation_mode.value)
            
        except Exception as e:
            logger.error("Error handling onboarding", error=str(e))
            state.response_message = CONVERSATION_TEMPLATES["greeting"]["new_user"]
            state.response_suggestions = ["Try again", "Get help"]
        
        return state
    
    async def _generate_response(self, state: ConversationAgentState) -> ConversationAgentState:
        """Generate response based on intent and context"""
        try:
            # Skip if onboarding already handled response
            if state.context.get("skip_normal_response", False):
                state.current_step = "response_skipped"
                return state
            
            response_data = await generate_response_tool(
                intent_classification=state.intent_classification,
                conversation_context=state.conversation_context,
                user_session_data=state.user_session_data,
                gemini_model=self.gemini_model
            )
            
            state.response_message = response_data.response_message
            state.response_suggestions = response_data.suggestions
            state.context["response_type"] = response_data.response_type
            state.context["requires_followup"] = response_data.requires_followup
            state.current_step = "response_generated"
            
            # Add bot response to history
            state.add_message_to_history(state.response_message, "bot")
            
            logger.debug("Response generated", 
                        response_type=response_data.response_type,
                        requires_followup=response_data.requires_followup)
            
        except Exception as e:
            logger.error("Error generating response", error=str(e))
            state.response_message = CONVERSATION_TEMPLATES["error"]["technical"]
            state.response_suggestions = ["Try again", "Contact support"]
        
        return state
    
    async def _determine_routing(self, state: ConversationAgentState) -> ConversationAgentState:
        """Determine if should route to specialist agent"""
        try:
            if not state.intent_classification.should_route:
                state.should_route_to_agent = False
                state.current_step = "routing_not_needed"
                return state
            
            routing_decision = await route_to_agent_tool(
                intent_classification=state.intent_classification,
                conversation_context=state.conversation_context,
                user_session_data=state.user_session_data
            )
            
            state.should_route_to_agent = routing_decision["should_route"]
            state.target_agent_type = routing_decision["target_agent"]
            state.routing_context = routing_decision["routing_context"]
            state.current_step = "routing_determined"
            
            logger.debug("Routing determined", 
                        should_route=state.should_route_to_agent,
                        target_agent=state.target_agent_type)
            
        except Exception as e:
            logger.error("Error determining routing", error=str(e))
            state.should_route_to_agent = False
            state.routing_context = {"error": str(e)}
        
        return state
    
    def _should_route_to_agent(self, state: ConversationAgentState) -> str:
        """Determine if should route to specialist agent"""
        if state.should_route_to_agent:
            return "route"
        return "no_route"
    
    async def _update_context(self, state: ConversationAgentState) -> ConversationAgentState:
        """Update conversation context with new information"""
        try:
            updated_context = await maintain_context_tool(
                current_context=state.conversation_context,
                new_message=state.current_message,
                intent_classification=state.intent_classification,
                session_data=state.user_session_data
            )
            
            state.conversation_context = updated_context
            state.current_step = "context_updated"
            
            # Update workflow metadata
            state.context["workflow_metadata"] = {
                "intent": state.intent_classification.intent.value,
                "confidence": state.intent_classification.confidence,
                "conversation_mode": state.conversation_mode.value,
                "routing_performed": state.should_route_to_agent,
                "target_agent": state.target_agent_type,
                "conversation_flow_length": len(state.conversation_context.conversation_flow)
            }
            
            logger.debug("Context updated", 
                        focus=updated_context.current_focus,
                        topics=len(updated_context.last_topics))
            
        except Exception as e:
            logger.error("Error updating context", error=str(e))
        
        return state
    
    async def _save_session(self, state: ConversationAgentState) -> ConversationAgentState:
        """Save updated session data"""
        try:
            # Update session state based on conversation outcome
            if state.intent_classification.intent == UserIntent.SEARCH:
                await self.session_manager.update_session_state(state.user_id, ConversationState.SEARCHING)
            elif state.intent_classification.intent == UserIntent.HELP:
                await self.session_manager.update_session_state(state.user_id, ConversationState.ASKING_AI)
            else:
                await self.session_manager.update_session_state(state.user_id, ConversationState.IDLE)
            
            # Update preferences if mentioned in conversation
            if state.conversation_context.user_preferences_mentioned:
                await self.session_manager.update_preferences(
                    state.user_id, 
                    state.conversation_context.user_preferences_mentioned
                )
            
            state.current_step = "session_saved"
            
            logger.debug("Session saved", user_id=state.user_id)
            
        except Exception as e:
            logger.error("Error saving session", error=str(e))
        
        return state
    
    async def get_conversation_history(
        self, 
        user_id: int, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get conversation history for user"""
        try:
            session = await self.session_manager.get_session(user_id)
            return session.search_history[:limit]
        except Exception as e:
            logger.error("Error getting conversation history", error=str(e))
            return []
    
    async def reset_conversation(self, user_id: int) -> bool:
        """Reset conversation state for user"""
        try:
            await self.session_manager.reset_conversation_state(user_id)
            logger.info("Conversation reset", user_id=user_id)
            return True
        except Exception as e:
            logger.error("Error resetting conversation", error=str(e))
            return False
    
    async def get_conversation_stats(self) -> Dict[str, Any]:
        """Get conversation statistics"""
        try:
            session_stats = await self.session_manager.get_session_stats()
            
            stats = {
                "active_conversations": session_stats["total_sessions"],
                "conversation_states": session_stats["active_states"],
                "avg_session_age_hours": session_stats["avg_session_age_hours"],
                "avg_interactions_per_user": session_stats["avg_searches_per_user"],
                "agent_info": {
                    "name": "ConversationAgent",
                    "version": "1.0.0",
                    "capabilities": [
                        "intent_classification",
                        "context_management", 
                        "agent_routing",
                        "user_onboarding",
                        "help_assistance"
                    ]
                }
            }
            
            return stats
            
        except Exception as e:
            logger.error("Error getting conversation stats", error=str(e))
            return {"error": str(e)}
