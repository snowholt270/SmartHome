"""
AI service using Google Gemini for natural language property search.

This module provides functionality to process user queries, extract search filters,
and generate property summaries using Google's Gemini AI model.
"""

import json
import logging
from typing import Dict, Any, List, Optional
import asyncio
from datetime import datetime

# Google Generative AI imports
try:
    import google.generativeai as genai
    from google.generativeai.types import GenerationConfig
    GOOGLE_AI_AVAILABLE = True
except ImportError:
    # For development/testing when google-generativeai is not installed
    GOOGLE_AI_AVAILABLE = False
    genai = None
    GenerationConfig = None

from config.settings import Settings
from src.models.property import SearchFilters

logger = logging.getLogger(__name__)


class PropertySearchAI:
    """AI-powered property search using Google Gemini."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Gemini AI service."""
        # Initialize settings with fallback
        try:
            settings = Settings()
            self.api_key = api_key or settings.gemini_api_key
        except Exception:
            # Fallback for missing environment variables
            self.api_key = api_key or "dummy_key_for_testing"
            
        self.model_name = "gemini-2.5-flash"
        
        if not GOOGLE_AI_AVAILABLE:
            logger.error("Google Generative AI not available")
            return
            
        if not self.api_key or self.api_key == "dummy_key_for_testing":
            logger.error("Gemini API key not provided")
            self.model = None
            return
            
        # Configure Gemini
        try:
            if genai is not None:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel(self.model_name)
                logger.info(f"Initialized Gemini AI with model {self.model_name}")
            else:
                logger.error("Genai module is None")
                self.model = None
        except Exception as e:
            logger.error(f"Failed to initialize Gemini AI: {e}")
            self.model = None
    
    async def process_user_query(self, query: str) -> Dict[str, Any]:
        """
        Process a user query and extract search filters or provide a response.
        
        Args:
            query: Natural language query from user
            
        Returns:
            Dictionary containing either search filters or AI response
        """
        if not self.model:
            return {"response": "AI service is currently unavailable."}
        
        try:
            # Create a prompt for filter extraction
            prompt = self._create_filter_extraction_prompt(query)
            
            # Generate response
            response = await self._generate_response_async(prompt)
            
            # Try to parse as JSON first (for structured responses)
            try:
                parsed_response = json.loads(response)
                if isinstance(parsed_response, dict) and 'search_filters' in parsed_response:
                    return parsed_response
            except (json.JSONDecodeError, TypeError):
                pass
            
            # If not structured, return as general response
            return {"response": response}
            
        except Exception as e:
            logger.error(f"Error processing user query: {e}")
            return {"response": "I'm sorry, I encountered an error processing your request."}
    
    def _create_filter_extraction_prompt(self, query: str) -> str:
        """Create a prompt for extracting search filters from user query."""
        return f"""
You are a real estate assistant. Analyze the user's query and extract search criteria.

User Query: "{query}"

If the query contains specific search criteria (price, location, bedrooms, property type, etc.), 
respond with a JSON object in this exact format:
{{
    "search_filters": {{
        "min_price": null,
        "max_price": null,
        "bedrooms": null,
        "bathrooms": null,
        "property_type": null,
        "city": null,
        "state": null,
        "keywords": null
    }},
    "response": "I found your search criteria. Let me find properties for you."
}}

If the query is conversational or doesn't contain specific search criteria, 
respond with helpful text (not JSON) to guide the user toward making a search.

Examples:
- "3 bedroom house under $400k in Miami" → JSON with search_filters
- "Hello" → "Hi! I'm here to help you find properties. What are you looking for?"
- "Tell me about the market" → Helpful response about how to search

Only use JSON format if there are clear, extractable search criteria.
"""
    
    async def _generate_response_async(self, prompt: str) -> str:
        """Generate response from Gemini AI asynchronously."""
        try:
            # Run the blocking operation in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                self._generate_response_sync,
                prompt
            )
            return response
        except Exception as e:
            logger.error(f"Async AI generation failed: {e}")
            return "I'm sorry, I couldn't process your request at this time."
    
    def _generate_response_sync(self, prompt: str) -> str:
        """Generate response from Gemini AI synchronously."""
        try:
            if not self.model:
                return "AI service not available."
                
            if GenerationConfig:
                response = self.model.generate_content(
                    prompt,
                    generation_config=GenerationConfig(
                        temperature=0.1,
                        max_output_tokens=1000
                    )
                )
            else:
                response = self.model.generate_content(prompt)
            
            if response.candidates and len(response.candidates) > 0:
                candidate = response.candidates[0]
                if hasattr(candidate, 'content') and candidate.content:
                    if hasattr(candidate.content, 'parts') and candidate.content.parts:
                        return candidate.content.parts[0].text
            
            return "I couldn't generate a response. Please try again."
            
        except Exception as e:
            logger.error(f"Sync AI generation failed: {e}")
            return "I'm sorry, I encountered an error. Please try again."
    
    async def generate_property_summary(
        self, 
        properties: List[Dict[str, Any]]
    ) -> str:
        """
        Generate a summary of property search results.
        
        Args:
            properties: List of property dictionaries
            
        Returns:
            Natural language summary of the properties
        """
        if not self.model or not properties:
            return "No properties available for summary."
        
        try:
            # Create summary prompt
            prompt = self._create_summary_prompt(properties)
            
            # Generate summary
            summary = await self._generate_response_async(prompt)
            return summary
            
        except Exception as e:
            logger.error(f"Error generating property summary: {e}")
            return "Unable to generate property summary at this time."
    
    def _create_summary_prompt(self, properties: List[Dict[str, Any]]) -> str:
        """Create a prompt for summarizing property results."""
        properties_text = "\n".join([
            f"Property {i+1}: ${prop.get('list_price', 'N/A')} - "
            f"{prop.get('address', {}).get('city', 'Unknown')} - "
            f"{prop.get('details', {}).get('num_bedrooms', 'N/A')} bed/"
            f"{prop.get('details', {}).get('num_bathrooms', 'N/A')} bath"
            for i, prop in enumerate(properties[:5])  # Limit to first 5
        ])
        
        return f"""
Create a brief, helpful summary of these property search results:

{properties_text}

Provide a conversational summary that highlights:
1. Number of properties found
2. Price range
3. Key features or patterns
4. Any notable properties

Keep it concise and friendly, as if talking to a potential buyer.
"""
    
    async def extract_search_intent(self, message: str) -> Dict[str, Any]:
        """
        Extract search intent and parameters from a natural language message.
        
        Args:
            message: User's natural language input
            
        Returns:
            Dictionary with intent classification and extracted parameters
        """
        if not self.model:
            return {"intent": "unknown", "confidence": 0.0}
        
        try:
            prompt = f"""
Analyze this real estate query and classify the intent:

Query: "{message}"

Classify into one of these intents:
1. "search" - User wants to search for properties
2. "details" - User wants details about a specific property  
3. "help" - User needs help or information
4. "greeting" - User is greeting or being conversational
5. "other" - None of the above

Respond with JSON format:
{{
    "intent": "search|details|help|greeting|other",
    "confidence": 0.8,
    "parameters": {{
        "extracted_info": "relevant details if any"
    }}
}}
"""
            
            response = await self._generate_response_async(prompt)
            
            try:
                # Clean up the response - remove code block markers if present
                cleaned_response = response.strip()
                if cleaned_response.startswith('```json'):
                    cleaned_response = cleaned_response[7:]  # Remove ```json
                if cleaned_response.startswith('```'):
                    cleaned_response = cleaned_response[3:]  # Remove ```
                if cleaned_response.endswith('```'):
                    cleaned_response = cleaned_response[:-3]  # Remove trailing ```
                
                parsed = json.loads(cleaned_response.strip())
                return parsed
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse intent JSON: {e}, raw response: {response}")
                return {"intent": "other", "confidence": 0.0}
                
        except Exception as e:
            logger.error(f"Error extracting search intent: {e}")
            return {"intent": "unknown", "confidence": 0.0}


# Export the main class
__all__ = ['PropertySearchAI']
