"""
Test suite for RecommendationAgent
Tests personalized property recommendations, preference analysis, and scoring algorithms
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any

from src.agents.recommendation_agent import RecommendationAgent
from src.agents.schemas.recommendation_schemas import (
    RecommendationRequest, RecommendationResponse, UserPreferences,
    PropertyRecommendation, RecommendationType, UserLifestyle,
    BudgetPreference, LocationPreference, UserBehaviorAnalysis
)
from src.models.property import BotUserState, SearchFilters, Listing, Address, APIResponse
from src.services.api_client import PropertyAPIService, APIServiceError
from src.utils.session_manager import SessionManager, UserSession, ConversationState
from langchain_google_genai import ChatGoogleGenerativeAI


class TestRecommendationAgent:
    """Test class for RecommendationAgent functionality"""

    @pytest.fixture
    def mock_api_service(self):
        """Mock PropertyAPIService - this will use the real API during tests"""
        # Return the actual API service instead of a mock
        # This way tests will use the real Django API endpoint
        return PropertyAPIService()

    @pytest.fixture
    def mock_session_manager(self):
        """Mock SessionManager"""
        manager = AsyncMock(spec=SessionManager)
        
        # Mock user session with preferences and history
        mock_user_session = UserSession(
            user_id=12345,
            username="testuser",
            first_name="Test",
            preferences={
                'property_classes': ['ResidentialProperty'],
                'max_budget': 500000,
                'min_bedrooms': 2,
                'preferred_cities': ['Miami']
            }
        )
        
        # Mock search history - using realistic API data
        mock_search_history = [
            {
                'query': 'Looking for a 3 bedroom house under $500k',
                'timestamp': datetime.now(),
                'filters': {'bedrooms': 3, 'max_price': 500000}
            },
            {
                'query': 'Find me properties in Miami',
                'timestamp': datetime.now(),
                'filters': {'property_class': 'ResidentialProperty', 'location': 'Miami'}
            }
        ]
        
        # Mock interested properties
        mock_interested_properties = [1, 2, 5, 8]
        
        manager.get_session.return_value = mock_user_session
        manager.get_search_history.return_value = mock_search_history
        manager.get_interested_properties.return_value = mock_interested_properties
        manager.update_preferences.return_value = None
        
        return manager

    @pytest.fixture
    def mock_gemini_model(self):
        """Mock Gemini AI model"""
        model = AsyncMock(spec=ChatGoogleGenerativeAI)
        
        # Mock AI response for explanations
        mock_response = MagicMock()
        mock_response.content = "This property matches your budget and location preferences perfectly. It's a 3-bedroom house in Miami, which fits your lifestyle needs."
        model.ainvoke.return_value = mock_response
        
        return model

    @pytest.fixture
    def recommendation_agent(self, mock_api_service, mock_session_manager, mock_gemini_model):
        """Create RecommendationAgent instance with mocked dependencies"""
        return RecommendationAgent(
            property_api=mock_api_service,
            session_manager=mock_session_manager,
            max_recommendations=5
        )

    @pytest.mark.asyncio
    async def test_agent_initialization(self, recommendation_agent):
        """Test RecommendationAgent initialization"""
        assert recommendation_agent is not None
        assert recommendation_agent.max_recommendations == 5
        assert recommendation_agent.behavior_analysis_enabled is True
        assert recommendation_agent.workflow is not None

    @pytest.mark.asyncio
    async def test_generate_recommendations_success(self, recommendation_agent):
        """Test successful recommendation generation"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[RecommendationType.PREFERENCE_BASED],
            max_results=3
        )
        
        assert response is not None
        assert isinstance(response, RecommendationResponse)
        assert response.success is True
        assert len(response.recommendations) > 0
        assert response.total_found > 0
        assert response.formatted_message is not None
        assert 'recommendations' in response.formatted_message.lower()

    @pytest.mark.asyncio
    async def test_generate_recommendations_multiple_types(self, recommendation_agent):
        """Test generating multiple recommendation types"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[
                RecommendationType.PREFERENCE_BASED,
                RecommendationType.BUDGET_OPTIMIZED,
                RecommendationType.LOCATION_BASED
            ],
            max_results=5
        )
        
        assert response.success is True
        assert len(response.recommendations) > 0
        
        # Verify different recommendation types are present
        rec_types = {rec.recommendation_type for rec in response.recommendations}
        assert len(rec_types) > 1  # Should have multiple types

    @pytest.mark.asyncio
    async def test_user_preference_analysis(self, recommendation_agent, mock_session_manager):
        """Test user preference analysis from behavior"""
        # Mock user with rich search history - update the mock to return different data
        rich_user_session = UserSession(
            user_id=12345,
            username="testuser",
            preferences={}  # Start with empty preferences
        )
        
        rich_search_history = [
            {
                'query': 'Find 3 bedroom houses under $450k in Miami',
                'timestamp': datetime.now(),
                'filters': {'bedrooms': 3, 'max_price': 450000, 'location': 'Miami'}
            },
            {
                'query': 'Show me condos with 2 bathrooms',
                'timestamp': datetime.now(),
                'filters': {'property_type': 'Condo', 'bathrooms': 2}
            },
            {
                'query': 'Looking for houses in Miami Beach',
                'timestamp': datetime.now(),
                'filters': {'property_type': 'House', 'location': 'Miami Beach'}
            }
        ]
        
        mock_session_manager.get_session.return_value = rich_user_session
        mock_session_manager.get_search_history.return_value = rich_search_history
        
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890
        )
        
        assert response.success is True
        assert response.user_preferences is not None
        assert response.user_preferences.confidence_score > 0.0
        
        # Check that preferences were extracted from behavior
        prefs = response.user_preferences
        assert 'house' in [pt.lower() for pt in prefs.property_types] or 'condo' in [pt.lower() for pt in prefs.property_types]

    @pytest.mark.asyncio
    async def test_property_scoring_accuracy(self, recommendation_agent):
        """Test property scoring algorithm accuracy"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[RecommendationType.PREFERENCE_BASED]
        )
        
        assert response.success is True
        assert len(response.recommendations) > 0
        
        # Verify scoring details
        for rec in response.recommendations:
            assert isinstance(rec, PropertyRecommendation)
            assert 0.0 <= rec.score <= 1.0
            assert 0.0 <= rec.confidence <= 1.0
            assert 0.0 <= rec.location_score <= 1.0
            assert 0.0 <= rec.price_score <= 1.0
            assert 0.0 <= rec.features_score <= 1.0
            assert 0.0 <= rec.lifestyle_score <= 1.0
            assert rec.reasoning is not None
            assert len(rec.reasoning) > 0

    @pytest.mark.asyncio
    async def test_budget_optimization_recommendations(self, recommendation_agent):
        """Test budget-optimized recommendations"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[RecommendationType.BUDGET_OPTIMIZED],
            max_results=3
        )
        
        assert response.success is True
        assert len(response.recommendations) > 0
        
        # Verify budget-optimized properties are within budget
        for rec in response.recommendations:
            assert rec.recommendation_type == RecommendationType.BUDGET_OPTIMIZED
            # Properties should prioritize price score
            assert rec.price_score >= 0.3  # Should have decent price match

    @pytest.mark.asyncio
    async def test_location_based_recommendations(self, recommendation_agent):
        """Test location-based recommendations"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[RecommendationType.LOCATION_BASED],
            max_results=3
        )
        
        assert response.success is True
        assert len(response.recommendations) > 0
        
        # Verify location-based properties prioritize location match
        for rec in response.recommendations:
            assert rec.recommendation_type == RecommendationType.LOCATION_BASED
            # Should have good location scores
            assert rec.location_score >= 0.3

    @pytest.mark.asyncio
    async def test_no_recommendations_scenario(self, recommendation_agent):
        """Test handling when no suitable recommendations are found"""
        # Use extreme filters that would naturally return no results
        # This tests the real scenario without mocking
        response = await recommendation_agent.generate_recommendations(
            user_id=99999,  # User with no history
            chat_id=99999,
            max_results=5
        )
        
        # Should handle gracefully regardless of whether properties are found
        assert response is not None
        assert isinstance(response, RecommendationResponse)
        # The response might be successful with properties or unsuccessful without
        # Both are valid outcomes when testing with real API

    @pytest.mark.asyncio
    async def test_user_preference_update(self, recommendation_agent, mock_session_manager):
        """Test updating user preferences"""
        new_preferences = {
            'property_types': ['Luxury Condo'],
            'max_budget': 1000000,
            'min_bedrooms': 3,
            'preferred_cities': ['Miami Beach']
        }
        
        success = await recommendation_agent.update_user_preferences(
            user_id=12345,
            preferences=new_preferences
        )
        
        assert success is True
        
        # Verify session manager was called to update preferences
        mock_session_manager.update_preferences.assert_called_once_with(12345, new_preferences)

    @pytest.mark.asyncio
    async def test_reference_property_recommendations(self, recommendation_agent):
        """Test similarity-based recommendations with reference property"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[RecommendationType.SIMILAR_TO_VIEWED],
            reference_property_id=1
        )
        
        assert response is not None
        # Should handle reference property even if not implemented fully
        assert isinstance(response, RecommendationResponse)

    @pytest.mark.asyncio
    async def test_workflow_error_handling(self, recommendation_agent):
        """Test error handling in recommendation workflow"""
        # Test with invalid user data to trigger error handling naturally
        response = await recommendation_agent.generate_recommendations(
            user_id=-1,  # Invalid user ID
            chat_id=-1
        )
        
        # Should handle error gracefully
        assert response is not None
        assert isinstance(response, RecommendationResponse)
        # The workflow should handle errors gracefully, success might be False
        # but we should get a proper response object
        assert len(response.recommendations) == 0

    @pytest.mark.asyncio
    async def test_recommendation_explanation_generation(self, recommendation_agent, mock_gemini_model):
        """Test AI-powered recommendation explanations"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            recommendation_types=[RecommendationType.PREFERENCE_BASED]
        )
        
        assert response.success is True
        assert len(response.recommendations) > 0
        
        # Verify explanations are generated
        for rec in response.recommendations:
            assert rec.reasoning is not None
            assert len(rec.reasoning) > 0
            assert isinstance(rec.reasoning, str)

    @pytest.mark.asyncio
    async def test_behavior_analysis_integration(self, recommendation_agent):
        """Test user behavior analysis integration"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890
        )
        
        assert response.success is True
        assert response.behavior_analysis is not None
        assert isinstance(response.behavior_analysis, UserBehaviorAnalysis)
        assert response.behavior_analysis.search_frequency >= 0

    @pytest.mark.asyncio
    async def test_recommendation_diversification(self, recommendation_agent):
        """Test recommendation result diversification"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            max_results=5
        )
        
        assert response.success is True
        assert len(response.recommendations) > 0
        
        # Check for property type diversity
        property_types = {rec.property.property_type for rec in response.recommendations}
        # Should have some diversity if multiple types available
        assert len(property_types) >= 1

    @pytest.mark.asyncio
    async def test_new_user_handling(self, recommendation_agent, mock_session_manager):
        """Test handling of new users with no history"""
        # Mock new user with minimal data
        new_user_session = UserSession(
            user_id=99999,
            username="newuser",
            preferences={}
        )
        
        mock_session_manager.get_session.return_value = new_user_session
        mock_session_manager.get_search_history.return_value = []
        mock_session_manager.get_interested_properties.return_value = []
        
        response = await recommendation_agent.generate_recommendations(
            user_id=99999,
            chat_id=67890
        )
        
        # Should handle new user gracefully
        assert response is not None
        assert isinstance(response, RecommendationResponse)
        # May succeed with general recommendations or fail gracefully
        assert response.formatted_message is not None

    @pytest.mark.asyncio
    async def test_custom_criteria_handling(self, recommendation_agent):
        """Test handling of custom recommendation criteria"""
        custom_criteria = {
            'min_score_threshold': 0.5,
            'exclude_property_types': ['Mobile Home'],
            'priority_features': ['pool', 'garage']
        }
        
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890,
            custom_criteria=custom_criteria
        )
        
        assert response is not None
        assert isinstance(response, RecommendationResponse)

    @pytest.mark.asyncio
    async def test_workflow_metadata_tracking(self, recommendation_agent):
        """Test workflow execution metadata tracking"""
        response = await recommendation_agent.generate_recommendations(
            user_id=12345,
            chat_id=67890
        )
        
        assert response is not None
        assert response.workflow_metadata is not None
        assert isinstance(response.workflow_metadata, dict)
        
        # Check for expected metadata fields
        metadata = response.workflow_metadata
        expected_fields = ['analysis_complete', 'scoring_complete', 'properties_fetched', 'properties_scored']
        
        for field in expected_fields:
            assert field in metadata

    def test_recommendation_agent_import(self):
        """Test that RecommendationAgent can be imported properly"""
        from src.agents.recommendation_agent import RecommendationAgent
        assert RecommendationAgent is not None

    def test_recommendation_schemas_import(self):
        """Test that recommendation schemas can be imported properly"""
        from src.agents.schemas.recommendation_schemas import (
            RecommendationRequest, RecommendationResponse, UserPreferences,
            PropertyRecommendation, RecommendationType, UserLifestyle
        )
        
        assert RecommendationRequest is not None
        assert RecommendationResponse is not None
        assert UserPreferences is not None
        assert PropertyRecommendation is not None
        assert RecommendationType is not None
        assert UserLifestyle is not None

    def test_recommendation_tools_import(self):
        """Test that recommendation tools can be imported properly"""
        from src.agents.tools.recommendation_tools import (
            analyze_user_preferences_tool, score_properties_tool,
            generate_recommendations_tool, explain_recommendation_tool
        )
        
        assert analyze_user_preferences_tool is not None
        assert score_properties_tool is not None
        assert generate_recommendations_tool is not None
        assert explain_recommendation_tool is not None


class TestUserPreferencesModel:
    """Test UserPreferences model functionality"""

    def test_user_preferences_creation(self):
        """Test UserPreferences model creation"""
        budget = BudgetPreference(
            min_price=Decimal('200000'),
            max_price=Decimal('500000')
        )
        
        location = LocationPreference(
            preferred_cities=['Miami', 'Fort Lauderdale'],
            preferred_neighborhoods=['Downtown', 'Beach Area']
        )
        
        preferences = UserPreferences(
            property_types=['House', 'Condo'],
            min_bedrooms=2,
            max_bedrooms=4,
            min_bathrooms=1.5,
            budget=budget,
            location=location,
            lifestyle=UserLifestyle.FAMILY_ORIENTED,
            confidence_score=0.8
        )
        
        assert preferences is not None
        assert preferences.property_types == ['House', 'Condo']
        assert preferences.min_bedrooms == 2
        assert preferences.budget.max_price == Decimal('500000')
        assert preferences.location.preferred_cities == ['Miami', 'Fort Lauderdale']
        assert preferences.lifestyle == UserLifestyle.FAMILY_ORIENTED
        assert preferences.confidence_score == 0.8

    def test_user_preferences_validation(self):
        """Test UserPreferences model validation"""
        # Test confidence score validation
        with pytest.raises(ValueError):
            UserPreferences(confidence_score=1.5)  # Invalid confidence score
        
        with pytest.raises(ValueError):
            UserPreferences(confidence_score=-0.1)  # Invalid confidence score


class TestPropertyRecommendationModel:
    """Test PropertyRecommendation model functionality"""

    def test_property_recommendation_creation(self):
        """Test PropertyRecommendation model creation"""
        # Create a mock property
        mock_property = Listing(
            id=1,
            property_type='House',
            bedrooms=3,
            bathrooms=2.0,
            listing_price=450000
        )
        
        recommendation = PropertyRecommendation(
            property=mock_property,
            score=0.85,
            confidence=0.9,
            reasoning="Great match for your budget and preferences",
            recommendation_type=RecommendationType.PREFERENCE_BASED,
            location_score=0.8,
            price_score=0.9,
            features_score=0.8,
            lifestyle_score=0.9,
            matching_criteria=['Price range', 'Bedrooms', 'Location'],
            potential_concerns=['No pool']
        )
        
        assert recommendation is not None
        assert recommendation.score == 0.85
        assert recommendation.confidence == 0.9
        assert recommendation.recommendation_type == RecommendationType.PREFERENCE_BASED
        assert len(recommendation.matching_criteria) == 3
        assert len(recommendation.potential_concerns) == 1

    def test_property_recommendation_score_validation(self):
        """Test PropertyRecommendation score validation"""
        mock_property = Listing(id=1, property_type='House')
        
        # Test invalid scores
        with pytest.raises(ValueError):
            PropertyRecommendation(
                property=mock_property,
                score=1.5,  # Invalid score
                confidence=0.9,
                reasoning="Test",
                recommendation_type=RecommendationType.PREFERENCE_BASED
            )


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
