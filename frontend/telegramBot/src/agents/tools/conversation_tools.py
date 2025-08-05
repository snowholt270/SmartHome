"""
Conversation-related tools and functions for ConversationAgent
Provides LangGraph-compatible tools for intent classification, context management, and agent routing
"""

import re
from typing import Dict, Any, Optional, List, Union
import structlog
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage

from src.agents.schemas.conversation_schemas import (
    ConversationRequest, ConversationResponse, IntentClassification, 
    ConversationContext, UserIntent, ConversationMode, UserOnboardingState,
    HelpContext, CONVERSATION_TEMPLATES
)
from src.utils.session_manager import SessionManager, ConversationState
from src.models.property import BotUserState

logger = structlog.get_logger(__name__)


class ConversationToolsError(Exception):
    """Base exception for conversation tools errors"""
    pass


async def classify_intent_tool(
    message: str,
    gemini_model: Any,
    conversation_context: Optional[ConversationContext] = None
) -> IntentClassification:
    """
    LangGraph tool for classifying user intent from message
    
    Args:
        message: User message to classify
        gemini_model: Configured Gemini AI model
        conversation_context: Optional conversation context for better classification
        
    Returns:
        IntentClassification with intent, confidence, and routing information
    """
    try:
        logger.info("Classifying user intent", message=message[:100])
        
        # Basic keyword-based classification with patterns
        intent_patterns = {
            UserIntent.GREETING: [
                r'\b(hi|hello|hey|good morning|good afternoon|good evening|start|begin)\b',
                r'^(hi|hello|hey)[\s\!\.]*$',
                r'\b(how are you|what\'s up|greetings)\b'
            ],
            UserIntent.SEARCH: [
                r'\b(find|search|look for|show me|i want|need|looking for)\b.*\b(house|apartment|property|home|condo|townhouse)\b',
                r'\b(bedroom|bathroom|price|under|over|near|in)\b',
                r'\$\d+|\d+\s*(bedroom|bathroom|bed|bath|br|ba)\b',
                r'\b(properties|listings|homes|houses|apartments)\b'
            ],
            UserIntent.RECOMMENDATION: [
                r'\b(recommend|suggest|advise|what do you think|best)\b',
                r'\b(similar|like|based on|preferences|personalized)\b',
                r'\b(what should|which|help me choose)\b'
            ],
            UserIntent.HELP: [
                r'\b(help|how|what can|commands|instructions|guide|tutorial)\b',
                r'\b(don\'t understand|confused|explain|how to)\b',
                r'^(help|\\?|commands)[\s\!\.]*$'
            ],
            UserIntent.CONTACT: [
                r'\b(contact|call|phone|email|agent|realtor|schedule|appointment|viewing)\b',
                r'\b(speak to|talk to|meet with|connect with)\b'
            ],
            UserIntent.PROPERTY_INQUIRY: [
                r'\b(details|more info|tell me about|property id|listing)\b',
                r'\b(interested|like this|favorite|save|bookmark)\b'
            ],
            UserIntent.PREFERENCE_UPDATE: [
                r'\b(prefer|preference|budget|location|want|need|require)\b.*\b(set|update|change|modify)\b',
                r'\b(i like|i need|my budget|looking for)\b'
            ]
        }
        
        # Calculate confidence scores for each intent
        intent_scores = {}
        message_lower = message.lower()
        
        for intent, patterns in intent_patterns.items():
            score = 0.0
            for pattern in patterns:
                matches = len(re.findall(pattern, message_lower))
                score += matches * 0.3  # Each match adds 30% confidence
            
            # Normalize score and add contextual bonuses
            base_score = min(score, 1.0)
            
            # Context-based adjustments
            if conversation_context:
                # If last topics relate to this intent, boost confidence
                if intent.value in conversation_context.last_topics:
                    base_score += 0.2
                
                # If conversation flow suggests this intent
                if conversation_context.conversation_flow:
                    last_flow = conversation_context.conversation_flow[-1]
                    if intent.value in last_flow:
                        base_score += 0.15
            
            intent_scores[intent] = min(base_score, 1.0)
        
        # Find best intent
        if not intent_scores or max(intent_scores.values()) < 0.1:
            # Fallback to AI classification for ambiguous cases
            return await _ai_classify_intent(message, gemini_model, conversation_context)
        
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = intent_scores[best_intent]
        
        # Extract entities based on intent
        entities = _extract_entities_by_intent(message, best_intent)
        
        # Determine routing requirements
        should_route = best_intent in [UserIntent.SEARCH, UserIntent.RECOMMENDATION]
        target_agent = None
        if should_route:
            target_agent = "search_agent" if best_intent == UserIntent.SEARCH else "recommendation_agent"
        
        return IntentClassification(
            intent=best_intent,
            confidence=confidence,
            entities=entities,
            reasoning=f"Pattern-based classification with {confidence:.2f} confidence",
            should_route=should_route,
            target_agent=target_agent
        )
        
    except Exception as e:
        logger.error("Error classifying intent", error=str(e))
        # Return default classification
        return IntentClassification(
            intent=UserIntent.OTHER,
            confidence=0.1,
            entities={},
            reasoning=f"Error in classification: {str(e)}",
            should_route=False
        )


async def _ai_classify_intent(
    message: str,
    gemini_model: Any,
    conversation_context: Optional[ConversationContext] = None
) -> IntentClassification:
    """Use AI for complex intent classification"""
    try:
        context_str = ""
        if conversation_context:
            context_str = f"\nConversation context: {conversation_context.last_topics[:3]}"
        
        prompt = f"""
        Classify the user intent for this real estate bot message: "{message}"
        {context_str}
        
        Available intents: greeting, search, recommendation, help, contact, general_question, property_inquiry, preference_update, other
        
        Respond with only: INTENT|CONFIDENCE|REASONING
        Example: search|0.85|User wants to find properties with specific criteria
        """
        
        response = await gemini_model.ainvoke([HumanMessage(content=prompt)])
        response_text = response.content.strip()
        
        parts = response_text.split('|')
        if len(parts) >= 3:
            intent_str = parts[0].strip().lower()
            confidence = min(max(float(parts[1].strip()), 0.0), 1.0)
            reasoning = parts[2].strip()
            
            # Map to UserIntent enum
            try:
                intent = UserIntent(intent_str)
            except ValueError:
                intent = UserIntent.OTHER
            
            # Determine routing
            should_route = intent in [UserIntent.SEARCH, UserIntent.RECOMMENDATION]
            target_agent = None
            if should_route:
                target_agent = "search_agent" if intent == UserIntent.SEARCH else "recommendation_agent"
            
            return IntentClassification(
                intent=intent,
                confidence=confidence,
                entities=_extract_entities_by_intent(message, intent),
                reasoning=f"AI classification: {reasoning}",
                should_route=should_route,
                target_agent=target_agent
            )
    
    except Exception as e:
        logger.error("AI intent classification failed", error=str(e))
    
    # Final fallback
    return IntentClassification(
        intent=UserIntent.OTHER,
        confidence=0.1,
        entities={},
        reasoning="Fallback classification due to AI error",
        should_route=False
    )


def _extract_entities_by_intent(message: str, intent: UserIntent) -> Dict[str, Any]:
    """Extract relevant entities based on classified intent"""
    entities = {}
    message_lower = message.lower()
    
    if intent == UserIntent.SEARCH:
        # Extract search-related entities
        # Price patterns
        price_matches = re.findall(r'\$[\d,]+|\d+k?\s*(?:dollars?)?', message_lower)
        if price_matches:
            entities['price_mentions'] = price_matches
        
        # Bedroom/bathroom patterns
        bedroom_matches = re.findall(r'(\d+)\s*(?:bedroom|bed|br|bd)', message_lower)
        if bedroom_matches:
            entities['bedrooms'] = [int(match) for match in bedroom_matches]
        
        bathroom_matches = re.findall(r'(\d+)\s*(?:bathroom|bath|ba)', message_lower)
        if bathroom_matches:
            entities['bathrooms'] = [int(match) for match in bathroom_matches]
        
        # Property type patterns
        property_types = ['house', 'apartment', 'condo', 'townhouse', 'villa', 'studio']
        found_types = [ptype for ptype in property_types if ptype in message_lower]
        if found_types:
            entities['property_types'] = found_types
        
        # Location patterns (basic city/area detection)
        location_patterns = r'\b(?:in|near|around)\s+([A-Za-z\s]+?)(?:\s|$|,|\.|!)'
        location_matches = re.findall(location_patterns, message)
        if location_matches:
            entities['locations'] = [loc.strip() for loc in location_matches if len(loc.strip()) > 2]
    
    elif intent == UserIntent.PREFERENCE_UPDATE:
        # Extract preference-related entities
        budget_matches = re.findall(r'budget.*?\$?([\d,]+)', message_lower)
        if budget_matches:
            entities['budget'] = budget_matches[0].replace(',', '')
        
        # Lifestyle preferences
        lifestyle_keywords = ['family', 'quiet', 'urban', 'suburban', 'downtown', 'waterfront', 'golf', 'school']
        found_lifestyle = [kw for kw in lifestyle_keywords if kw in message_lower]
        if found_lifestyle:
            entities['lifestyle_preferences'] = found_lifestyle
    
    elif intent == UserIntent.PROPERTY_INQUIRY:
        # Extract property ID if mentioned
        property_id_matches = re.findall(r'(?:property|id|listing)\s*#?(\d+)', message_lower)
        if property_id_matches:
            entities['property_id'] = int(property_id_matches[0])
    
    return entities


async def generate_response_tool(
    intent_classification: IntentClassification,
    conversation_context: ConversationContext,
    user_session_data: Optional[Dict[str, Any]] = None,
    gemini_model: Any = None
) -> ConversationResponse:
    """
    Generate context-aware response based on intent and conversation state
    
    Args:
        intent_classification: Classified user intent
        conversation_context: Current conversation context
        user_session_data: Optional user session data
        gemini_model: Optional Gemini model for AI-generated responses
        
    Returns:
        ConversationResponse with generated message and metadata
    """
    try:
        logger.info("Generating response", intent=intent_classification.intent.value)
        
        intent = intent_classification.intent
        confidence = intent_classification.confidence
        
        # Determine if this is a new user
        is_new_user = user_session_data is None or user_session_data.get('created_at') == user_session_data.get('updated_at')
        
        # Generate response based on intent
        if intent == UserIntent.GREETING:
            response_message = _generate_greeting_response(is_new_user, conversation_context)
            response_type = "greeting"
            suggestions = ["Search for properties", "Get recommendations", "Learn how to use the bot"]
            
        elif intent == UserIntent.HELP:
            response_message = _generate_help_response(intent_classification.entities, conversation_context)
            response_type = "help"
            suggestions = ["Try a property search", "Ask for recommendations", "Contact an agent"]
            
        elif intent == UserIntent.SEARCH:
            response_message = CONVERSATION_TEMPLATES["routing"]["to_search"]
            response_type = "routing"
            suggestions = []
            
        elif intent == UserIntent.RECOMMENDATION:
            response_message = CONVERSATION_TEMPLATES["routing"]["to_recommendation"]
            response_type = "routing"
            suggestions = []
            
        elif intent == UserIntent.CONTACT:
            response_message = _generate_contact_response(conversation_context)
            response_type = "contact"
            suggestions = ["Search for properties first", "Get property details", "Save interesting properties"]
            
        elif intent == UserIntent.GENERAL_QUESTION:
            # Use AI for general questions if available
            if gemini_model and confidence > 0.6:
                response_message = await _generate_ai_response(intent_classification, conversation_context, gemini_model)
            else:
                response_message = "I'm here to help you with property searches and real estate questions. What would you like to know about properties?"
            response_type = "general"
            suggestions = ["Search for properties", "Get recommendations", "Ask about specific features"]
            
        else:
            response_message = CONVERSATION_TEMPLATES["error"]["understanding"]
            response_type = "error"
            suggestions = ["Search for properties", "Get help", "Try rephrasing your question"]
        
        # Update conversation context
        conversation_context.add_flow_step(f"responded_to_{intent.value}")
        conversation_context.add_topic(intent.value)
        if intent_classification.should_route:
            conversation_context.last_agent_used = intent_classification.target_agent
        
        return ConversationResponse(
            success=True,
            response_message=response_message,
            intent_classification=intent_classification,
            conversation_context=conversation_context,
            suggestions=suggestions,
            should_route=intent_classification.should_route,
            target_agent=intent_classification.target_agent,
            routing_data=intent_classification.entities if intent_classification.should_route else None,
            response_type=response_type,
            requires_followup=intent in [UserIntent.SEARCH, UserIntent.RECOMMENDATION],
            workflow_metadata={
                "intent_confidence": confidence,
                "response_generation_method": "template" if not gemini_model or confidence <= 0.6 else "ai",
                "new_user": is_new_user
            }
        )
        
    except Exception as e:
        logger.error("Error generating response", error=str(e))
        return ConversationResponse(
            success=False,
            response_message=CONVERSATION_TEMPLATES["error"]["technical"],
            error_message=str(e),
            suggestions=["Try again", "Contact support"],
            workflow_metadata={"error": str(e)}
        )


def _generate_greeting_response(is_new_user: bool, context: ConversationContext) -> str:
    """Generate appropriate greeting response"""
    if is_new_user:
        return CONVERSATION_TEMPLATES["greeting"]["new_user"]
    elif context.last_agent_used:
        return f"{CONVERSATION_TEMPLATES['greeting']['returning_user']} I see you were last working with property {context.last_agent_used.replace('_', ' ')}."
    else:
        return CONVERSATION_TEMPLATES["greeting"]["returning_user"]


def _generate_help_response(entities: Dict[str, Any], context: ConversationContext) -> str:
    """Generate context-aware help response"""
    # Check if user is asking about specific functionality
    if any(word in str(entities) for word in ['search', 'find', 'property']):
        return CONVERSATION_TEMPLATES["help"]["search"]
    elif any(word in str(entities) for word in ['command', 'what can', 'how to']):
        return CONVERSATION_TEMPLATES["help"]["commands"]
    else:
        return CONVERSATION_TEMPLATES["help"]["general"]


def _generate_contact_response(context: ConversationContext) -> str:
    """Generate contact/agent response"""
    if context.mentioned_properties:
        property_id = context.mentioned_properties[0]
        return f"I can help you get in touch with an agent about property #{property_id}. Would you like me to provide contact information or schedule a viewing?"
    else:
        return "To contact an agent, it's helpful to first find properties you're interested in. Would you like me to help you search for properties first?"


async def _generate_ai_response(
    intent_classification: IntentClassification,
    context: ConversationContext,
    gemini_model: Any
) -> str:
    """Generate AI-powered response for complex queries"""
    try:
        context_info = ""
        if context.last_topics:
            context_info = f"Recent topics: {', '.join(context.last_topics[:3])}"
        
        prompt = f"""
        You are a helpful real estate assistant. Respond to this user message in a friendly, professional way.
        
        User intent: {intent_classification.intent.value}
        Extracted info: {intent_classification.entities}
        {context_info}
        
        Keep your response concise (2-3 sentences max) and always offer to help with property searches.
        Don't make up specific property information or prices.
        """
        
        response = await gemini_model.ainvoke([HumanMessage(content=prompt)])
        return response.content.strip()
        
    except Exception as e:
        logger.error("AI response generation failed", error=str(e))
        return "I'm here to help you with your real estate needs. What would you like to know about properties?"


async def route_to_agent_tool(
    intent_classification: IntentClassification,
    conversation_context: ConversationContext,
    user_session_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Determine appropriate specialist agent for routing
    
    Args:
        intent_classification: Classified user intent
        conversation_context: Current conversation context
        user_session_data: User session information
        
    Returns:
        Routing decision with agent and context information
    """
    try:
        logger.info("Determining agent routing", intent=intent_classification.intent.value)
        
        routing_decision = {
            "should_route": False,
            "target_agent": None,
            "routing_context": {},
            "confidence": intent_classification.confidence
        }
        
        if not intent_classification.should_route:
            return routing_decision
        
        # Route based on intent
        if intent_classification.intent == UserIntent.SEARCH:
            routing_decision.update({
                "should_route": True,
                "target_agent": "search_agent",
                "routing_context": {
                    "search_entities": intent_classification.entities,
                    "conversation_history": conversation_context.conversation_flow[-3:],
                    "user_preferences": user_session_data.get('preferences', {}),
                    "last_search": user_session_data.get('current_search')
                }
            })
            
        elif intent_classification.intent == UserIntent.RECOMMENDATION:
            routing_decision.update({
                "should_route": True,
                "target_agent": "recommendation_agent",
                "routing_context": {
                    "user_preferences": user_session_data.get('preferences', {}),
                    "search_history": user_session_data.get('search_history', []),
                    "interested_properties": user_session_data.get('interested_properties', []),
                    "conversation_context": conversation_context.last_topics
                }
            })
        
        # Update conversation context with routing information
        if routing_decision["should_route"]:
            conversation_context.last_agent_used = routing_decision["target_agent"]
            conversation_context.add_flow_step(f"routed_to_{routing_decision['target_agent']}")
        
        return routing_decision
        
    except Exception as e:
        logger.error("Error in agent routing", error=str(e))
        return {
            "should_route": False,
            "target_agent": None,
            "routing_context": {},
            "error": str(e)
        }


async def maintain_context_tool(
    current_context: ConversationContext,
    new_message: str,
    intent_classification: IntentClassification,
    session_data: Optional[Dict[str, Any]] = None
) -> ConversationContext:
    """
    Update and maintain conversation context
    
    Args:
        current_context: Current conversation context
        new_message: New user message
        intent_classification: Classified intent
        session_data: Optional session data for context enhancement
        
    Returns:
        Updated ConversationContext
    """
    try:
        logger.debug("Maintaining conversation context")
        
        # Add new topic based on intent
        current_context.add_topic(intent_classification.intent.value)
        
        # Update conversation flow
        current_context.add_flow_step(f"processed_{intent_classification.intent.value}")
        
        # Update current focus based on intent
        if intent_classification.intent in [UserIntent.SEARCH, UserIntent.RECOMMENDATION]:
            current_context.current_focus = intent_classification.intent.value
        elif intent_classification.intent == UserIntent.HELP:
            current_context.current_focus = "help_session"
        
        # Extract and update mentioned properties from entities
        if 'property_id' in intent_classification.entities:
            current_context.mention_property(intent_classification.entities['property_id'])
        
        # Update preferences mentioned in conversation
        if intent_classification.intent == UserIntent.PREFERENCE_UPDATE:
            preference_entities = intent_classification.entities
            if 'budget' in preference_entities:
                current_context.user_preferences_mentioned['budget'] = preference_entities['budget']
            if 'lifestyle_preferences' in preference_entities:
                current_context.user_preferences_mentioned['lifestyle'] = preference_entities['lifestyle_preferences']
        
        # Set follow-up requirements
        current_context.requires_followup = intent_classification.intent in [
            UserIntent.SEARCH, UserIntent.RECOMMENDATION, UserIntent.PROPERTY_INQUIRY
        ]
        
        # Integrate with session data if available
        if session_data:
            # Update with recent search context
            if session_data.get('current_search'):
                current_context.current_focus = "search_context"
            
            # Update with interested properties
            if session_data.get('interested_properties'):
                for prop_id in session_data['interested_properties'][-3:]:  # Last 3 interested properties
                    current_context.mention_property(prop_id)
        
        return current_context
        
    except Exception as e:
        logger.error("Error maintaining conversation context", error=str(e))
        # Return original context if update fails
        return current_context


def create_onboarding_response(step: str, user_data: Optional[Dict[str, Any]] = None) -> str:
    """Create response for user onboarding flow"""
    responses = {
        "welcome": "Welcome to SmartHome! 🏠 I'm your personal property assistant. I can help you find properties, get recommendations, and answer real estate questions. What brings you here today?",
        "preferences": "Great! To provide better recommendations, could you tell me:\n• What's your budget range?\n• Preferred location or area?\n• How many bedrooms do you need?\n• Any specific features you're looking for?",
        "tutorial": "Perfect! Here's how to use me effectively:\n• Ask naturally: 'Find 3 bedroom houses under $500k'\n• Get recommendations: 'Suggest properties based on my preferences'\n• Ask questions: 'Tell me about this property'\n\nReady to start searching?",
        "completed": "You're all set! 🎉 Feel free to start searching for properties or ask me any questions. I'm here to help!"
    }
    
    return responses.get(step, responses["welcome"])


def get_help_content(category: str = "general") -> Dict[str, Any]:
    """Get structured help content for different categories"""
    help_content = {
        "general": {
            "title": "SmartHome Bot Help",
            "content": CONVERSATION_TEMPLATES["help"]["general"],
            "commands": [
                "Search for properties",
                "Get recommendations", 
                "Ask about specific properties",
                "Update your preferences",
                "Contact agents"
            ]
        },
        "search": {
            "title": "Property Search Help", 
            "content": CONVERSATION_TEMPLATES["help"]["search"],
            "examples": [
                "Find houses under $400k",
                "3 bedroom apartments in Miami",
                "Properties with pool and garage",
                "Condos near downtown"
            ]
        },
        "commands": {
            "title": "Available Commands",
            "content": CONVERSATION_TEMPLATES["help"]["commands"],
            "features": [
                "Natural language search",
                "Personalized recommendations",
                "Property details and photos", 
                "Agent contact information",
                "Save favorite properties"
            ]
        }
    }
    
    return help_content.get(category, help_content["general"])
