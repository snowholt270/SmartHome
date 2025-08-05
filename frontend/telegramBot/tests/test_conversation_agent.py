"""
Tests for ConversationAgent
Tests intent classification, response generation, agent routing, and context management
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock, patch
from datetime import datetime, timedelta

from src.agents.conversation_agent import ConversationAgent
from src.agents.schemas.conversation_schemas import (
    ConversationRequest, ConversationResponse, ConversationAgentState,
    IntentClassification, ConversationContext, UserIntent, ConversationMode,
    UserOnboardingState, HelpContext
)
from src.agents.tools.conversation_tools import (
    classify_intent_tool, generate_response_tool, route_to_agent_tool, maintain_context_tool
)
from src.utils.session_manager import SessionManager, UserSession, ConversationState
from src.models.property import SearchFilters


class TestConversationAgent:
    """Test ConversationAgent functionality"""
    
    @pytest.fixture
    def mock_session_manager(self):
        """Mock SessionManager for testing"""
        session_manager = Mock(spec=SessionManager)
        
        # Mock user session
        mock_session = UserSession(
            user_id=12345,
            username="testuser",
            first_name="Test",
            state=ConversationState.IDLE,
            search_history=[],
            interested_properties=[],
            preferences={}
        )
        
        session_manager.get_session = AsyncMock(return_value=mock_session)
        session_manager.update_session_state = AsyncMock()
        session_manager.update_preferences = AsyncMock()
        session_manager.reset_conversation_state = AsyncMock()
        session_manager.get_session_stats = AsyncMock(return_value={
            "total_sessions": 5,
            "active_states": {"idle": 3, "searching": 2},
            "avg_session_age_hours": 2.5,
            "avg_searches_per_user": 1.2
        })
        
        return session_manager
    
    @pytest.fixture
    def mock_gemini_model(self):
        """Mock Gemini model for testing"""
        model = AsyncMock()
        model.ainvoke = AsyncMock()
        
        # Default response for AI calls
        mock_response = Mock()
        mock_response.content = "search|0.85|User wants to find specific properties"
        model.ainvoke.return_value = mock_response
        
        return model
    
    @pytest.fixture
    def conversation_agent(self, mock_session_manager, mock_gemini_model):
        """Create ConversationAgent instance for testing"""
        return ConversationAgent(
            session_manager=mock_session_manager,
            gemini_model=mock_gemini_model,
            enable_onboarding=True,
            max_context_history=10
        )
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self, conversation_agent, mock_session_manager):
        """Test ConversationAgent initialization"""
        assert conversation_agent.session_manager is mock_session_manager
        assert conversation_agent.enable_onboarding is True
        assert conversation_agent.max_context_history == 10
        assert conversation_agent.workflow is not None
    
    @pytest.mark.asyncio
    async def test_process_greeting_conversation(self, conversation_agent, mock_session_manager):
        """Test processing greeting conversation"""
        request = ConversationRequest(
            message="Hello! How are you?",
            user_id=12345,
            chat_id=67890
        )
        
        response = await conversation_agent.process_conversation(request)
        
        assert response.success is True
        assert response.response_message
        assert response.intent_classification is not None
        assert response.intent_classification.intent == UserIntent.GREETING
        assert "welcome" in response.response_message.lower() or "hi" in response.response_message.lower()
        assert len(response.suggestions) > 0
    
    @pytest.mark.asyncio
    async def test_process_search_conversation(self, conversation_agent, mock_session_manager):
        """Test processing search conversation with routing"""
        request = ConversationRequest(
            message="Find me 3 bedroom houses under $400k",
            user_id=12345,
            chat_id=67890
        )
        
        response = await conversation_agent.process_conversation(request)
        
        assert response.success is True
        assert response.intent_classification is not None
        assert response.intent_classification.intent == UserIntent.SEARCH
        assert response.should_route is True
        assert response.target_agent == "search_agent"
        assert response.routing_data is not None
    
    @pytest.mark.asyncio
    async def test_process_help_conversation(self, conversation_agent, mock_session_manager):
        """Test processing help conversation"""
        request = ConversationRequest(
            message="I need help with searching properties",
            user_id=12345,
            chat_id=67890
        )
        
        response = await conversation_agent.process_conversation(request)
        
        assert response.success is True
        assert response.intent_classification.intent == UserIntent.HELP
        assert "help" in response.response_message.lower()
        assert response.should_route is False
        assert len(response.suggestions) > 0
    
    @pytest.mark.asyncio
    async def test_process_recommendation_conversation(self, conversation_agent, mock_session_manager):
        """Test processing recommendation conversation with routing"""
        request = ConversationRequest(
            message="Can you recommend some properties based on my preferences?",
            user_id=12345,
            chat_id=67890
        )
        
        # Update mock to return recommendation intent
        mock_gemini_response = Mock()
        mock_gemini_response.content = "recommendation|0.90|User wants personalized suggestions"
        conversation_agent.gemini_model.ainvoke.return_value = mock_gemini_response
        
        response = await conversation_agent.process_conversation(request)
        
        assert response.success is True
        assert response.intent_classification.intent == UserIntent.RECOMMENDATION
        assert response.should_route is True
        assert response.target_agent == "recommendation_agent"
    
    @pytest.mark.asyncio
    async def test_onboarding_flow(self, conversation_agent, mock_session_manager):
        """Test user onboarding flow for new users"""
        # Mock new user session (no search history, no preferences)
        new_user_session = UserSession(
            user_id=99999,
            username="newuser",
            first_name="New",
            state=ConversationState.IDLE,
            search_history=[],
            interested_properties=[],
            preferences={},
            created_at=datetime.now(),
            last_activity=datetime.now()
        )
        mock_session_manager.get_session.return_value = new_user_session
        
        request = ConversationRequest(
            message="Hi there!",
            user_id=99999,
            chat_id=12345
        )
        
        response = await conversation_agent.process_conversation(request)
        
        assert response.success is True
        assert response.intent_classification.intent == UserIntent.GREETING
        assert "welcome" in response.response_message.lower()
        assert any("search" in suggestion.lower() for suggestion in response.suggestions)
    
    @pytest.mark.asyncio
    async def test_conversation_context_maintenance(self, conversation_agent, mock_session_manager):
        """Test conversation context is properly maintained"""
        # First interaction
        request1 = ConversationRequest(
            message="I'm looking for houses",
            user_id=12345,
            chat_id=67890
        )
        
        response1 = await conversation_agent.process_conversation(request1)
        
        # Verify context was updated
        assert response1.conversation_context is not None
        assert "search" in response1.conversation_context.last_topics
        
        # Second interaction with context
        request2 = ConversationRequest(
            message="What about 3 bedrooms?",
            user_id=12345,
            chat_id=67890
        )
        
        response2 = await conversation_agent.process_conversation(request2)
        
        assert response2.success is True
        assert response2.conversation_context is not None
    
    @pytest.mark.asyncio
    async def test_error_handling(self, conversation_agent, mock_session_manager):
        """Test error handling in conversation processing"""
        # Mock session manager to raise exception
        mock_session_manager.get_session.side_effect = Exception("Database error")
        
        request = ConversationRequest(
            message="Hello",
            user_id=12345,
            chat_id=67890
        )
        
        response = await conversation_agent.process_conversation(request)
        
        # Should handle error gracefully
        assert response.success is False
        assert response.error_message is not None
        assert "technical" in response.response_message.lower() or "error" in response.response_message.lower()
    
    @pytest.mark.asyncio
    async def test_conversation_history_retrieval(self, conversation_agent, mock_session_manager):
        """Test getting conversation history"""
        history = await conversation_agent.get_conversation_history(12345, limit=5)
        
        assert isinstance(history, list)
        mock_session_manager.get_session.assert_called_once_with(12345)
    
    @pytest.mark.asyncio
    async def test_conversation_reset(self, conversation_agent, mock_session_manager):
        """Test conversation reset functionality"""
        result = await conversation_agent.reset_conversation(12345)
        
        assert result is True
        mock_session_manager.reset_conversation_state.assert_called_once_with(12345)
    
    @pytest.mark.asyncio
    async def test_conversation_stats(self, conversation_agent, mock_session_manager):
        """Test getting conversation statistics"""
        stats = await conversation_agent.get_conversation_stats()
        
        assert isinstance(stats, dict)
        assert "active_conversations" in stats
        assert "agent_info" in stats
        assert stats["agent_info"]["name"] == "ConversationAgent"
        mock_session_manager.get_session_stats.assert_called_once()


class TestIntentClassificationTool:
    """Test intent classification tool functionality"""
    
    @pytest.fixture
    def mock_gemini_model(self):
        """Mock Gemini model"""
        model = AsyncMock()
        mock_response = Mock()
        mock_response.content = "search|0.85|User wants to find properties"
        model.ainvoke.return_value = mock_response
        return model
    
    @pytest.mark.asyncio
    async def test_classify_greeting_intent(self, mock_gemini_model):
        """Test classification of greeting messages"""
        test_messages = [
            "Hello!",
            "Hi there",
            "Good morning",
            "Hey how are you?"
        ]
        
        for message in test_messages:
            result = await classify_intent_tool(message, mock_gemini_model)
            
            assert isinstance(result, IntentClassification)
            assert result.intent == UserIntent.GREETING
            assert 0.0 <= result.confidence <= 1.0
    
    @pytest.mark.asyncio
    async def test_classify_search_intent(self, mock_gemini_model):
        """Test classification of search messages"""
        test_messages = [
            "Find me 3 bedroom houses under $400k",
            "I'm looking for apartments in Miami",
            "Show me properties with a pool",
            "Search for houses near downtown"
        ]
        
        for message in test_messages:
            result = await classify_intent_tool(message, mock_gemini_model)
            
            assert isinstance(result, IntentClassification)
            assert result.intent == UserIntent.SEARCH
            assert result.should_route is True
            assert result.target_agent == "search_agent"
            assert len(result.entities) > 0
    
    @pytest.mark.asyncio
    async def test_classify_help_intent(self, mock_gemini_model):
        """Test classification of help messages"""
        test_messages = [
            "Help me please",
            "I don't understand how this works",
            "What can you do?",
            "How do I search for properties?"
        ]
        
        for message in test_messages:
            result = await classify_intent_tool(message, mock_gemini_model)
            
            assert isinstance(result, IntentClassification)
            assert result.intent == UserIntent.HELP
            assert result.should_route is False
    
    @pytest.mark.asyncio
    async def test_classify_recommendation_intent(self, mock_gemini_model):
        """Test classification of recommendation messages"""
        mock_response = Mock()
        mock_response.content = "recommendation|0.90|User wants personalized suggestions"
        mock_gemini_model.ainvoke.return_value = mock_response
        
        test_messages = [
            "Recommend properties for me",
            "Suggest something based on my preferences",
            "What do you think I should look at?"
        ]
        
        for message in test_messages:
            result = await classify_intent_tool(message, mock_gemini_model)
            
            assert isinstance(result, IntentClassification)
            assert result.intent == UserIntent.RECOMMENDATION
            assert result.should_route is True
            assert result.target_agent == "recommendation_agent"
    
    @pytest.mark.asyncio
    async def test_intent_classification_with_context(self, mock_gemini_model):
        """Test intent classification with conversation context"""
        context = ConversationContext()
        context.add_topic("search")
        context.add_flow_step("searched_properties")
        
        result = await classify_intent_tool(
            "Show me more like these",
            mock_gemini_model,
            conversation_context=context
        )
        
        assert isinstance(result, IntentClassification)
        # Context should boost confidence
        assert result.confidence > 0.0
    
    @pytest.mark.asyncio
    async def test_entity_extraction_search(self, mock_gemini_model):
        """Test entity extraction for search messages"""
        message = "Find me 3 bedroom houses under $400k in Miami with a pool"
        
        result = await classify_intent_tool(message, mock_gemini_model)
        
        assert 'bedrooms' in result.entities
        assert result.entities['bedrooms'] == [3]
        assert 'price_mentions' in result.entities
        assert 'locations' in result.entities
        assert 'Miami' in str(result.entities['locations'])


class TestConversationTools:
    """Test conversation tools functionality"""
    
    @pytest.fixture
    def mock_gemini_model(self):
        """Mock Gemini model"""
        model = AsyncMock()
        mock_response = Mock()
        mock_response.content = "I can help you find great properties in your area!"
        model.ainvoke.return_value = mock_response
        return model
    
    @pytest.mark.asyncio
    async def test_generate_response_greeting(self, mock_gemini_model):
        """Test response generation for greetings"""
        intent = IntentClassification(
            intent=UserIntent.GREETING,
            confidence=0.9,
            entities={},
            reasoning="Clear greeting message"
        )
        context = ConversationContext()
        
        response = await generate_response_tool(intent, context, None, mock_gemini_model)
        
        assert isinstance(response, ConversationResponse)
        assert response.success is True
        assert response.response_type == "greeting"
        assert len(response.suggestions) > 0
    
    @pytest.mark.asyncio
    async def test_generate_response_help(self, mock_gemini_model):
        """Test response generation for help requests"""
        intent = IntentClassification(
            intent=UserIntent.HELP,
            confidence=0.8,
            entities={},
            reasoning="User needs assistance"
        )
        context = ConversationContext()
        
        response = await generate_response_tool(intent, context, None, mock_gemini_model)
        
        assert response.success is True
        assert response.response_type == "help"
        assert "help" in response.response_message.lower()
    
    @pytest.mark.asyncio
    async def test_route_to_agent_search(self):
        """Test agent routing for search intent"""
        intent = IntentClassification(
            intent=UserIntent.SEARCH,
            confidence=0.85,
            entities={'bedrooms': [3], 'price_mentions': ['$400k']},
            reasoning="User wants to search",
            should_route=True,
            target_agent="search_agent"
        )
        context = ConversationContext()
        session_data = {'preferences': {}, 'search_history': []}
        
        routing_decision = await route_to_agent_tool(intent, context, session_data)
        
        assert routing_decision["should_route"] is True
        assert routing_decision["target_agent"] == "search_agent"
        assert "search_entities" in routing_decision["routing_context"]
    
    @pytest.mark.asyncio
    async def test_maintain_context_tool(self):
        """Test conversation context maintenance"""
        context = ConversationContext()
        intent = IntentClassification(
            intent=UserIntent.SEARCH,
            confidence=0.8,
            entities={'bedrooms': [2], 'property_id': 123},
            reasoning="Search intent"
        )
        
        updated_context = await maintain_context_tool(
            context, 
            "Find 2 bedroom apartments", 
            intent,
            {'current_search': None, 'interested_properties': [456]}
        )
        
        assert "search" in updated_context.last_topics
        assert updated_context.current_focus == "search"
        assert 123 in updated_context.mentioned_properties
        assert updated_context.requires_followup is True


class TestConversationSchemas:
    """Test conversation schema models"""
    
    def test_intent_classification_validation(self):
        """Test IntentClassification validation"""
        # Valid classification
        intent = IntentClassification(
            intent=UserIntent.SEARCH,
            confidence=0.85,
            entities={'bedrooms': [3]},
            reasoning="User wants to search"
        )
        
        assert intent.intent == UserIntent.SEARCH
        assert intent.confidence == 0.85
        
        # Invalid confidence should raise error
        with pytest.raises(ValueError):
            IntentClassification(
                intent=UserIntent.SEARCH,
                confidence=1.5,  # Invalid confidence > 1.0
                entities={},
                reasoning="Test"
            )
    
    def test_conversation_context_methods(self):
        """Test ConversationContext helper methods"""
        context = ConversationContext()
        
        # Test topic management
        context.add_topic("search")
        context.add_topic("recommendation")
        assert "search" in context.last_topics
        assert "recommendation" in context.last_topics
        
        # Test flow management
        context.add_flow_step("classified_intent")
        context.add_flow_step("generated_response")
        assert "classified_intent" in context.conversation_flow
        
        # Test property mentions
        context.mention_property(123)
        context.mention_property(456)
        assert 123 in context.mentioned_properties
        assert 456 in context.mentioned_properties
    
    def test_conversation_request_validation(self):
        """Test ConversationRequest validation"""
        # Valid request
        request = ConversationRequest(
            message="Hello there!",
            user_id=12345,
            chat_id=67890
        )
        assert request.message == "Hello there!"
        
        # Empty message should raise error
        with pytest.raises(ValueError):
            ConversationRequest(
                message="",
                user_id=12345,
                chat_id=67890
            )
    
    def test_conversation_agent_state_methods(self):
        """Test ConversationAgentState helper methods"""
        state = ConversationAgentState(user_id=12345, chat_id=67890)
        
        # Test message history
        state.add_message_to_history("Hello", "user")
        state.add_message_to_history("Hi there!", "bot")
        
        assert len(state.message_history) == 2
        assert state.message_history[0]["message"] == "Hello"
        assert state.message_history[0]["type"] == "user"
        
        # Test context update
        state.update_conversation_context({"current_focus": "search"})
        assert state.conversation_context.current_focus == "search"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
