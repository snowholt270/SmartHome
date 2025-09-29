"""
AI-Powered Response formatting node for the SmartHome AI Engine LangGraph workflow.

This module provides intelligent AI-driven response formatting that creates natural,
conversational responses tailored to customer needs and platform preferences.
NO TEMPLATES - Pure AI-generated responses for authentic customer conversations.

Author: Nariman Jafari
Date: September 16, 2025
"""

import logging
from typing import Dict, List, Optional, Any, Union
import json
from datetime import datetime

from config.models import get_model_manager
from graphs.state import (
    ConversationState,
    add_processing_step,
    add_workflow_node,
    set_error,
)

# Configure logging
logger = logging.getLogger(__name__)


async def format_response_node(state: ConversationState) -> ConversationState:
    """
    AI-powered response formatting for natural, conversational customer interactions.
    
    Uses AI to generate personalized, helpful responses that understand customer context
    and provide exactly what they need in a friendly, professional manner.
    
    Args:
        state: Current conversation state with properties, recommendations, and context
        
    Returns:
        Updated state with AI-generated response and formatted_response
    """
    add_workflow_node(state, "format_response")
    
    try:
        platform = state.get("platform", "telegram")
        intent = state.get("intent", "general")
        properties = state.get("properties", [])
        recommendations = state.get("recommendations", [])
        context = state.get("context", {})
        user_message = state.get("user_message", "")
        search_params = state.get("search_params", {})
        services = state.get("services", {})
        error = state.get("error")

        logger.info(f"AI-powered response formatting for platform: {platform}, intent: {intent}")

        # Handle error responses with AI
        if error:
            ai_response = await _generate_ai_error_response(error, user_message, platform)
            if ai_response:
                state["response"] = ai_response["text"]
                state["formatted_response"] = ai_response
            else:
                # Fallback
                state["response"] = "I apologize, but I encountered an issue. Let me help you find what you're looking for."
                state["formatted_response"] = {"text": state["response"], "platform": platform}
            add_processing_step(state, "✅ AI error response generated")
            state["should_end"] = True
            return state

        # Generate AI-powered response based on intent and results
        ai_response = await _generate_ai_response(
            intent=intent,
            user_message=user_message,
            properties=properties,
            recommendations=recommendations,
            services=services,
            search_params=search_params,
            context=context,
            platform=platform
        )
        
        if ai_response:
            state["response"] = ai_response["text"]
            state["formatted_response"] = ai_response
            add_processing_step(state, f"✅ AI response generated for {platform}")
            logger.info(f"AI response generated successfully for {platform}")
        else:
            # Intelligent fallback
            fallback_response = await _generate_intelligent_fallback(user_message, intent, platform)
            state["response"] = fallback_response["text"]
            state["formatted_response"] = fallback_response
            add_processing_step(state, "⚠️ AI response failed - used intelligent fallback")

        # Mark workflow for completion
        state["should_end"] = True
        return state

    except Exception as e:
        error_msg = f"Error in AI response formatting: {str(e)}"
        logger.error(error_msg, exc_info=True)

        # Smart fallback response
        fallback_response = await _generate_intelligent_fallback(
            state.get("user_message", ""), 
            state.get("intent", "general"), 
            state.get("platform", "telegram")
        )
        state["response"] = fallback_response["text"]
        state["formatted_response"] = fallback_response
        add_processing_step(state, "❌ Response formatting failed - used smart fallback")
        state["should_end"] = True
        return state


async def _generate_ai_response(
    intent: str,
    user_message: str,
    properties: List[Dict],
    recommendations: List[Dict],
    services: Dict[str, Any],
    search_params: Dict,
    context: Dict,
    platform: str
) -> Optional[Dict[str, Any]]:
    """
    Generate intelligent, conversational AI response based on customer needs.
    """
    try:
        model_manager = await get_model_manager()
        
        # Create intelligent response generation prompt
        response_prompt = f"""
You are a helpful, knowledgeable real estate assistant. Generate a natural, conversational response to help this customer.

Customer Message: "{user_message}"
Intent: {intent}
Search Parameters: {json.dumps(search_params)}
Properties Found: {len(properties or [])}
Recommendations: {len(recommendations or [])}
Services Summary: {json.dumps(services.get('summary', {})) if isinstance(services, dict) else services}
Customer Context: {json.dumps(context)}
Platform: {platform}

Service Data (if any):
{json.dumps((services or {}), indent=2) if services else "No services found"}

Property Data (if any):
{json.dumps((properties or [])[:3], indent=2) if properties else "No properties found"}

Please generate a helpful, personalized response that:

1. Acknowledges what the customer is looking for
2. Provides relevant information about the properties/results
3. Offers helpful insights and suggestions
4. Asks intelligent follow-up questions if appropriate
5. Maintains a friendly, professional tone
6. Is optimized for {platform} platform
7. If the customer is making small talk or not yet discussing real estate,
   respond warmly and invite them to share their housing goals instead of
   refusing.

For the response format:
- If platform is "telegram": Use emojis, make it engaging and easy to read
- If platform is "web": Professional but friendly, well-structured
- If platform is "api": Clear and informative

Focus on being genuinely helpful and understanding the customer's real needs.

Return JSON with:
- "text": the main response text
- "platform": the platform name
- "format": "markdown" for telegram, "html" for web, "json" for api
- "suggestions": array of helpful next steps or questions to ask
- "highlights": key points the customer should know

Be conversational, intelligent, and customer-focused. Return only valid JSON:
"""

        response = await model_manager.generate_response(
            prompt=response_prompt,
            max_tokens=800,
            temperature=0.7  # Higher temperature for more natural conversation
        )
        
        if response and response.content:
            try:
                # Handle markdown code blocks around JSON
                content = response.content.strip()
                if content.startswith('```json') and content.endswith('```'):
                    content = content[7:-3].strip()  # Remove ```json and ```
                elif content.startswith('```') and content.endswith('```'):
                    content = content[3:-3].strip()  # Remove generic ```
                
                ai_response = json.loads(content)
                logger.info(f"AI response generated: {ai_response.get('text', '')[:100]}...")
                return ai_response
            except json.JSONDecodeError:
                logger.warning(f"AI response not valid JSON: {response.content}")
                return None
        else:
            logger.warning("No AI response received")
            return None
            
    except Exception as e:
        logger.error(f"Error generating AI response: {str(e)}")
        return None


async def _generate_ai_error_response(error: str, user_message: str, platform: str) -> Optional[Dict[str, Any]]:
    """
    Generate helpful, empathetic AI response for error situations.
    """
    try:
        model_manager = await get_model_manager()
        
        error_prompt = f"""
You are a helpful real estate assistant. The customer encountered an issue, but you want to help them anyway.

Customer Message: "{user_message}"
Error: {error}
Platform: {platform}

Generate a helpful, empathetic response that:
1. Apologizes for the issue
2. Reassures the customer you want to help
3. Offers alternative ways to assist them
4. Maintains a positive, solution-focused tone
5. Encourages them to describe any housing needs instead of ending the chat

Return JSON with:
- "text": empathetic and helpful response
- "platform": platform name
- "suggestions": alternative ways to help

Keep it conversational and genuinely helpful. Return only valid JSON:
"""

        response = await model_manager.generate_response(
            prompt=error_prompt,
            max_tokens=300,
            temperature=0.6
        )
        
        if response and response.content:
            try:
                # Handle markdown code blocks around JSON
                content = response.content.strip()
                if content.startswith('```json') and content.endswith('```'):
                    content = content[7:-3].strip()  # Remove ```json and ```
                elif content.startswith('```') and content.endswith('```'):
                    content = content[3:-3].strip()  # Remove generic ```
                    
                return json.loads(content)
            except json.JSONDecodeError:
                return None
        return None
        
    except Exception as e:
        logger.error(f"Error generating AI error response: {str(e)}")
        return None


async def _generate_intelligent_fallback(user_message: str, intent: str, platform: str) -> Dict[str, Any]:
    """
    Generate intelligent fallback response when AI is unavailable.
    """
    try:
        model_manager = await get_model_manager()
        
        fallback_prompt = f"""
Generate a brief, helpful response for this real estate customer:

Message: "{user_message}"
Intent: {intent}
Platform: {platform}

Provide a short, encouraging response that shows you understand their needs,
invites them to share any real estate goals, and keeps the conversation open.

Return JSON with "text" field containing the response. Keep it under 100 words.
"""

        response = await model_manager.generate_response(
            prompt=fallback_prompt,
            max_tokens=150,
            temperature=0.5
        )
        
        if response and response.content:
            try:
                # Handle markdown code blocks around JSON
                content = response.content.strip()
                if content.startswith('```json') and content.endswith('```'):
                    content = content[7:-3].strip()  # Remove ```json and ```
                elif content.startswith('```') and content.endswith('```'):
                    content = content[3:-3].strip()  # Remove generic ```
                    
                return json.loads(content)
            except json.JSONDecodeError:
                pass
                
    except Exception:
        pass
    
    # Final fallback
    return {
        "text": "I'd love to help you with your property search! Let me know what you're looking for and I'll do my best to assist you.",
        "platform": platform,
        "format": "text"
    }
# End of AI-powered response formatting module
# All responses are now generated through intelligent AI conversation
# No more rigid templates - pure conversational AI understanding and response generation!
