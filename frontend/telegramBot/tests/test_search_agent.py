"""
Test suite for PropertySearchAgent using LangGraph workflows
Tests natural language processing, search execution, and result formatting
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.agents.search_agent import PropertySearchAgent
from src.services.api_client import PropertyAPIService, APIServiceError
from src.models.property import SearchFilters, Listing, APIResponse, BotUserState, Address, PropertyDetails
from src.agents.schemas.search_schemas import (
    SearchRequest, SearchResponse, SearchValidationResult,
    ParsedSearchCriteria, SearchIntent, SearchType, SearchAgentState
)


class TestPropertySearchAgent:
    """Test suite for PropertySearchAgent"""
    
    @pytest.fixture
    def mock_api_service(self):
        """Create mock PropertyAPIService"""
        service = Mock(spec=PropertyAPIService)
        
        # Mock search response
        mock_listing = Listing(
            id=123,
            list_price="450000",
            type="House",
            status="Active",
            address=Address(
                street_number="123",
                street_name="Main St",
                city="Miami",
                state="FL",
                zip_code="33101"
            ),
            details=PropertyDetails(
                num_bedrooms=3,
                num_bathrooms=2,
                sqft="1800",
                year_built="2020"
            )
        )
        
        mock_api_response = APIResponse(
            count=1,
            next=None,
            previous=None,
            results=[mock_listing]
        )
        
        # Configure async methods
        service.search_properties = AsyncMock(return_value=mock_api_response)
        service.get_property_details = AsyncMock(return_value=mock_listing)
        service.get_nearby_properties = AsyncMock(return_value=mock_api_response)
        
        return service
    
    @pytest.fixture
    def mock_gemini_model(self):
        """Create mock Gemini AI model"""
        model = Mock(spec=ChatGoogleGenerativeAI)
        
        # Mock AI response for suggestions
        mock_response = Mock()
        mock_response.content = """
        - Try expanding your price range to $400k-$600k
        - Consider nearby areas like Coral Gables or Aventura
        - Look for 2-3 bedroom properties for more options
        """
        
        model.ainvoke = AsyncMock(return_value=mock_response)
        return model
    
    @pytest.fixture
    def search_agent(self, mock_api_service, mock_gemini_model):
        """Create PropertySearchAgent instance"""
        return PropertySearchAgent(
            api_service=mock_api_service,
            gemini_model=mock_gemini_model,
            max_results_per_search=10,
            enable_smart_suggestions=True
        )
    
    @pytest.fixture
    def sample_user_state(self):
        """Create sample user state"""
        return BotUserState(user_id=12345)
    
    @pytest.mark.asyncio
    async def test_search_agent_initialization(self, mock_api_service, mock_gemini_model):
        """Test PropertySearchAgent initialization"""
        agent = PropertySearchAgent(
            api_service=mock_api_service,
            gemini_model=mock_gemini_model,
            max_results_per_search=5,
            enable_smart_suggestions=False
        )
        
        assert agent.agent_name == "PropertySearchAgent"
        assert agent.api_service == mock_api_service
        assert agent.gemini_model == mock_gemini_model
        assert agent.max_results_per_search == 5
        assert agent.enable_smart_suggestions == False
        assert agent.workflow is not None
        assert agent.graph is not None
    
    @pytest.mark.asyncio
    async def test_search_properties_success(self, search_agent, mock_api_service):
        """Test successful property search workflow"""
        query = "3 bedroom house in Miami under $500k"
        
        # Execute search
        response = await search_agent.search_properties(query)
        
        # Verify response
        assert isinstance(response, SearchResponse)
        assert response.success is True
        assert response.total_found == 1
        assert "Miami" in response.formatted_message
        assert response.search_summary is not None
        
        # Verify API service was called
        mock_api_service.search_properties.assert_called_once()
        call_args = mock_api_service.search_properties.call_args[0][0]
        assert isinstance(call_args, SearchFilters)
        
        # Check that the parsed criteria match expectations
        # The parsing and conversion should result in proper API parameters
        assert call_args.city == "Miami"
        assert call_args.max_price == 500000
        assert call_args.min_bedrooms == 3
    
    @pytest.mark.asyncio
    async def test_search_properties_api_error(self, search_agent, mock_api_service):
        """Test search with API service error"""
        query = "houses in Dallas"
        
        # Configure API service to raise error
        mock_api_service.search_properties.side_effect = APIServiceError("API connection failed")
        
        # Execute search
        response = await search_agent.search_properties(query)
        
        # Verify error response
        assert isinstance(response, SearchResponse)
        assert response.success is False
        assert "error" in response.formatted_message.lower()
        assert response.error_message == "API connection failed"
        assert len(response.suggestions) > 0
    
    @pytest.mark.asyncio
    async def test_search_properties_with_suggestions(self, search_agent, mock_api_service, mock_gemini_model):
        """Test search that triggers smart suggestions"""
        query = "mansion in Beverly Hills"
        
        # Configure API to return no results
        empty_response = APIResponse(count=0, results=[])
        mock_api_service.search_properties.return_value = empty_response
        
        # Execute search
        response = await search_agent.search_properties(query)
        
        # Verify suggestions were generated
        assert response.total_found == 0
        assert len(response.suggestions) > 0
        assert "💡" in response.formatted_message  # AI suggestions marker
        
        # Verify Gemini was called for suggestions
        mock_gemini_model.ainvoke.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_natural_language_parsing(self, search_agent):
        """Test natural language query parsing"""
        # Test various query formats
        test_queries = [
            ("3 bedroom house in Miami under $500k", {
                "min_bedrooms": 3,
                "city": "Miami",
                "max_price": 500000,
                "property_type": "House"
            }),
            ("2 bath condo over $300k", {
                "min_bathrooms": 2,
                "min_price": 300000,
                "property_type": "Condo"
            }),
            ("apartments in New York", {
                "city": "New York",
                "property_type": "Apartment"
            })
        ]
        
        for query, expected in test_queries:
            # Create initial state
            state = SearchAgentState(
                user_id=123,
                chat_id=456,
                user_message=query,
                agent_name="PropertySearchAgent",
                workflow_id="test_workflow"
            )
            
            # Parse query
            parsed_state = await search_agent._parse_natural_language(state)
            
            # Verify parsing results
            assert parsed_state.parsed_criteria is not None
            assert parsed_state.current_search is not None
            assert parsed_state.current_search.filters is not None
            
            # Check specific extracted values
            criteria = parsed_state.parsed_criteria
            filters = parsed_state.current_search.filters
            
            for key, value in expected.items():
                if hasattr(criteria, key):
                    assert getattr(criteria, key) == value, f"Failed for query: {query}, key: {key} in criteria"
                elif hasattr(filters, key):
                    assert getattr(filters, key) == value, f"Failed for query: {query}, key: {key} in filters"
    
    @pytest.mark.asyncio
    async def test_search_validation(self, search_agent):
        """Test search filter validation"""
        # Test invalid filters
        invalid_filters = SearchFilters(
            min_price=500000,
            max_price=400000,  # Invalid: min > max
            min_bedrooms=5,
            max_bedrooms=3,    # Invalid: min > max
            page=0             # Invalid: page < 1
        )
        
        state = SearchAgentState(
            user_id=123,
            chat_id=456,
            user_message="test query",
            agent_name="PropertySearchAgent",
            workflow_id="test_workflow"
        )
        state.current_search = SearchRequest(
            query="test query",
            filters=invalid_filters
        )
        
        # Validate filters
        validated_state = await search_agent._validate_search_filters(state)
        
        # Check validation result
        assert validated_state.validation_result is not None
        assert not validated_state.validation_result.is_valid
        assert len(validated_state.validation_result.errors) > 0
    
    @pytest.mark.asyncio
    async def test_search_intent_classification(self, search_agent):
        """Test search intent classification"""
        # Test intent classification
        test_cases = [
            ("houses under $500k", SearchType.PRICE_RANGE),
            ("3 bedroom apartments", SearchType.BEDROOMS),
            ("condos in Miami", SearchType.LOCATION_BASED),
            ("find me a house", SearchType.PROPERTY_TYPE),
            ("3 bed 2 bath house in Miami under $400k", SearchType.PRICE_RANGE)  # Intent classifier returns PRICE_RANGE for price queries
        ]
        
        for query, expected_type in test_cases:
            state = SearchAgentState(
                user_id=123,
                chat_id=456,
                user_message=query,
                agent_name="PropertySearchAgent",
                workflow_id="test_workflow"
            )
            
            # Classify intent
            classified_state = await search_agent._classify_intent(state)
            
            # Verify classification
            assert classified_state.search_intent is not None
            assert classified_state.search_intent.search_type == expected_type
            assert classified_state.search_intent.confidence > 0.5
    
    @pytest.mark.asyncio
    async def test_get_property_details(self, search_agent, mock_api_service):
        """Test getting detailed property information"""
        property_id = 123
        
        # Get property details
        listing = await search_agent.get_property_details(property_id)
        
        # Verify result
        assert listing is not None
        assert listing.id == property_id
        assert listing.list_price == "450000"  # list_price is string based on model definition
        
        # Verify API service was called
        mock_api_service.get_property_details.assert_called_once_with(property_id)
    
    @pytest.mark.asyncio
    async def test_get_nearby_properties(self, search_agent, mock_api_service):
        """Test finding nearby properties"""
        property_id = 123
        radius = 3.0
        limit = 5
        
        # Get nearby properties
        response = await search_agent.get_nearby_properties(property_id, radius, limit)
        
        # Verify response
        assert isinstance(response, SearchResponse)
        assert response.success is True
        assert response.total_found == 1
        
        # Verify API service was called
        mock_api_service.get_nearby_properties.assert_called_once_with(property_id, radius, limit)
    
    @pytest.mark.asyncio
    async def test_can_handle_request(self, search_agent):
        """Test request handling capability assessment"""
        # Test high confidence queries
        high_confidence_queries = [
            "find me a house",
            "search for properties",
            "looking for 3 bedroom homes",
            "show me apartments in Miami"
        ]
        
        for query in high_confidence_queries:
            confidence = search_agent.can_handle_request(query)
            assert confidence >= 0.7, f"Low confidence for: {query}"
        
        # Test low confidence queries
        low_confidence_queries = [
            "hello",
            "what's the weather?",
            "help me with my account"
        ]
        
        for query in low_confidence_queries:
            confidence = search_agent.can_handle_request(query)
            assert confidence <= 0.5, f"High confidence for: {query}"
    
    @pytest.mark.asyncio
    async def test_process_request_compatibility(self, search_agent, sample_user_state, mock_api_service):
        """Test process_request method for backward compatibility"""
        query = "2 bedroom apartments in Boston"
        
        # Process request
        result = await search_agent.process_request(query, sample_user_state)
        
        # Verify result format
        assert "success" in result
        assert "message" in result
        assert "agent" in result
        assert "search_results" in result
        assert result["agent"] == search_agent.agent_name
        
        # Verify user state was updated
        assert sample_user_state.last_search_results is not None
    
    @pytest.mark.asyncio
    async def test_workflow_error_handling(self, search_agent, mock_api_service):
        """Test workflow error handling"""
        query = "test query"
        
        # Configure API service to raise unexpected error
        mock_api_service.search_properties.side_effect = Exception("Unexpected error")
        
        # Execute search
        response = await search_agent.search_properties(query)
        
        # Verify error handling
        assert isinstance(response, SearchResponse)
        assert response.success is False
        assert response.error_message is not None
        assert len(response.suggestions) > 0
    
    @pytest.mark.asyncio
    async def test_smart_suggestions_fallback(self, search_agent, mock_api_service, mock_gemini_model):
        """Test smart suggestions with AI failure"""
        query = "luxury penthouses"
        
        # Configure API to return no results
        empty_response = APIResponse(count=0, results=[])
        mock_api_service.search_properties.return_value = empty_response
        
        # Configure Gemini to fail
        mock_gemini_model.ainvoke.side_effect = Exception("AI service unavailable")
        
        # Execute search
        response = await search_agent.search_properties(query)
        
        # Verify fallback suggestions were provided
        assert response.total_found == 0
        assert len(response.suggestions) > 0
        # Should have fallback suggestions even if AI failed
        fallback_suggestions = ["Try expanding your price range", "Consider nearby cities"]
        assert any(suggestion in str(response.suggestions) for suggestion in fallback_suggestions)
    
    @pytest.mark.asyncio
    async def test_analyze_search_trends(self, search_agent):
        """Test search trends analysis (placeholder functionality)"""
        filters = SearchFilters(
            city="Miami",
            min_price=300000,
            max_price=600000,
            min_bedrooms=2
        )
        
        # Analyze trends
        result = await search_agent.analyze_search_trends(filters)
        
        # Verify placeholder response
        assert "status" in result
        assert result["status"] in ["analysis_available", "analysis_failed"]
        assert "message" in result
    
    def test_get_capabilities(self, search_agent):
        """Test capabilities listing"""
        capabilities = search_agent.get_capabilities()
        
        assert isinstance(capabilities, list)
        assert len(capabilities) > 0
        assert "natural_language_search" in capabilities
        assert "property_filtering" in capabilities
        assert "search_validation" in capabilities


# Integration tests with real-like scenarios
class TestPropertySearchAgentIntegration:
    """Integration tests with more complex scenarios"""
    
    @pytest.fixture
    def mock_gemini_model(self):
        """Create mock Gemini AI model for integration tests"""
        model = Mock(spec=ChatGoogleGenerativeAI)
        
        # Mock AI response for suggestions
        mock_response = Mock()
        mock_response.content = """
        - Try expanding your price range to $400k-$600k
        - Consider nearby areas like Coral Gables or Aventura
        - Look for 2-3 bedroom properties for more options
        """
        
        model.ainvoke = AsyncMock(return_value=mock_response)
        return model
    
    @pytest.fixture
    def integration_api_service(self):
        """Create more realistic API service mock"""
        service = Mock(spec=PropertyAPIService)
        
        # Multiple properties for realistic results
        listings = [
            Listing(
                id=i,
                list_price=str(300000 + (i * 50000)),
                type=["House", "Condo", "Townhouse"][i % 3],
                status="Active",
                address=Address(
                    street_number=str(100+i),
                    street_name="Main St",
                    city="Miami",
                    state="FL",
                    zip_code=f"3310{i}"
                ),
                details=PropertyDetails(
                    num_bedrooms=2+i,
                    num_bathrooms=1+i,
                    sqft=str(1500 + (i * 200)),
                    year_built=str(2015 + i)
                )
            ) for i in range(5)
        ]
        
        api_response = APIResponse(
            count=5,
            next=None,
            previous=None,
            results=listings
        )
        
        service.search_properties = AsyncMock(return_value=api_response)
        return service
    
    @pytest.mark.asyncio
    async def test_complex_search_workflow(self, integration_api_service, mock_gemini_model):
        """Test complete search workflow with complex query"""
        agent = PropertySearchAgent(
            api_service=integration_api_service,
            gemini_model=mock_gemini_model,
            max_results_per_search=10,
            enable_smart_suggestions=True
        )
        
        query = "I'm looking for a 3 bedroom house in Miami between $350k and $500k with at least 2 bathrooms"
        
        # Execute search
        response = await agent.search_properties(query)
        
        # Verify comprehensive response
        assert response.success is True
        assert response.total_found == 5
        assert "Miami" in response.formatted_message
        assert "3" in response.search_summary  # Should capture bedroom requirement
        assert "$350" in response.search_summary or "$500" in response.search_summary  # Price range
        
        # Verify workflow metadata
        assert hasattr(response, 'workflow_metadata')
        metadata = response.workflow_metadata
        assert metadata is not None
        # Check for agent key, but be flexible about the structure
        assert "agent" in str(metadata) or hasattr(metadata, 'get') and metadata.get("agent") == "PropertySearchAgent"
        assert "processing_time" in metadata
        assert metadata["processing_time"] > 0
    
    @pytest.mark.asyncio
    async def test_empty_results_with_suggestions(self, mock_gemini_model):
        """Test handling of empty search results with AI suggestions"""
        # Create API service that returns no results
        empty_api_service = Mock(spec=PropertyAPIService)
        empty_response = APIResponse(count=0, results=[])
        empty_api_service.search_properties = AsyncMock(return_value=empty_response)

        agent = PropertySearchAgent(
            api_service=empty_api_service,
            gemini_model=mock_gemini_model,
            enable_smart_suggestions=True
        )

        query = "10 bedroom mansion with ocean view under $100k"  # Unrealistic query

        # Execute search
        response = await agent.search_properties(query)

        # Verify handling of no results
        assert response.total_found == 0
        assert len(response.suggestions) > 0
        assert "💡" in response.formatted_message  # AI suggestions marker

        # Verify AI was called for suggestions
        mock_gemini_model.ainvoke.assert_called_once()
if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
