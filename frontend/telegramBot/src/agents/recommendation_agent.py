"""
RecommendationAgent using LangGraph for personalized property recommendations
"""

import asyncio
from typing import Dict, Any, TypedDict, Optional, List, Annotated, Union
from datetime import datetime

import structlog
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

from src.agents.base_agent import BasePropertyAgent, AgentError, AgentConfigurationError
from src.agents.schemas.recommendation_schemas import (
    RecommendationAgentState, 
    UserPreferences, 
    PropertyRecommendation,
    RecommendationType,
    RecommendationResponse,
    RecommendationCriteria,
    RecommendationRequest,
    UserBehaviorAnalysis,
    RECOMMENDATION_TEMPLATES
)
from src.agents.tools.recommendation_tools import (
    analyze_user_preferences_tool,
    score_properties_tool,
    generate_recommendations_tool,
    explain_recommendation_tool
)
from src.services.api_client import PropertyAPIService, APIServiceError
from src.models.property import BotUserState, SearchFilters, Listing, ListingSimple, APIResponse
from src.utils.session_manager import SessionManager, UserSession

logger = structlog.get_logger(__name__)


class RecommendationAgent(BasePropertyAgent):
    """
    LangGraph-based Recommendation Agent for SmartHome Real Estate Bot
    
    This agent provides personalized property recommendations by:
    1. Analyzing user search history and preferences
    2. Scoring properties based on multiple criteria
    3. Generating tailored recommendations with explanations
    4. Learning from user behavior patterns
    """
    
    def __init__(
        self,
        session_manager: Optional[SessionManager] = None,
        property_api: Optional[PropertyAPIService] = None,
        max_recommendations: int = 5
    ):
        """Initialize RecommendationAgent with required services"""
        super().__init__(
            agent_name="recommendation_agent",
            api_service=property_api or PropertyAPIService()
        )
        
        # Set specific attributes for this agent
        self.session_manager = session_manager or SessionManager()
        self.max_recommendations = max_recommendations
        self.recommendation_criteria = RecommendationCriteria(max_recommendations=max_recommendations)
        self.behavior_analysis_enabled = True  # Enable behavior analysis
        
        # Initialize workflow with error handling
        self.workflow = self.build_workflow()
        
        self.logger.info(
            "RecommendationAgent initialized",
            agent=self.agent_name,
            behavior_analysis_enabled=True,
            max_recommendations=max_recommendations
        )
    
    def build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for recommendations"""
        workflow = StateGraph(RecommendationAgentState)
        
        # Add workflow nodes
        workflow.add_node("load_user_data", self._load_user_data)
        workflow.add_node("analyze_preferences", self._analyze_preferences)
        workflow.add_node("fetch_properties", self._fetch_properties)
        workflow.add_node("score_properties", self._score_properties)
        workflow.add_node("generate_recommendations", self._generate_recommendations_node)
        workflow.add_node("format_response", self._format_response)
        workflow.add_node("handle_error", self._handle_error)
        
        # Set entry point
        workflow.set_entry_point("load_user_data")
        
        # Add conditional routing
        workflow.add_conditional_edges(
            "load_user_data",
            self._should_continue_after_data_load,
            {
                "continue": "analyze_preferences",
                "error": "handle_error"
            }
        )
        
        workflow.add_conditional_edges(
            "analyze_preferences",
            self._should_continue_after_analysis,
            {
                "continue": "fetch_properties",
                "error": "handle_error"
            }
        )
        
        workflow.add_conditional_edges(
            "fetch_properties",
            self._should_continue_after_fetch,
            {
                "continue": "score_properties",
                "no_properties": "format_response",
                "error": "handle_error"
            }
        )
        
        workflow.add_conditional_edges(
            "score_properties",
            self._should_continue_after_scoring,
            {
                "continue": "generate_recommendations",
                "error": "handle_error"
            }
        )
        
        workflow.add_edge("generate_recommendations", "format_response")
        workflow.add_edge("format_response", END)
        workflow.add_edge("handle_error", END)
        
        compiled = workflow.compile()
        logger.info("Recommendation workflow built successfully", agent="recommendation_agent")
        return compiled
    
    async def generate_recommendations(
        self,
        user_id: int,
        chat_id: int,
        recommendation_types: Optional[List[RecommendationType]] = None,
        max_results: Optional[int] = None,
        reference_property_id: Optional[int] = None,
        custom_criteria: Optional[Dict[str, Any]] = None
    ) -> RecommendationResponse:
        """Generate personalized property recommendations"""
        try:
            logger.info(
                "Generating recommendations",
                user_id=user_id,
                recommendation_types=recommendation_types,
                max_results=max_results
            )
            
            # Create recommendation request
            request = RecommendationRequest(
                user_id=user_id,
                recommendation_types=recommendation_types or [RecommendationType.PREFERENCE_BASED],
                max_results=max_results or self.max_recommendations,
                reference_property_id=reference_property_id,
                custom_criteria=custom_criteria or {}
            )
            
            # Initialize workflow state - THIS IS THE FIXED VERSION
            initial_state = RecommendationAgentState(
                user_id=user_id,
                chat_id=chat_id,
                agent_name="recommendation_agent",  # REQUIRED FIELD ADDED
                workflow_id=f"rec_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",  # REQUIRED FIELD ADDED
                request=request,
                current_step="load_user_data"
            )
            
            # Execute workflow
            result = await self.workflow.ainvoke(initial_state)
            
            # Handle both state object and dict responses from LangGraph
            if hasattr(result, 'response') and result.response:
                logger.info(
                    "Recommendations generated successfully",
                    user_id=user_id,
                    recommendation_count=len(result.response.recommendations),
                    success=result.response.success
                )
                return result.response
            elif isinstance(result, dict) and 'response' in result and result['response']:
                response = result['response']
                logger.info(
                    "Recommendations generated successfully",
                    user_id=user_id,
                    recommendation_count=len(response.recommendations),
                    success=response.success
                )
                return response
            else:
                raise AgentError("Workflow completed but no response generated")
        
        except Exception as e:
            logger.error(
                "Error in recommendation generation",
                user_id=user_id,
                error=str(e)
            )
            return self._create_error_response(f"Recommendation error: {str(e)}")
    
    # WORKFLOW NODE IMPLEMENTATIONS
    
    async def _load_user_data(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Load user session data and search history"""
        try:
            # Get user session
            user_session = await self.session_manager.get_session(state.user_id)
            if not user_session:
                raise AgentError(f"No session found for user {state.user_id}")
            
            state.user_session = user_session
            
            # Load search history
            search_history = await self.session_manager.get_search_history(state.user_id)
            state.search_history = search_history or []
            
            # Load viewed properties
            viewed_properties = await self.session_manager.get_interested_properties(state.user_id)
            state.viewed_properties = viewed_properties or []
            
            state.current_step = "analyze_preferences"
            
            logger.info(
                "User data loaded",
                user_id=state.user_id,
                search_history_count=len(state.search_history),
                viewed_properties_count=len(state.viewed_properties)
            )
            
            return state
        
        except Exception as e:
            state.error_message = f"Failed to load user data: {str(e)}"
            state.current_step = "handle_error"
            state.error_count += 1
            return state
    
    async def _analyze_preferences(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Analyze user preferences from history and behavior"""
        try:
            # Analyze user behavior patterns if enabled
            if self.behavior_analysis_enabled and state.search_history:
                behavior_analysis = await self._analyze_user_behavior(
                    state.search_history,
                    state.viewed_properties
                )
                state.behavior_analysis = behavior_analysis
            
            # Extract preferences from search history
            preferences = await self._extract_user_preferences(
                state.search_history,
                state.viewed_properties,
                state.request.custom_criteria
            )
            state.user_preferences = preferences
            
            state.current_step = "fetch_properties"
            
            logger.info(
                "User preferences analyzed",
                user_id=state.user_id,
                preferences_extracted=bool(preferences),
                behavior_analysis_enabled=self.behavior_analysis_enabled
            )
            
            return state
        
        except Exception as e:
            state.error_message = f"Failed to analyze preferences: {str(e)}"
            state.current_step = "handle_error"
            state.error_count += 1
            return state
    
    async def _fetch_properties(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Fetch properties based on user preferences"""
        try:
            # Build search filters from preferences
            search_filters = self._build_search_filters(
                state.user_preferences,
                state.request
            )
            
            logger.debug(
                "Fetching properties with filters",
                user_id=state.user_id,
                filters=search_filters.model_dump()
            )
            
            # Fetch properties from API using correct method signature
            properties_response = await self.api_service.search_properties(
                filters=search_filters,
                page=search_filters.page,
                page_size=search_filters.page_size,
                detail_level=search_filters.detail
            )
            
            if not properties_response or not hasattr(properties_response, 'results') or not properties_response.results:
                logger.warning(
                    "No properties found for recommendations",
                    user_id=state.user_id,
                    response=properties_response.model_dump() if properties_response else None
                )
                state.properties = []
                state.current_step = "format_response"
                return state
            
            state.properties = properties_response.results
            state.current_step = "score_properties"
            
            logger.info(
                "Properties fetched successfully",
                user_id=state.user_id,
                property_count=len(state.properties),
                total_available=properties_response.count if hasattr(properties_response, 'count') else 'unknown'
            )
            
            return state
        
        except Exception as e:
            logger.error(
                "Failed to fetch properties",
                error=str(e),
                user_id=state.user_id
            )
            state.error_message = f"Failed to fetch properties: {str(e)}"
            state.current_step = "handle_error"
            state.error_count += 1
            return state
    
    async def _score_properties(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Score properties based on user preferences and criteria"""
        try:
            if not state.properties:
                state.scored_properties = []
                state.current_step = "generate_recommendations"
                return state
            
            scored_properties = []
            
            for property_data in state.properties:
                # Calculate base compatibility score
                base_score = self._calculate_property_score(
                    property_data,
                    state.user_preferences,
                    state.behavior_analysis
                )
                
                # Apply recommendation type specific scoring
                type_scores = {}
                for rec_type in state.request.recommendation_types:
                    type_score = self._calculate_type_specific_score(
                        property_data,
                        rec_type,
                        state.user_preferences,
                        state.behavior_analysis
                    )
                    type_scores[rec_type.value] = type_score
                
                # Combine scores
                final_score = self._combine_scores(base_score, type_scores)
                
                # Calculate confidence based on data completeness and score consistency
                confidence = self._calculate_confidence(property_data, base_score, type_scores)
                
                # Distribute recommendation types across properties instead of just using highest scoring
                property_index = len(scored_properties)
                num_rec_types = len(state.request.recommendation_types)
                type_index = property_index % num_rec_types
                primary_rec_type = state.request.recommendation_types[type_index]
                
                # Create PropertyRecommendation object
                from src.agents.schemas.recommendation_schemas import PropertyRecommendation
                scored_property = PropertyRecommendation(
                    property=property_data,
                    score=final_score,
                    confidence=confidence,
                    reasoning=self._generate_score_reasoning(
                        property_data,
                        base_score,
                        type_scores,
                        state.user_preferences
                    ),
                    recommendation_type=primary_rec_type,
                    location_score=base_score.get('location', 0.0) if isinstance(base_score, dict) else 0.5,
                    price_score=base_score.get('price', 0.0) if isinstance(base_score, dict) else 0.5,
                    features_score=base_score.get('features', 0.0) if isinstance(base_score, dict) else 0.5,
                    lifestyle_score=base_score.get('lifestyle', 0.0) if isinstance(base_score, dict) else 0.5,
                    matching_criteria=self._extract_matching_criteria(property_data, state.user_preferences),
                    potential_concerns=self._extract_potential_concerns(property_data, state.user_preferences)
                )
                
                scored_properties.append(scored_property)
            
            # Sort by score
            state.scored_properties = sorted(
                scored_properties,
                key=lambda x: x.score,
                reverse=True
            )
            
            state.current_step = "generate_recommendations"
            
            logger.info(
                "Properties scored",
                user_id=state.user_id,
                scored_count=len(state.scored_properties)
            )
            
            return state
        
        except Exception as e:
            state.error_message = f"Failed to score properties: {str(e)}"
            state.current_step = "handle_error"
            state.error_count += 1
            return state
    
    async def _generate_recommendations_node(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Generate final recommendations from scored properties"""
        try:
            logger.info(f"Starting _generate_recommendations_node. Scored properties: {len(state.scored_properties) if state.scored_properties else 0}")
            
            if not state.scored_properties:
                state.final_recommendations = []
                state.current_step = "format_response"
                logger.info("No scored properties found, returning empty recommendations")
                return state
            
            # Select top properties
            top_properties = state.scored_properties[:state.request.max_results]
            logger.info(f"Selected {len(top_properties)} top properties")
            
            recommendations = []
            for i, scored_prop in enumerate(top_properties, 1):
                logger.info(f"Processing recommendation {i}/{len(top_properties)}")
                # Generate explanation using AI
                explanation = await self._generate_recommendation_explanation(
                    scored_prop.property,
                    scored_prop.reasoning,
                    state.user_preferences,
                    state.request.recommendation_types
                )
                logger.info(f"Generated explanation for property {i}")
                
                # Update the scored_prop with the enhanced explanation  
                scored_prop.reasoning = explanation
                recommendations.append(scored_prop)
                logger.info(f"Added recommendation {i} to list")
            
            logger.info(f"About to set state.final_recommendations with {len(recommendations)} recommendations")
            logger.info(f"Recommendation types: {[type(r).__name__ for r in recommendations]}")
            try:
                state.final_recommendations = recommendations
                logger.info("Set state.final_recommendations successfully")
            except Exception as e:
                logger.error(f"Failed to set state.final_recommendations: {e}")
                logger.error(f"First recommendation object: {recommendations[0] if recommendations else 'None'}")
                raise
            
            state.current_step = "format_response"
            logger.info("Set current_step to format_response")
            
            logger.info(
                "Recommendations generated",
                user_id=state.user_id,
                recommendation_count=len(recommendations)
            )
            logger.info("About to return state")
            
            return state
        
        except Exception as e:
            state.error_message = f"Failed to generate recommendations: {str(e)}"
            state.current_step = "handle_error"
            state.error_count += 1
            return state
    
    async def _format_response(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Format the final response"""
        try:
            logger.info(f"Starting _format_response. Final recommendations: {len(state.final_recommendations) if state.final_recommendations else 0}, Scored properties: {len(state.scored_properties) if state.scored_properties else 0}")
            
            if not state.final_recommendations and not state.scored_properties:
                # No recommendations found
                suggestions = self._generate_search_suggestions(state.user_preferences)
                from src.agents.schemas.recommendation_schemas import RECOMMENDATION_TEMPLATES
                response = RecommendationResponse(
                    success=False,
                    recommendations=[],
                    formatted_message=RECOMMENDATION_TEMPLATES["no_results"].format(
                        suggestions="\n".join(f"• {s}" for s in suggestions)
                    ),
                    total_found=0,
                    suggestions=suggestions,
                    workflow_metadata={
                        "agent_name": state.agent_name,
                        "workflow_id": state.workflow_id,
                        "recommendation_types": [rt.value for rt in state.request.recommendation_types] if state.request else [],
                        "properties_analyzed": len(state.properties) if state.properties else 0,
                        "execution_time": (datetime.now() - state.created_at).total_seconds() if state.created_at else 0
                    }
                )
                state.response = response
                logger.info("Set error response")
                return state
            
            # Format successful response
            recommendations = state.final_recommendations or state.scored_properties
            logger.info(f"Formatting successful response with {len(recommendations)} recommendations")
            
            try:
                formatted_message = self._format_recommendations_message(recommendations)
            except Exception as e:
                logger.error(f"Error formatting recommendations message: {e}")
                formatted_message = f"Found {len(recommendations)} property recommendations for you."
            
            response = RecommendationResponse(
                success=True,
                recommendations=recommendations,
                formatted_message=formatted_message,
                total_found=len(state.properties) if state.properties else 0,
                suggestions=[],
                workflow_metadata={
                    "agent_name": state.agent_name,
                    "workflow_id": state.workflow_id,
                    "recommendation_types": [rt.value for rt in state.request.recommendation_types] if state.request else [],
                    "properties_analyzed": len(state.properties) if state.properties else 0,
                    "execution_time": (datetime.now() - state.last_activity).total_seconds() if state.last_activity else 0
                }
            )
            
            state.response = response
            
            logger.info(
                "Response formatted successfully",
                user_id=state.user_id,
                recommendations_count=len(state.final_recommendations)
            )
            
            return state
        
        except Exception as e:
            state.error_message = f"Failed to format response: {str(e)}"
            state.current_step = "handle_error"
            state.error_count += 1
            return state
    
    async def _handle_error(self, state: RecommendationAgentState) -> RecommendationAgentState:
        """Handle workflow errors"""
        error_msg = state.error_message or "Unknown error occurred"
        
        logger.error(
            "Workflow error",
            user_id=state.user_id,
            error=error_msg,
            step=state.current_step,
            error_count=state.error_count
        )
        
        from src.agents.schemas.recommendation_schemas import RECOMMENDATION_TEMPLATES
        state.response = RecommendationResponse(
            success=False,
            recommendations=[],
            formatted_message=RECOMMENDATION_TEMPLATES["error"],
            total_found=0,
            error_message=error_msg,
            workflow_metadata={
                "error_step": state.current_step,
                "error_count": state.error_count,
                "agent_name": state.agent_name,
                "workflow_id": state.workflow_id
            }
        )
        
        return state
    
    # CONDITIONAL ROUTING METHODS
    
    def _should_continue_after_data_load(self, state: RecommendationAgentState) -> str:
        """Determine next step after loading user data"""
        if state.error_message:
            return "error"
        return "continue"
    
    def _should_continue_after_analysis(self, state: RecommendationAgentState) -> str:
        """Determine next step after analyzing preferences"""
        if state.error_message:
            return "error"
        return "continue"
    
    def _should_continue_after_fetch(self, state: RecommendationAgentState) -> str:
        """Determine next step after fetching properties"""
        if state.error_message:
            return "error"
        if not state.properties:
            return "no_properties"
        return "continue"
    
    def _should_continue_after_scoring(self, state: RecommendationAgentState) -> str:
        """Determine next step after scoring properties"""
        if state.error_message:
            return "error"
        return "continue"
    
    # HELPER METHODS
    
    async def _analyze_user_behavior(
        self,
        search_history: List[Dict[str, Any]],
        viewed_properties: List[int]
    ) -> "UserBehaviorAnalysis":
        """Analyze user behavior patterns - FIXED WITH STRING LITERAL"""
        try:
            # Analyze property types from search history
            property_types = []
            price_ranges = []
            locations = []
            
            for search in search_history:
                filters = search.get('filters', {})
                if 'property_type' in filters:
                    property_types.append(filters['property_type'])
                if 'min_price' in filters or 'max_price' in filters:
                    price_ranges.append({
                        'min': filters.get('min_price'),
                        'max': filters.get('max_price')
                    })
                if 'location' in filters:
                    locations.append(filters['location'])
            
            # Calculate preferred types (most common)
            preferred_property_types = []
            if property_types:
                from collections import Counter
                type_counts = Counter(property_types)
                preferred_property_types = [
                    ptype for ptype, _ in type_counts.most_common(3)
                ]
            
            # Calculate average price range
            average_budget_min = None
            average_budget_max = None
            if price_ranges:
                min_prices = [pr['min'] for pr in price_ranges if pr.get('min')]
                max_prices = [pr['max'] for pr in price_ranges if pr.get('max')]
                
                if min_prices:
                    average_budget_min = sum(min_prices) / len(min_prices)
                if max_prices:
                    average_budget_max = sum(max_prices) / len(max_prices)
            
            # Calculate preferred locations
            preferred_locations = []
            if locations:
                from collections import Counter
                location_counts = Counter(locations)
                preferred_locations = [
                    loc for loc, _ in location_counts.most_common(3)
                ]
            
            # Create behavior analysis with all data at once
            behavior = UserBehaviorAnalysis(
                search_frequency=len(search_history),
                last_activity=datetime.now() if search_history else None,
                preferred_property_types=preferred_property_types,
                average_budget_max=average_budget_max,
                preferred_locations=preferred_locations
            )
            
            return behavior
        
        except Exception as e:
            logger.error(f"Error analyzing user behavior: {e}")
            # Return minimal behavior analysis with correct field names from schema
            try:
                return UserBehaviorAnalysis(
                    search_frequency=len(search_history),
                    last_activity=datetime.now() if search_history else None,
                    most_viewed_property_types=preferred_property_types[:3],  # Use schema field name
                    preferred_locations=preferred_locations[:3]
                )
            except Exception as e2:
                logger.error(f"Error creating minimal behavior analysis: {e2}")
                # Return absolute minimal analysis
                return UserBehaviorAnalysis(
                    search_frequency=len(search_history),
                    last_activity=datetime.now() if search_history else None
                )
    
    async def _extract_user_preferences(
        self,
        search_history: List[Dict[str, Any]],
        viewed_properties: List[int],
        custom_criteria: Dict[str, Any]
    ) -> UserPreferences:
        """Extract user preferences from history and criteria"""
        try:
            # Initialize preference data
            preference_data = {}
            
            # Apply custom criteria
            if custom_criteria:
                for key, value in custom_criteria.items():
                    preference_data[key] = value
            
            # Extract from search history
            if search_history:
                recent_searches = search_history[-5:]  # Last 5 searches
                property_types = []
                min_prices = []
                max_prices = []
                min_bedrooms_list = []
                min_bathrooms_list = []
                
                for search in recent_searches:
                    filters = search.get('filters', {})
                    
                    # Collect preference patterns
                    if 'property_type' in filters:
                        property_types.append(filters['property_type'])
                    
                    if 'min_price' in filters:
                        min_prices.append(filters['min_price'])
                    
                    if 'max_price' in filters:
                        max_prices.append(filters['max_price'])
                    
                    if 'min_bedrooms' in filters:
                        min_bedrooms_list.append(filters['min_bedrooms'])
                    
                    if 'min_bathrooms' in filters:
                        min_bathrooms_list.append(filters['min_bathrooms'])
                
                # Set most common values
                if property_types:
                    preference_data['property_types'] = list(set(property_types))
                    preference_data['property_type'] = property_types[-1]  # Most recent
                
                if min_prices:
                    preference_data['min_price'] = min(min_prices)
                
                if max_prices:
                    preference_data['max_price'] = max(max_prices)
                
                if min_bedrooms_list:
                    preference_data['min_bedrooms'] = min(min_bedrooms_list)
                
                if min_bathrooms_list:
                    preference_data['min_bathrooms'] = min(min_bathrooms_list)
            
            # Create preferences with all data at once
            preferences = UserPreferences(**preference_data)
            return preferences
        
        except Exception as e:
            logger.error(f"Error extracting preferences: {e}")
            return UserPreferences()
    
    def _build_search_filters(
        self,
        preferences: UserPreferences,
        request: RecommendationRequest
    ) -> SearchFilters:
        """Build search filters from user preferences"""
        filters = SearchFilters()
        
        # Apply property type preference
        if preferences.property_types:
            filters.property_type = preferences.property_types[0]  # Use first preferred type
        
        # Apply budget preferences
        if preferences.budget and preferences.budget.min_price:
            filters.min_price = preferences.budget.min_price
        
        if preferences.budget and preferences.budget.max_price:
            filters.max_price = preferences.budget.max_price
        
        # Apply location preferences
        if preferences.location and preferences.location.preferred_cities:
            filters.city = preferences.location.preferred_cities[0]  # Use first preferred city
        
        # Apply bedroom preferences
        if preferences.min_bedrooms:
            filters.min_bedrooms = preferences.min_bedrooms
        
        # Apply bathroom preferences  
        if preferences.min_bathrooms:
            filters.min_bathrooms = int(preferences.min_bathrooms)  # Convert float to int
        
        # Apply square footage preferences
        if preferences.min_square_feet:
            filters.min_sqft = preferences.min_square_feet
        
        if preferences.max_square_feet:
            filters.max_sqft = preferences.max_square_feet
        
        # Apply custom criteria from request
        for key, value in request.custom_criteria.items():
            if hasattr(filters, key):
                setattr(filters, key, value)
        
        # Ensure we have reasonable pagination defaults
        filters.page = 1
        filters.page_size = min(request.max_results * 3, 50)  # Fetch more for better scoring
        filters.detail = "full"
        
        logger.debug(
            "Search filters built",
            filters=filters.model_dump(),
            preferences_property_types=preferences.property_types,
            preferences_budget=preferences.budget.model_dump() if preferences.budget else None,
            preferences_location=preferences.location.model_dump() if preferences.location else None
        )
        
        return filters
    
    def _calculate_property_score(
        self,
        property_data: Union[Listing, ListingSimple],
        preferences: UserPreferences,
        behavior_analysis: Optional["UserBehaviorAnalysis"] = None
    ) -> float:
        """Calculate base compatibility score for a property"""
        score = 0.0
        max_score = 0.0
        
        # Price compatibility
        prop_price = 0
        if hasattr(property_data, 'list_price') and property_data.list_price:
            try:
                prop_price = float(property_data.list_price)
            except (ValueError, TypeError):
                prop_price = 0
        elif hasattr(property_data, 'listing_price') and property_data.listing_price:
            try:
                prop_price = float(property_data.listing_price)
            except (ValueError, TypeError):
                prop_price = 0
        
        if preferences.budget and (preferences.budget.min_price or preferences.budget.max_price):
            max_score += 0.3
            min_price = float(preferences.budget.min_price) if preferences.budget.min_price else 0
            max_price = float(preferences.budget.max_price) if preferences.budget.max_price else float('inf')
            
            if min_price <= prop_price <= max_price:
                score += 0.3
            else:
                # Partial score for close matches
                if prop_price < min_price and min_price > 0:
                    ratio = prop_price / min_price
                elif prop_price > max_price and prop_price > 0:
                    ratio = max_price / prop_price
                else:
                    ratio = 0
                score += 0.3 * max(0, ratio - 0.2)  # Penalty for being outside range
        
        # Property type compatibility
        if preferences.property_types:
            max_score += 0.2
            prop_type = ''
            # Try multiple property type fields
            if hasattr(property_data, 'property_type') and property_data.property_type:
                prop_type = property_data.property_type.lower()
            elif hasattr(property_data, 'type') and property_data.type:
                prop_type = property_data.type.lower()
            elif hasattr(property_data, 'details') and property_data.details and hasattr(property_data.details, 'property_type'):
                prop_type = property_data.details.property_type.lower()
            
            if prop_type and any(ptype.lower() in prop_type for ptype in preferences.property_types):
                score += 0.2
        
        # Location compatibility
        if preferences.location and preferences.location.preferred_cities:
            max_score += 0.2
            prop_location = ''
            if hasattr(property_data, 'address') and property_data.address:
                city = getattr(property_data.address, 'city', '')
                state = getattr(property_data.address, 'state', '')
                prop_location = f"{city} {state}".lower()
            
            if prop_location and any(city.lower() in prop_location for city in preferences.location.preferred_cities):
                score += 0.2
            elif prop_location and any(any(word in prop_location for word in city.lower().split()) for city in preferences.location.preferred_cities):
                score += 0.1  # Partial match
        
        # Bedroom compatibility
        if preferences.min_bedrooms:
            max_score += 0.15
            prop_bedrooms = 0
            # Try multiple bedroom fields
            if hasattr(property_data, 'details') and property_data.details and hasattr(property_data.details, 'num_bedrooms'):
                prop_bedrooms = property_data.details.num_bedrooms or 0
            elif hasattr(property_data, 'bedrooms') and property_data.bedrooms:
                prop_bedrooms = property_data.bedrooms
            
            if prop_bedrooms >= preferences.min_bedrooms:
                score += 0.15
            elif prop_bedrooms > 0 and abs(prop_bedrooms - preferences.min_bedrooms) == 1:
                score += 0.1  # Close match
        
        # Bathroom compatibility
        if preferences.min_bathrooms:
            max_score += 0.15
            prop_bathrooms = 0
            # Try multiple bathroom fields
            if hasattr(property_data, 'details') and property_data.details and hasattr(property_data.details, 'num_bathrooms'):
                prop_bathrooms = property_data.details.num_bathrooms or 0
            elif hasattr(property_data, 'bathrooms') and property_data.bathrooms:
                prop_bathrooms = property_data.bathrooms
            
            if prop_bathrooms >= preferences.min_bathrooms:
                score += 0.15
            elif prop_bathrooms > 0 and abs(prop_bathrooms - preferences.min_bathrooms) <= 1:
                score += 0.1  # Close match
        
        # Normalize score
        if max_score > 0:
            return score / max_score
        else:
            return 0.5  # Default score when no preferences
    
    def _calculate_type_specific_score(
        self,
        property_data: Union[Listing, ListingSimple],
        recommendation_type: RecommendationType,
        preferences: UserPreferences,
        behavior_analysis: Optional["UserBehaviorAnalysis"] = None
    ) -> float:
        """Calculate recommendation type specific score"""
        
        if recommendation_type == RecommendationType.BUDGET_OPTIMIZED:
            # Score based on value for money
            price = 0
            if hasattr(property_data, 'list_price') and property_data.list_price:
                try:
                    price = float(property_data.list_price)
                except (ValueError, TypeError):
                    price = 0
            elif hasattr(property_data, 'listing_price') and property_data.listing_price:
                try:
                    price = float(property_data.listing_price)
                except (ValueError, TypeError):
                    price = 0
            
            if price == 0:
                return 0.0
            
            # Consider property features vs price
            features_score = 0.0
            
            # Bedrooms
            bedrooms = 0
            if hasattr(property_data, 'details') and property_data.details and hasattr(property_data.details, 'num_bedrooms'):
                bedrooms = property_data.details.num_bedrooms or 0
            elif hasattr(property_data, 'bedrooms') and property_data.bedrooms:
                bedrooms = property_data.bedrooms
            
            if bedrooms > 0:
                features_score += bedrooms * 0.1
            
            # Bathrooms
            bathrooms = 0
            if hasattr(property_data, 'details') and property_data.details and hasattr(property_data.details, 'num_bathrooms'):
                bathrooms = property_data.details.num_bathrooms or 0
            elif hasattr(property_data, 'bathrooms') and property_data.bathrooms:
                bathrooms = property_data.bathrooms
            
            if bathrooms > 0:
                features_score += bathrooms * 0.1
            
            # Parking (if available in details)
            if hasattr(property_data, 'details') and property_data.details:
                if hasattr(property_data.details, 'parking') and property_data.details.parking:
                    features_score += 0.1
            
            # Higher features/price ratio = better budget option
            value_ratio = features_score / (price / 100000) if price > 0 else 0
            return min(value_ratio, 1.0)
        
        elif recommendation_type == RecommendationType.LOCATION_BASED:
            # Score based on location desirability
            location = ''
            if hasattr(property_data, 'address') and property_data.address:
                city = getattr(property_data.address, 'city', '')
                state = getattr(property_data.address, 'state', '')
                location = f"{city} {state}".lower()
            
            # Boost score for properties in preferred locations
            if behavior_analysis and hasattr(behavior_analysis, 'preferred_locations') and behavior_analysis.preferred_locations:
                for pref_loc in behavior_analysis.preferred_locations:
                    if pref_loc.lower() in location:
                        return 0.9
            
            # Default location scoring based on common desirable keywords
            desirable_keywords = ['center', 'downtown', 'metro', 'station', 'park', 'school']
            location_score = sum(0.1 for keyword in desirable_keywords if keyword in location)
            return min(location_score, 1.0)
        
        elif recommendation_type == RecommendationType.SIMILAR_TO_VIEWED:
            # Score based on similarity to previously viewed properties
            # This would require more complex similarity calculations
            # For now, return a default score
            return 0.7
        
        else:  # PREFERENCE_BASED (default)
            # Use the base compatibility score
            return self._calculate_property_score(property_data, preferences, behavior_analysis)
    
    def _combine_scores(self, base_score: float, type_scores: Dict[str, float]) -> float:
        """Combine base score with type-specific scores"""
        if not type_scores:
            return base_score
        
        # Weight: 60% base score, 40% average type scores
        avg_type_score = sum(type_scores.values()) / len(type_scores)
        return (base_score * 0.6) + (avg_type_score * 0.4)
    
    def _generate_score_reasoning(
        self,
        property_data: Union[Listing, ListingSimple],
        base_score: float,
        type_scores: Dict[str, float],
        preferences: UserPreferences
    ) -> str:
        """Generate reasoning for the property score"""
        reasons = []
        
        if base_score > 0.8:
            reasons.append("Excellent match for your preferences")
        elif base_score > 0.6:
            reasons.append("Good match for your preferences")
        elif base_score > 0.4:
            reasons.append("Moderate match for your preferences")
        else:
            reasons.append("Partial match for your preferences")
        
        # Add specific matching criteria
        prop_type = ''
        if hasattr(property_data, 'type') and property_data.type:
            prop_type = property_data.type
        elif hasattr(property_data, 'property_type') and property_data.property_type:
            prop_type = property_data.property_type
        elif hasattr(property_data, 'property_class') and property_data.property_class:
            prop_type = property_data.property_class
        
        if preferences.property_type and prop_type.lower() == preferences.property_type.lower():
            reasons.append(f"Matches your preferred {preferences.property_type}")
        
        prop_location = ''
        if hasattr(property_data, 'address') and property_data.address and hasattr(property_data.address, 'city'):
            prop_location = property_data.address.city or ''
        
        if preferences.location and preferences.location.preferred_cities and prop_location:
            if any(city.lower() in prop_location.lower() for city in preferences.location.preferred_cities):
                reasons.append(f"Located in your preferred area")
        
        return "; ".join(reasons)
    
    async def _generate_recommendation_explanation(
        self,
        property_data: Union[Listing, ListingSimple],
        score_reasoning: str,
        preferences: UserPreferences,
        recommendation_types: List[RecommendationType]
    ) -> str:
        """Generate AI-powered explanation for recommendation"""
        try:
            # Build prompt for explanation
            prompt = f"""
            Generate a brief, personalized explanation for why this property is recommended:
            
            Property: {getattr(property_data, 'title', 'Property')}
            Location: {getattr(property_data, 'location', 'N/A')}
            Price: ${getattr(property_data, 'listing_price', 0) or 0:,}
            Bedrooms: {getattr(property_data, 'bedrooms', 'N/A') or 'N/A'}
            Bathrooms: {getattr(property_data, 'bathrooms', 'N/A') or 'N/A'}
            
            User Preferences:
            - Property Types: {getattr(preferences, 'property_types', []) if preferences else []}
            - Location: {getattr(preferences, 'location', 'Any') if preferences else 'Any'}
            - Budget: ${(preferences.budget.min_price if preferences and preferences.budget and preferences.budget.min_price else 0):,} - ${(preferences.budget.max_price if preferences and preferences.budget and preferences.budget.max_price else 'No limit')}
            - Bedrooms: {getattr(preferences, 'min_bedrooms', 'Any') if preferences else 'Any'}
            
            Recommendation Types: {[rt.value for rt in recommendation_types]}
            Score Reasoning: {score_reasoning}
            
            Provide a 1-2 sentence explanation focusing on the key matching factors.
            """
            
            # Use AI to generate explanation
            response = await self.llm.ainvoke([HumanMessage(content=prompt)])
            return response.content.strip()
        
        except Exception as e:
            logger.error(f"Error generating AI explanation: {e}")
            return score_reasoning
    
    def _extract_match_criteria(
        self,
        property_data: Union[Listing, ListingSimple],
        preferences: UserPreferences
    ) -> List[str]:
        """Extract matching criteria for the property"""
        criteria = []
        
        prop_type = ''
        if hasattr(property_data, 'type') and property_data.type:
            prop_type = property_data.type
        elif hasattr(property_data, 'property_type') and property_data.property_type:
            prop_type = property_data.property_type
        elif hasattr(property_data, 'property_class') and property_data.property_class:
            prop_type = property_data.property_class
        
        if preferences.property_type and prop_type.lower() == preferences.property_type.lower():
            criteria.append(f"Property Type: {preferences.property_type}")
        
        prop_location = ''
        if hasattr(property_data, 'address') and property_data.address and hasattr(property_data.address, 'city'):
            prop_location = property_data.address.city or ''
        
        if preferences.location and preferences.location.preferred_cities and prop_location:
            if any(city.lower() in prop_location.lower() for city in preferences.location.preferred_cities):
                criteria.append(f"Location: {prop_location}")
        
        prop_price = 0
        if hasattr(property_data, 'list_price') and property_data.list_price:
            try:
                prop_price = float(property_data.list_price)
            except (ValueError, TypeError):
                prop_price = 0
        
        # Price scoring - access through budget field
        min_price = None
        max_price = None
        if preferences.budget:
            min_price = preferences.budget.min_price
            max_price = preferences.budget.max_price
        elif hasattr(preferences, 'min_price'):
            min_price = preferences.min_price
        elif hasattr(preferences, 'max_price'):
            max_price = preferences.max_price
            
        if min_price and max_price and min_price <= prop_price <= max_price:
            criteria.append(f"Budget: ${float(min_price):,.0f} - ${float(max_price):,.0f}")
        
        if preferences.min_bedrooms and property_data.get('bedrooms') == preferences.min_bedrooms:
            criteria.append(f"Bedrooms: {preferences.min_bedrooms}")
        
        if preferences.min_bathrooms and property_data.get('bathrooms') == preferences.min_bathrooms:
            criteria.append(f"Bathrooms: {preferences.min_bathrooms}")
        
        return criteria
    
    def _generate_search_suggestions(self, preferences: UserPreferences) -> List[str]:
        """Generate search suggestions when no recommendations found"""
        suggestions = [
            "Try expanding your budget range",
            "Consider different property types",
            "Look in nearby areas or neighborhoods",
            "Adjust bedroom/bathroom requirements",
            "Check if filters are too restrictive"
        ]
        
        return suggestions[:3]  # Return top 3 suggestions
    
    def _format_recommendations_message(self, recommendations: List[PropertyRecommendation]) -> str:
        """Format recommendations into a user-friendly message"""
        if not recommendations:
            return "No recommendations found."
        
        from src.agents.schemas.recommendation_schemas import RECOMMENDATION_TEMPLATES
        message_parts = [RECOMMENDATION_TEMPLATES["success"].split('\n\n')[0]]  # Get header
        
        for i, rec in enumerate(recommendations, 1):
            property_obj = rec.property
            
            # Extract property information
            title = f"Property #{property_obj.id}" if hasattr(property_obj, 'id') else f"Property {i}"
            location = "Location not specified"
            if hasattr(property_obj, 'address') and property_obj.address:
                if hasattr(property_obj.address, 'city') and property_obj.address.city:
                    location = property_obj.address.city
            
            price = 0
            if hasattr(property_obj, 'listing_price') and property_obj.listing_price:
                try:
                    price = float(property_obj.listing_price)
                except (ValueError, TypeError):
                    price = 0
            
            bedrooms = getattr(property_obj, 'bedrooms', '?') or '?'
            bathrooms = getattr(property_obj, 'bathrooms', '?') or '?'
            
            message_parts.append(
                f"🏠 **{i}. {title}**\n"
                f"📍 {location}\n"
                f"💰 ${price:,.0f}\n"
                f"🛏️ {bedrooms} bed • 🚿 {bathrooms} bath\n"
                f"   Match Score: {rec.score:.0%} • {rec.reasoning}"
            )
        
        return "\n\n".join(message_parts)
    
    def _create_error_response(self, error_message: str) -> RecommendationResponse:
        """Create error response"""
        from src.agents.schemas.recommendation_schemas import RECOMMENDATION_TEMPLATES
        return RecommendationResponse(
            success=False,
            recommendations=[],
            formatted_message=RECOMMENDATION_TEMPLATES["error"],
            total_found=0,
            error_message=error_message,
            workflow_metadata={"error": True}
        )
    
    # USER PREFERENCE MANAGEMENT
    
    async def update_user_preferences(
        self,
        user_id: int,
        preferences: Dict[str, Any]
    ) -> bool:
        """Update user preferences based on feedback"""
        try:
            # This would typically update preferences in the session manager
            # For now, we'll just log the update
            logger.info(
                "User preferences updated",
                user_id=user_id,
                preferences=preferences
            )
            return True
        
        except Exception as e:
            logger.error(f"Error updating user preferences: {e}")
            return False
    
    async def get_recommendation_feedback(
        self,
        user_id: int,
        property_id: int,
        feedback_type: str,
        feedback_value: Any = None
    ) -> bool:
        """Process user feedback on recommendations"""
        try:
            logger.info(
                "Recommendation feedback received",
                user_id=user_id,
                property_id=property_id,
                feedback_type=feedback_type,
                feedback_value=feedback_value
            )
            
            # This would typically:
            # 1. Store feedback in database
            # 2. Update user preference learning model
            # 3. Adjust future recommendation algorithms
            
            return True
        
        except Exception as e:
            logger.error(f"Error processing recommendation feedback: {e}")
            return False

    # Required abstract method implementations from BasePropertyAgent
    
    async def process_request(
        self, 
        user_message: str, 
        user_state: BotUserState,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user request for property recommendations
        
        Args:
            user_message: User's input message
            user_state: Current user state and session data
            context: Additional context information
            
        Returns:
            Dictionary containing response and updated state
        """
        try:
            logger.info(
                "Processing recommendation request",
                user_id=user_state.user_id,
                message=user_message
            )
            
            # Generate recommendations based on user state and preferences
            response = await self.generate_recommendations(
                user_id=user_state.user_id,
                chat_id=user_state.user_id  # Use user_id as chat_id for simplicity
            )
            
            return {
                "success": response.success,
                "message": response.formatted_message,
                "recommendations": response.recommendations,
                "total_found": response.total_found,
                "agent": self.agent_name
            }
            
        except Exception as e:
            logger.error(f"Error processing recommendation request: {e}")
            return {
                "success": False,
                "message": "Sorry, I encountered an error while generating recommendations. Please try again.",
                "error": str(e),
                "agent": self.agent_name
            }

    def _calculate_confidence(self, property_data, base_score, type_scores) -> float:
        """Calculate confidence score based on data completeness and score consistency"""
        try:
            # Base confidence from data completeness
            data_completeness = 0.0
            total_fields = 0
            filled_fields = 0
            
            for field in ['listing_price', 'bedrooms', 'bathrooms', 'list_date']:
                total_fields += 1
                if hasattr(property_data, field) and getattr(property_data, field) is not None:
                    filled_fields += 1
            
            if total_fields > 0:
                data_completeness = filled_fields / total_fields
            
            # Score consistency (how close the scores are to each other)
            score_consistency = 1.0
            if type_scores and len(type_scores) > 1:
                scores = list(type_scores.values())
                if scores:
                    avg_score = sum(scores) / len(scores)
                    variance = sum((s - avg_score) ** 2 for s in scores) / len(scores)
                    score_consistency = max(0.0, 1.0 - variance)
            
            # Combine factors
            confidence = (data_completeness * 0.6 + score_consistency * 0.4)
            return max(0.1, min(1.0, confidence))  # Ensure within bounds
            
        except Exception:
            return 0.5  # Default confidence
    
    def _extract_matching_criteria(self, property_data, user_preferences) -> List[str]:
        """Extract criteria that match between property and user preferences"""
        criteria = []
        try:
            if user_preferences and hasattr(user_preferences, 'budget') and user_preferences.budget:
                if hasattr(property_data, 'listing_price') and property_data.listing_price:
                    price = float(property_data.listing_price)
                    if user_preferences.budget.min_price and price >= user_preferences.budget.min_price:
                        criteria.append("Price range (minimum)")
                    if user_preferences.budget.max_price and price <= user_preferences.budget.max_price:
                        criteria.append("Price range (maximum)")
            
            if hasattr(property_data, 'bedrooms') and property_data.bedrooms:
                criteria.append(f"{property_data.bedrooms} bedrooms")
            
            if hasattr(property_data, 'bathrooms') and property_data.bathrooms:
                criteria.append(f"{property_data.bathrooms} bathrooms")
                
            if hasattr(property_data, 'property_class') and property_data.property_class:
                criteria.append(f"Property class: {property_data.property_class}")
            
        except Exception:
            criteria.append("Basic property match")
        
        return criteria if criteria else ["Basic property match"]
    
    def _extract_potential_concerns(self, property_data, user_preferences) -> List[str]:
        """Extract potential concerns or mismatches"""
        concerns = []
        try:
            if user_preferences and hasattr(user_preferences, 'budget') and user_preferences.budget:
                if hasattr(property_data, 'listing_price') and property_data.listing_price:
                    price = float(property_data.listing_price)
                    if user_preferences.budget.max_price and price > user_preferences.budget.max_price:
                        concerns.append("Above budget")
                    elif user_preferences.budget.min_price and price < user_preferences.budget.min_price:
                        concerns.append("Below minimum price range")
            
            if hasattr(property_data, 'status') and property_data.status:
                if property_data.status.lower() not in ['active', 'available']:
                    concerns.append(f"Status: {property_data.status}")
            
        except Exception:
            pass
        
        return concerns

    def get_capabilities(self) -> List[str]:
        """
        Get list of capabilities this agent provides
        
        Returns:
            List of capability strings
        """
        return [
            "personalized_property_recommendations",
            "user_preference_analysis", 
            "property_scoring_and_ranking",
            "budget_optimization",
            "location_based_filtering",
            "behavior_analysis",
            "recommendation_explanations",
            "search_pattern_learning"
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
        # Keywords that indicate recommendation requests
        recommendation_keywords = [
            "recommend", "suggest", "show me", "find me", "what about",
            "similar", "like this", "based on", "preferences",
            "best for me", "matching", "perfect", "ideal"
        ]
        
        message_lower = user_message.lower()
        
        # Check for direct recommendation intent
        if intent and "recommend" in intent.lower():
            return 0.9
        
        # Check for recommendation keywords
        keyword_matches = sum(1 for keyword in recommendation_keywords 
                             if keyword in message_lower)
        
        if keyword_matches > 0:
            return min(0.8, 0.3 + (keyword_matches * 0.1))
        
        # Check for context indicating recommendations (after search, etc.)
        context_indicators = ["based on my", "considering my", "given my"]
        context_matches = sum(1 for indicator in context_indicators 
                             if indicator in message_lower)
        
        if context_matches > 0:
            return 0.6
        
        return 0.1  # Low baseline confidence
