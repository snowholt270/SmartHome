"""
AI-Powered Input parsing node for the SmartHome AI Engine LangGraph workflow.

This module provides intelligent AI-powered parsing using OpenAI to understand
user intent, extract search parameters, and provide natural conversation flow.
NO REGEX - Pure AI intelligence for customer needs understanding.

Author: Nariman Jafari  
Date: September 16, 2025
"""

import json
import logging
from typing import Dict, List, Optional, Any

from config.models import get_model_manager
from config.settings import get_settings
from graphs.state import (
    ConversationState,
    add_processing_step,
    add_workflow_node,
    set_error,
)

# Configure logging
logger = logging.getLogger(__name__)

# Get settings and model manager
settings = get_settings()


async def parse_user_input(state: ConversationState) -> ConversationState:
    """
    AI-powered parsing of user input to extract intent and search parameters.
    
    Uses OpenAI to intelligently understand what the customer wants:
    - Natural conversation understanding
    - Smart intent detection
    - Intelligent parameter extraction
    - Customer needs analysis
    
    Args:
        state: Current conversation state with user_message
        
    Returns:
        Updated state with AI-extracted intent and search_params
    """
    add_workflow_node(state, "parse_input")
    
    try:
        logger.info(f"AI-powered parsing of user input: {state.get('user_message', '')[:100]}...")
        
        user_message = state.get("user_message", "").strip()
        
        if not user_message:
            state["error"] = "Empty user message"
            add_processing_step(state, "❌ Input parsing failed - empty message")
            return state
            
        # Get AI-powered analysis
        ai_analysis = await _get_ai_analysis(user_message, state)
        
        if ai_analysis:
            state["intent"] = ai_analysis.get("intent", "general")
            state["search_params"] = ai_analysis.get("search_params", {})
            state["context"] = ai_analysis.get("context", {})
            state["confidence"] = ai_analysis.get("confidence", 0.8)
            
            add_processing_step(state, f"✅ AI parsed - Intent: {ai_analysis.get('intent')}")
            logger.info(f"AI successfully analyzed input - Intent: {ai_analysis.get('intent')}, Params: {ai_analysis.get('search_params')}")
        else:
            # Fallback with basic intent
            state["intent"] = "general"
            state["search_params"] = {}
            state["context"] = {"needs_clarification": True}
            state["confidence"] = 0.3
            add_processing_step(state, "⚠️ AI analysis limited - using fallback")
            
        return state
        
    except Exception as e:
        error_msg = f"Error in AI-powered parsing: {str(e)}"
        logger.error(error_msg, exc_info=True)
        state["error"] = error_msg
        add_processing_step(state, "❌ AI parsing failed")
        return state


async def _get_ai_analysis(user_message: str, state: ConversationState) -> Optional[Dict[str, Any]]:
    """
    Use AI to analyze user message and extract intent and parameters intelligently.
    """
    try:
        # Get model manager for AI analysis
        model_manager = await get_model_manager()
        
        # Create intelligent prompt for understanding customer needs
        analysis_prompt = f"""
You are an intelligent real estate assistant. Analyze this customer message and extract their needs:

Customer Message: "{user_message}"

Please analyze and return a JSON response with:
1. "intent" - what the customer wants (search, services, details, affordability, market, help, general)
2. "search_params" - extracted search criteria as key-value pairs
3. "context" - additional context about customer needs and preferences
4. "confidence" - how confident you are in the analysis (0.0-1.0)

For search_params, intelligently extract:
- city: city name they're interested in
- max_price: maximum budget (if they say "under", "maximum", "up to", etc.)
- min_price: minimum budget (if they say "over", "minimum", "starting from", etc.)
- min_bedrooms: number of bedrooms they need
- max_bedrooms: maximum bedrooms they'd consider
- min_bathrooms: bathroom requirements
- property_type: House, Condo, Apartment, Townhouse (only if specifically mentioned)
- neighborhood: specific neighborhood if mentioned
- has_pool: true if they want a pool
- has_garage: true if they want garage/parking
- special_requirements: any other specific needs
- latitude / longitude: numeric coordinates if provided
- radius_km or max_distance: distance around a point when asking for nearby services
- service_type: type of amenity (hospital, school, transit, etc.)
- reference_property_id or mls_number: if they reference a specific property we already discussed

For context, include:
- urgency: how urgent their search seems
- budget_flexibility: whether they seem flexible on budget  
- preferences: any lifestyle preferences mentioned
- family_situation: clues about family size or situation

IMPORTANT:
- If the customer asks for amenities, services, infrastructure, or anything "near" a property or location, set "intent" to "services".
- When intent is "services", always extract any location clues (city, neighborhood, street, coordinates) and distance or radius if mentioned.
- If they reference a property we already found (address, MLS number, coordinates), copy those details into search_params so we can look nearby that property.

Be intelligent and conversational. Understand natural language nuances.

Return only valid JSON:
"""

        # Get AI response
        response = await model_manager.generate_response(
            prompt=analysis_prompt,
            max_tokens=500,
            temperature=0.3  # Lower temperature for more consistent extraction
        )
        
        if response and response.content:
            try:
                # Handle markdown code blocks around JSON
                content = response.content.strip()
                if content.startswith('```json') and content.endswith('```'):
                    content = content[7:-3].strip()  # Remove ```json and ```
                elif content.startswith('```') and content.endswith('```'):
                    content = content[3:-3].strip()  # Remove generic ```
                
                # Parse AI response as JSON
                ai_analysis = json.loads(content)
                logger.info(f"AI analysis successful: {ai_analysis}")
                return ai_analysis
            except json.JSONDecodeError:
                logger.warning(f"AI response not valid JSON: {response.content}")
                return None
        else:
            logger.warning("No AI response received")
            return None
            
    except Exception as e:
        logger.error(f"Error getting AI analysis: {str(e)}")
        return None


async def enhance_with_ai(state: ConversationState) -> ConversationState:
    """
    AI-powered enhancement of user input for better understanding.
    
    This function uses AI to improve understanding when initial parsing
    has low confidence or when the user query is ambiguous.
    """
    add_workflow_node(state, "enhance_input")
    
    try:
        user_message = state.get("user_message", "")
        current_intent = state.get("intent", "")
        current_confidence = state.get("confidence", 0.0)
        
        if current_confidence > 0.8:
            add_processing_step(state, "✅ High confidence - no enhancement needed")
            return state
            
        logger.info("AI enhancing user input for better understanding")
        
        # Get AI enhancement
        enhanced_analysis = await _get_ai_enhancement(user_message, state)
        
        if enhanced_analysis:
            # Update state with enhanced understanding
            state["intent"] = enhanced_analysis.get("intent", current_intent)
            state["search_params"] = enhanced_analysis.get("search_params", {})
            state["context"] = enhanced_analysis.get("context", {})
            state["confidence"] = enhanced_analysis.get("confidence", current_confidence)
            
            add_processing_step(state, f"✅ AI enhanced - New intent: {enhanced_analysis.get('intent')}")
            logger.info(f"AI enhancement successful - Intent: {enhanced_analysis.get('intent')}")
        else:
            add_processing_step(state, "⚠️ AI enhancement failed - using original")
            
        return state
        
    except Exception as e:
        error_msg = f"Error in AI enhancement: {str(e)}"
        logger.error(error_msg, exc_info=True)
        add_processing_step(state, "❌ AI enhancement failed")
        return state


async def _get_ai_enhancement(user_message: str, state: ConversationState) -> Optional[Dict[str, Any]]:
    """
    Use AI to enhance understanding of ambiguous or complex user messages.
    """
    try:
        model_manager = await get_model_manager()
        
        current_intent = state.get("intent", "")
        current_params = state.get("search_params", {})
        
        enhancement_prompt = f"""
You are an expert real estate assistant. A customer's message needs better understanding.

Original Message: "{user_message}"
Current Intent: {current_intent}
Current Parameters: {json.dumps(current_params)}

Please provide an enhanced analysis with better understanding of what they really want.

Consider:
- Are they actually looking to buy, rent, request services, or just get information?
- What's their real budget and preferences?
- What type of property suits their lifestyle?
- Any hidden requirements or concerns?
- How can we best help them?

Provide JSON response with:
- "intent": refined intent based on deeper understanding (include "services" when they want nearby amenities)
- "search_params": improved and more complete search parameters (capture latitude, longitude, radius_km, and service_type if they want nearby services)
- "context": insights about their real needs and situation
- "confidence": confidence in this enhanced analysis (0.0-1.0)
- "suggestions": what questions we should ask or information we should provide

Be helpful, intelligent, and customer-focused. Return only valid JSON:
"""

        response = await model_manager.generate_response(
            prompt=enhancement_prompt,
            max_tokens=600,
            temperature=0.4
        )
        
        if response and response.content:
            try:
                # Handle markdown code blocks around JSON
                content = response.content.strip()
                if content.startswith('```json') and content.endswith('```'):
                    content = content[7:-3].strip()  # Remove ```json and ```
                elif content.startswith('```') and content.endswith('```'):
                    content = content[3:-3].strip()  # Remove generic ```
                
                enhanced_analysis = json.loads(content)
                logger.info(f"AI enhancement successful: {enhanced_analysis}")
                return enhanced_analysis
            except json.JSONDecodeError:
                logger.warning(f"AI enhancement response not valid JSON: {response.content}")
                return None
        else:
            logger.warning("No AI enhancement response received")
            return None
            
    except Exception as e:
        logger.error(f"Error getting AI enhancement: {str(e)}")
        return None


# End of AI-powered input parsing module
# All parsing is now done through intelligent AI analysis
# No more rigid regex patterns - pure conversational AI understanding!
