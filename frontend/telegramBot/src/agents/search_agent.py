"""
PropertySearchAgent using LangGraph for intelligent property search workflows
"""

import asyncio
import re
from typing import Dict, Any, TypedDict, Optional, List, Annotated, Union
from datetime import datetime
from decimal import Decimal

import structlog
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

from src.agents.base_agent import BasePropertyAgent, AgentError
from src.agents.schemas.search_schemas import (
    SearchAgentState, SearchRequest, SearchResponse, 
    SearchValidationResult, ParsedSearchCriteria, SearchIntent, SearchType
)
from src.agents.tools.search_tools import (
    search_properties_tool, validate_search_filters_tool,
    parse_natural_language_query_tool, classify_search_intent_tool,
    format_search_results_tool
)
from src.services.api_client import PropertyAPIService, APIServiceError
from src.models.property import SearchFilters, APIResponse, Listing, BotUserState

logger = structlog.get_logger(__name__)


class PropertySearchAgent(BasePropertyAgent):
    """
    LangGraph-based agent for property search operations
    Converts natural language queries to structured property searches
    """
    
    def __init__(
        self,
        api_service: PropertyAPIService,
        gemini_model: ChatGoogleGenerativeAI,
        max_results_per_search: int = 10,
        enable_smart_suggestions: bool = True
    ):
        """
        Initialize PropertySearchAgent
        
        Args:
            api_service: PropertyAPIService for backend API calls
            gemini_model: Configured Gemini AI model
            max_results_per_search: Maximum results per search operation
            enable_smart_suggestions: Enable AI-powered search suggestions
        """
        super().__init__(
            agent_name="PropertySearchAgent",
            api_service=api_service
        )
        
        self.gemini_model = gemini_model
        self.max_results_per_search = max_results_per_search
        self.enable_smart_suggestions = enable_smart_suggestions
        
        # Initialize workflow
        self.workflow = self.build_workflow()
        self.graph = self.workflow.compile()
        
        logger.info(
            "PropertySearchAgent initialized",
            max_results=max_results_per_search,
            smart_suggestions=enable_smart_suggestions
        )
    
    def build_workflow(self) -> StateGraph:
        """Build the LangGraph StateGraph workflow for property search"""
        try:
            # Define the workflow state
            # Build LangGraph StateGraph workflow
            workflow = StateGraph(SearchAgentState)
            
            # Add nodes for each step in the search process
            workflow.add_node("classify_intent", self._classify_intent)
            workflow.add_node("parse_query", self._parse_natural_language)
            workflow.add_node("validate_filters", self._validate_search_filters)
            workflow.add_node("execute_search", self._execute_property_search)
            workflow.add_node("format_results", self._format_search_response)
            workflow.add_node("generate_suggestions", self._generate_smart_suggestions)
            
            # Define the workflow edges
            workflow.add_edge(START, "classify_intent")
            workflow.add_edge("classify_intent", "parse_query")
            workflow.add_edge("parse_query", "validate_filters")
            
            # Conditional edge based on validation result
            workflow.add_conditional_edges(
                "validate_filters",
                self._should_proceed_with_search,
                {
                    "proceed": "execute_search",
                    "invalid": "format_results"  # Skip search if validation fails
                }
            )
            
            workflow.add_edge("execute_search", "format_results")
            
            # Conditional edge for smart suggestions
            workflow.add_conditional_edges(
                "format_results",
                self._should_generate_suggestions,
                {
                    "suggestions": "generate_suggestions",
                    "complete": END
                }
            )
            
            workflow.add_edge("generate_suggestions", END)
            
            return workflow
            
        except Exception as e:
            logger.error("Failed to build PropertySearchAgent workflow", error=str(e))
            raise AgentError(f"Workflow build failed: {str(e)}")
    
    async def search_properties(
        self,
        query: str,
        user_context: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[BaseMessage]] = None
    ) -> SearchResponse:
        """
        Main entry point for property search operations
        
        Args:
            query: Natural language search query
            user_context: Optional user context and preferences
            conversation_history: Optional conversation history for context
            
        Returns:
            SearchResponse with search results and formatted message
        """
        try:
            # Prepare initial state
            user_context = user_context or {}
            initial_state = SearchAgentState(
                user_id=user_context.get("user_id", 0),
                chat_id=user_context.get("chat_id", 0),
                user_message=query,
                agent_name=self.agent_name,
                workflow_id=f"search_{datetime.now().timestamp()}",
                context=user_context
            )
            
            logger.info("Starting property search workflow", query=query)
            
            # Execute the workflow
            final_state = await self.graph.ainvoke(initial_state)
            
            # Debug logging
            logger.info(
                "Workflow completed",
                has_search_results=hasattr(final_state, 'search_results') if not isinstance(final_state, dict) else 'search_results' in final_state,
                search_results_value=getattr(final_state, 'search_results', None) is not None if not isinstance(final_state, dict) else final_state.get('search_results') is not None,
                final_state_type=type(final_state).__name__
            )
            
            # Extract the search response from final state
            # LangGraph may return state as dict or object
            if isinstance(final_state, dict):
                search_results = final_state.get('search_results')
            else:
                search_results = getattr(final_state, 'search_results', None)
            
            if search_results:
                response = search_results
                
                # Extract additional data from final state
                if isinstance(final_state, dict):
                    search_intent = final_state.get('search_intent')
                    validation_result = final_state.get('validation_result')
                    last_activity = final_state.get('last_activity')
                else:
                    search_intent = getattr(final_state, 'search_intent', None)
                    validation_result = getattr(final_state, 'validation_result', None)
                    last_activity = getattr(final_state, 'last_activity', None)
                
                # Create workflow metadata
                workflow_metadata = {
                    "agent": self.agent_name,
                    "search_intent": search_intent.model_dump() if search_intent and hasattr(search_intent, 'model_dump') else search_intent,
                    "validation_result": validation_result.model_dump() if validation_result and hasattr(validation_result, 'model_dump') else validation_result,
                    "processing_time": (datetime.now() - last_activity).total_seconds() if last_activity else None,
                    "workflow_state_type": type(final_state).__name__
                }
                
                # Create a new response with workflow metadata if it doesn't exist or is empty
                if not hasattr(response, 'workflow_metadata') or response.workflow_metadata is None or response.workflow_metadata == {}:
                    response = SearchResponse(
                        success=response.success,
                        results=response.results,
                        formatted_message=response.formatted_message,
                        search_summary=response.search_summary,
                        total_found=response.total_found,
                        page_info=response.page_info,
                        error_message=response.error_message,
                        suggestions=response.suggestions,
                        workflow_metadata=workflow_metadata
                    )
                
                return response
            else:
                # Fallback response if workflow didn't complete properly
                return SearchResponse(
                    success=False,
                    formatted_message="Sorry, I couldn't process your search request.",
                    search_summary=f"Search for: {query}",
                    error_message="Workflow execution incomplete",
                    suggestions=["Please try rephrasing your search", "Check your search criteria"]
                )
                
        except Exception as e:
            logger.error("PropertySearchAgent execution failed", query=query, error=str(e))
            return SearchResponse(
                success=False,
                formatted_message="Sorry, I encountered an error while processing your search.",
                search_summary=f"Search for: {query}",
                error_message=str(e),
                suggestions=["Please try again", "Contact support if the issue persists"]
            )
    
    async def _classify_intent(self, state: SearchAgentState) -> SearchAgentState:
        """Classify the search intent from user query"""
        try:
            intent = classify_search_intent_tool(state.user_message)
            state.search_intent = intent
            
            logger.info(
                "Search intent classified",
                query=state.user_message,
                intent_type=intent.search_type.value,
                confidence=intent.confidence
            )
            
            return state
            
        except Exception as e:
            logger.error("Intent classification failed", error=str(e))
            # Create default intent on failure
            state.search_intent = SearchIntent(
                search_type=SearchType.GENERAL,
                confidence=0.5,
                extracted_filters={},
                original_message=state.user_message
            )
            return state
    
    async def _parse_natural_language(self, state: SearchAgentState) -> SearchAgentState:
        """Parse natural language query into structured criteria"""
        try:
            parsed_criteria = parse_natural_language_query_tool(state.user_message)
            state.parsed_criteria = parsed_criteria
            
            # Convert parsed criteria to SearchFilters
            # Store parsed criteria
            state.parsed_criteria = parsed_criteria
            
            # Convert to SearchFilters for API use  
            filters = parsed_criteria.to_search_filters(
                page=1, 
                page_size=min(self.max_results_per_search, 10), 
                detail="simple"
            )
            
            # Create current search request
            state.current_search = SearchRequest(
                query=state.user_message,
                filters=filters,
                page=1,
                page_size=min(self.max_results_per_search, 10)
            )
            
            logger.info(
                "Natural language parsed",
                query=state.user_message,
                extracted_filters=filters.model_dump(exclude_unset=True)
            )
            
            return state
            
        except Exception as e:
            logger.error("Natural language parsing failed", error=str(e))
            # Store parsed criteria even if empty 
            state.parsed_criteria = ParsedSearchCriteria()
            return state
    
    async def _validate_search_filters(self, state: SearchAgentState) -> SearchAgentState:
        """Validate the search filters"""
        try:
            if not state.current_search or not state.current_search.filters:
                # Create default search if none exists
                state.current_search = SearchRequest(
                    query=state.user_message or "general search",
                    filters=SearchFilters(page=1, page_size=10, detail="simple")
                )
            
            # Use the tool to validate filters
            validation_result = await validate_search_filters_tool(state.current_search.filters)
            state.validation_result = validation_result
            
            # Use validated filters if available
            if validation_result.is_valid and validation_result.validated_filters:
                state.current_search.filters = validation_result.validated_filters
            
            logger.info(
                "Search filters validated",
                is_valid=validation_result.is_valid,
                errors=validation_result.errors,
                warnings=validation_result.warnings
            )
            
            return state
            
        except Exception as e:
            logger.error("Filter validation failed", error=str(e))
            # Create default validation result on failure
            state.validation_result = SearchValidationResult(
                is_valid=True,  # Allow search to proceed
                validated_filters=state.current_search.filters if state.current_search else None,
                errors=[],
                warnings=[f"Validation error: {str(e)}"],
                suggestions=["Search will proceed with basic parameters"]
            )
            return state
    
    def _should_proceed_with_search(self, state: SearchAgentState) -> str:
        """Decide whether to proceed with search based on validation"""
        if (state.validation_result and 
            state.validation_result.is_valid and 
            not state.validation_result.errors):
            return "proceed"
        else:
            return "invalid"
    
    async def _execute_property_search(self, state: SearchAgentState) -> SearchAgentState:
        """Execute the property search using the API service"""
        try:
            if not state.current_search or not state.current_search.filters:
                raise ValueError("No search filters available")
            
            # Execute search using the tool
            search_response = await search_properties_tool(self.api_service, state.current_search)
            state.search_results = search_response
            
            logger.info(
                "Property search executed",
                success=search_response.success,
                total_found=search_response.total_found,
                query=state.user_message
            )
            
            return state
            
        except Exception as e:
            logger.error("Property search execution failed", error=str(e))
            # Create error response
            state.search_results = SearchResponse(
                success=False,
                formatted_message="Sorry, I couldn't complete the property search.",
                search_summary=f"Search for: {state.user_message}",
                error_message=str(e),
                suggestions=["Please try again with different search terms"]
            )
            return state
    
    async def _format_search_response(self, state: SearchAgentState) -> SearchAgentState:
        """Format the search response for user display"""
        try:
            # If search wasn't executed due to validation errors, create response from validation
            if not state.search_results and state.validation_result and not state.validation_result.is_valid:
                errors_text = "; ".join(state.validation_result.errors)
                suggestions_text = "\n• ".join(state.validation_result.suggestions)
                
                state.search_results = SearchResponse(
                    success=False,
                    formatted_message=f"I found some issues with your search:\n{errors_text}\n\nSuggestions:\n• {suggestions_text}",
                    search_summary=f"Search for: {state.user_message}",
                    error_message="Validation failed",
                    suggestions=state.validation_result.suggestions
                )
            
            # Ensure we have a search response
            if not state.search_results:
                state.search_results = SearchResponse(
                    success=False,
                    formatted_message="Sorry, no search results could be generated.",
                    search_summary=f"Search for: {state.user_message}",
                    suggestions=["Please try a different search"]
                )
            
            # Add validation warnings to successful responses
            if (state.search_results.success and 
                state.validation_result and 
                state.validation_result.warnings):
                
                warnings_text = "\n⚠️ ".join(state.validation_result.warnings)
                state.search_results.formatted_message += f"\n\n⚠️ {warnings_text}"
            
            logger.info("Search response formatted", success=state.search_results.success)
            return state
            
        except Exception as e:
            logger.error("Response formatting failed", error=str(e))
            # Ensure we always have a response
            state.search_results = SearchResponse(
                success=False,
                formatted_message="Sorry, I encountered an error while formatting the search results.",
                search_summary=f"Search for: {state.user_message}",
                error_message=str(e)
            )
            return state
    
    def _should_generate_suggestions(self, state: SearchAgentState) -> str:
        """Decide whether to generate smart suggestions"""
        if (state.enable_suggestions and 
            self.enable_smart_suggestions and
            state.search_results and
            (not state.search_results.success or state.search_results.total_found == 0)):
            return "suggestions"
        else:
            return "complete"
    
    async def _generate_smart_suggestions(self, state: SearchAgentState) -> SearchAgentState:
        """Generate AI-powered search suggestions"""
        try:
            if not state.search_results:
                return state
            
            # Use Gemini to generate contextual suggestions
            prompt = f"""
            Based on this property search that returned {state.search_results.total_found or 0} results:
            
            User Query: "{state.user_message}"
            Search Filters: {state.current_search.filters.model_dump(exclude_unset=True) if state.current_search and state.current_search.filters else "None"}
            
            Please provide 3-5 specific, actionable suggestions to improve this search.
            Focus on practical adjustments like:
            - Expanding price ranges
            - Trying nearby locations
            - Adjusting bedroom/bathroom requirements
            - Considering different property types
            
            Format as a simple list with one suggestion per line.
            """
            
            try:
                # Generate suggestions using Gemini
                messages = [HumanMessage(content=prompt)]
                response = await self.gemini_model.ainvoke(messages)
                
                # Parse suggestions from response
                suggestions_text = response.content if hasattr(response, 'content') else str(response)
                ai_suggestions = [
                    line.strip().lstrip('- ').lstrip('• ')
                    for line in suggestions_text.split('\n')
                    if line.strip() and not line.strip().startswith('#')
                ]
                
                # Combine with existing suggestions
                existing_suggestions = state.search_results.suggestions or []
                combined_suggestions = existing_suggestions + ai_suggestions[:3]  # Limit to 3 AI suggestions
                
                # Update the search response
                state.search_results.suggestions = combined_suggestions
                
                # Add AI suggestions to formatted message if no results
                if state.search_results.total_found == 0:
                    suggestions_text = "\n• ".join(ai_suggestions[:3])
                    state.search_results.formatted_message += f"\n\n💡 Try these suggestions:\n• {suggestions_text}"
                
                logger.info("Smart suggestions generated", count=len(ai_suggestions))
                
            except Exception as e:
                logger.warning("Failed to generate AI suggestions", error=str(e))
                # Add generic suggestions as fallback
                fallback_suggestions = [
                    "Try expanding your price range",
                    "Consider nearby cities or areas",
                    "Adjust the number of bedrooms/bathrooms",
                    "Try a different property type"
                ]
                state.search_results.suggestions = (state.search_results.suggestions or []) + fallback_suggestions[:2]
            
            return state
            
        except Exception as e:
            logger.error("Smart suggestions generation failed", error=str(e))
            return state

    async def get_property_details(self, property_id: int) -> Optional[Listing]:
        """
        Get detailed information for a specific property
        
        Args:
            property_id: ID of the property to get details for
            
        Returns:
            Listing object with detailed property information
        """
        try:
            logger.info("Fetching property details", property_id=property_id)
            
            # Use the API service to get property details
            listing = await self.api_service.get_property_details(property_id)
            
            if listing:
                logger.info("Property details retrieved successfully", property_id=property_id)
                return listing
            else:
                logger.warning("Property not found", property_id=property_id)
                return None
                
        except APIServiceError as e:
            logger.error("API error fetching property details", property_id=property_id, error=str(e))
            return None
        except Exception as e:
            logger.error("Unexpected error fetching property details", property_id=property_id, error=str(e))
            return None

    async def get_nearby_properties(
        self,
        property_id: int,
        radius_km: float = 5.0,
        limit: int = 5
    ) -> SearchResponse:
        """
        Get properties near a specific property
        
        Args:
            property_id: Reference property ID
            radius_km: Search radius in kilometers
            limit: Maximum number of results
            
        Returns:
            SearchResponse with nearby properties
        """
        try:
            logger.info("Searching for nearby properties", property_id=property_id, radius=radius_km)
            
            # Use API service to get nearby properties
            api_response = await self.api_service.get_nearby_properties(property_id, radius_km, limit)
            
            if api_response and api_response.results:
                return SearchResponse(
                    success=True,
                    results=api_response,
                    formatted_message=f"Found {len(api_response.results)} properties within {radius_km}km",
                    search_summary=f"Properties near ID {property_id}",
                    total_found=len(api_response.results)
                )
            else:
                return SearchResponse(
                    success=True,
                    formatted_message=f"No properties found within {radius_km}km of the specified location",
                    search_summary=f"Properties near ID {property_id}",
                    total_found=0,
                    suggestions=[
                        "Try expanding the search radius",
                        "Look for properties in nearby areas"
                    ]
                )
                
        except APIServiceError as e:
            logger.error("API error searching nearby properties", error=str(e))
            return SearchResponse(
                success=False,
                formatted_message="Sorry, I couldn't search for nearby properties at the moment.",
                search_summary=f"Properties near ID {property_id}",
                error_message=str(e)
            )
        except Exception as e:
            logger.error("Error searching nearby properties", error=str(e))
            return SearchResponse(
                success=False,
                formatted_message="An unexpected error occurred while searching for nearby properties.",
                search_summary=f"Properties near ID {property_id}",
                error_message=str(e)
            )

    async def analyze_search_trends(self, search_filters: SearchFilters) -> Dict[str, Any]:
        """
        Analyze search trends and market data (future enhancement)
        
        Args:
            search_filters: Search criteria to analyze
            
        Returns:
            Dictionary with trend analysis data
        """
        try:
            # This is a placeholder for future market analysis features
            # Could integrate with external APIs for market data, trends, etc.
            
            logger.info("Analyzing search trends", filters=search_filters.model_dump(exclude_unset=True))
            
            return {
                "status": "analysis_available",
                "message": "Market trend analysis coming soon",
                "suggestions": [
                    "Current search parameters look reasonable",
                    "Consider exploring nearby areas for more options"
                ]
            }
            
        except Exception as e:
            logger.error("Error analyzing search trends", error=str(e))
            return {
                "status": "analysis_failed",
                "message": "Trend analysis temporarily unavailable",
                "error": str(e)
            }

    # Compatibility methods for existing bot handlers
    def get_capabilities(self) -> List[str]:
        """Get list of capabilities this agent provides"""
        return [
            "natural_language_search",
            "property_filtering", 
            "price_range_search",
            "location_based_search",
            "bedroom_bathroom_filtering",
            "property_type_filtering",
            "search_validation",
            "result_formatting",
            "search_history",
            "preference_learning"
        ]
    
    def can_handle_request(self, user_message: str, intent: Optional[str] = None) -> float:
        """
        Determine if this agent can handle a specific request
        
        Args:
            user_message: User's input message
            intent: Classified intent (if available)
            
        Returns:
            Confidence score (0.0 to 1.0) for handling this request
        """
        message_lower = user_message.lower()
        
        # High confidence keywords
        high_confidence_keywords = [
            'find', 'search', 'look for', 'looking for', 'show me',
            'property', 'properties', 'house', 'home', 'homes',
            'condo', 'apartment', 'listing', 'listings'
        ]
        
        # Medium confidence keywords
        medium_confidence_keywords = [
            'bedroom', 'bathroom', 'price', 'under', 'over',
            'area', 'city', 'location', 'near', 'buy', 'purchase'
        ]
        
        # Search patterns
        search_patterns = [
            'in ', ' bed', ' bath', '$', 'under $', 'over $',
            'near ', 'around ', 'close to'
        ]
        
        # Calculate confidence score
        confidence = 0.0
        
        # Check for high confidence keywords
        for keyword in high_confidence_keywords:
            if keyword in message_lower:
                confidence = max(confidence, 0.9)
                break
        
        # Check for medium confidence keywords
        for keyword in medium_confidence_keywords:
            if keyword in message_lower:
                confidence = max(confidence, 0.7)
        
        # Check for search patterns
        for pattern in search_patterns:
            if pattern in message_lower:
                confidence = max(confidence, 0.6)
        
        # Boost confidence if intent is explicitly search-related
        if intent and 'search' in intent.lower():
            confidence = max(confidence, 0.8)
        
        return confidence

    async def process_request(
        self, 
        user_message: str, 
        user_state: BotUserState,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user search request through the LangGraph workflow
        
        Args:
            user_message: User's search query
            user_state: Current user state and session data
            context: Additional context information
            
        Returns:
            Dictionary containing response and updated state
        """
        try:
            # Use the main search_properties method with LangGraph workflow
            search_response = await self.search_properties(
                query=user_message,
                user_context={"user_id": user_state.user_id, "preferences": user_state.preferences},
                conversation_history=[]
            )
            
            # Update user state with search results
            if search_response.success and search_response.results:
                user_state.last_search_results = search_response.results.results
                if hasattr(search_response, 'search_filters'):
                    user_state.current_filters = search_response.search_filters
                user_state.update_timestamp()
            
            # Prepare response in expected format
            response = {
                "success": search_response.success,
                "message": search_response.formatted_message,
                "agent": self.agent_name,
                "search_results": search_response,
                "needs_clarification": not search_response.success,
                "clarification_message": search_response.formatted_message if not search_response.success else None,
                "updated_user_state": user_state
            }
            
            logger.info(
                "Search request processed successfully",
                user_id=user_state.user_id,
                success=response["success"],
                results_count=search_response.total_found if search_response else 0
            )
            
            return response
            
        except Exception as e:
            logger.error("Error processing search request", error=str(e))
            return {
                "success": False,
                "message": "I encountered an error while processing your search request.",
                "agent": self.agent_name,
                "search_results": None,
                "needs_clarification": True,
                "clarification_message": "Please try rephrasing your search or try again.",
                "updated_user_state": user_state
            }
