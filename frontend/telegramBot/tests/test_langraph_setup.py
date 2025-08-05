"""
Test LangGraph Setup and Configuration
Validates LangGraph dependencies and base agent functionality
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from datetime import datetime

from config.langraph_config import LangGraphConfig, IntegratedConfig, config
from src.agents.base_agent import BasePropertyAgent, BaseAgentState, PropertyAgentRegistry
from src.services.api_client import PropertyAPIService
from src.models.property import BotUserState


class TestLangGraphAgent(BasePropertyAgent):
    """Test implementation of BasePropertyAgent for testing"""
    
    async def process_request(self, user_message: str, user_state: BotUserState, context=None):
        """Test implementation"""
        return {
            "success": True,
            "message": f"Processed: {user_message}",
            "agent": self.agent_name
        }
    
    def build_workflow(self):
        """Test implementation"""
        from langgraph.graph import StateGraph
        workflow = StateGraph(BaseAgentState)
        workflow.add_node("start", lambda state: state)
        workflow.set_entry_point("start")
        workflow.set_finish_point("start")
        return workflow
    
    def get_capabilities(self):
        """Test implementation"""
        return ["test_capability", "mock_processing"]


class TestLangGraphConfiguration:
    """Test LangGraph configuration and setup"""
    
    def test_langraph_config_initialization(self):
        """Test LangGraphConfig initialization"""
        config = LangGraphConfig()
        
        # Test default values
        assert config.agent_system.max_iterations == 10
        assert config.agent_system.timeout_seconds == 30
        assert config.gemini_model.model_name == "gemini-2.0-flash-exp"
        assert config.gemini_model.temperature == 0.7
        assert config.enable_caching is True
    
    def test_integrated_config_initialization(self):
        """Test IntegratedConfig functionality"""
        integrated_config = IntegratedConfig()
        
        # Should have both settings and langraph config
        assert hasattr(integrated_config, 'settings')
        assert hasattr(integrated_config, 'langraph')
    
    def test_agent_specific_config(self):
        """Test agent-specific configuration"""
        integrated_config = IntegratedConfig()
        
        search_config = integrated_config.get_agent_config("search")
        conversation_config = integrated_config.get_agent_config("conversation")
        recommendation_config = integrated_config.get_agent_config("recommendation")
        
        # Search agent should have lower temperature
        assert search_config["temperature"] == 0.3
        
        # Conversation agent should have higher temperature
        assert conversation_config["temperature"] == 0.8
        
        # Recommendation agent should have balanced temperature
        assert recommendation_config["temperature"] == 0.5
        
        # All should have required fields
        required_fields = ["model_name", "temperature", "max_tokens", "max_iterations", "timeout"]
        for config in [search_config, conversation_config, recommendation_config]:
            for field in required_fields:
                assert field in config
    
    def test_configuration_validation(self):
        """Test configuration validation"""
        integrated_config = IntegratedConfig()
        errors = integrated_config.validate_configuration()
        
        # Should return errors if required env vars are missing
        # Note: In test environment, these might be missing
        assert isinstance(errors, list)


class TestBasePropertyAgent:
    """Test BasePropertyAgent functionality"""
    
    @pytest.fixture
    def mock_api_service(self):
        """Create mock API service"""
        return Mock(spec=PropertyAPIService)
    
    @pytest.fixture
    def test_agent(self, mock_api_service):
        """Create test agent instance"""
        return TestLangGraphAgent(
            agent_name="test_agent",
            api_service=mock_api_service
        )
    
    def test_agent_initialization(self, test_agent):
        """Test agent initialization"""
        assert test_agent.agent_name == "test_agent"
        assert hasattr(test_agent, 'api_service')
        assert hasattr(test_agent, 'config')
        assert hasattr(test_agent, 'logger')
        assert test_agent.operation_count == 0
    
    def test_agent_info(self, test_agent):
        """Test agent info retrieval"""
        info = test_agent.get_agent_info()
        
        assert info["name"] == "test_agent"
        assert "capabilities" in info
        assert "config" in info
        assert "status" in info
        assert info["capabilities"] == ["test_capability", "mock_processing"]
    
    def test_base_state_creation(self, test_agent):
        """Test base state creation"""
        state = test_agent.create_base_state(
            user_id=12345,
            chat_id=67890,
            user_message="test message"
        )
        
        assert state.user_id == 12345
        assert state.chat_id == 67890
        assert state.user_message == "test message"
        assert state.agent_name == "test_agent"
        assert state.current_step == "init"
        assert state.error_count == 0
        assert isinstance(state.workflow_id, str)
    
    @pytest.mark.asyncio
    async def test_input_validation(self, test_agent):
        """Test input validation"""
        # Valid input
        assert await test_agent.validate_input("valid message") is True
        
        # Invalid inputs
        assert await test_agent.validate_input("") is False
        assert await test_agent.validate_input("   ") is False
        assert await test_agent.validate_input(None) is False
    
    @pytest.mark.asyncio
    async def test_process_request(self, test_agent):
        """Test request processing"""
        user_state = BotUserState(
            user_id=12345,
            chat_id=67890,
            preferences={},
            search_history=[]
        )
        
        result = await test_agent.process_request(
            "test message",
            user_state
        )
        
        assert result["success"] is True
        assert result["message"] == "Processed: test message"
        assert result["agent"] == "test_agent"
    
    @pytest.mark.asyncio
    async def test_error_handling(self, test_agent):
        """Test error handling"""
        state = test_agent.create_base_state(
            user_id=12345,
            chat_id=67890,
            user_message="test"
        )
        
        test_error = Exception("Test error")
        
        result = await test_agent.handle_error(test_error, state, "test context")
        
        assert result["success"] is False
        assert "Test error" in result["error"]
        assert "user_message" in result
        assert result["state"].error_count == 1
    
    def test_operation_timing(self, test_agent):
        """Test operation timing functionality"""
        # Test start operation
        test_agent.start_operation()
        assert test_agent.start_time is not None
        assert test_agent.operation_count == 1
        
        # Test end operation
        import time
        time.sleep(0.1)  # Small delay for measurable duration
        duration = test_agent.end_operation()
        
        assert duration is not None
        assert duration > 0
        assert test_agent.start_time is None
    
    @pytest.mark.asyncio
    async def test_timeout_execution(self, test_agent):
        """Test timeout execution"""
        async def quick_operation():
            await asyncio.sleep(0.1)
            return "success"
        
        async def slow_operation():
            await asyncio.sleep(2)
            return "should_timeout"
        
        # Quick operation should succeed
        result = await test_agent.execute_with_timeout(quick_operation(), timeout=1)
        assert result == "success"
        
        # Slow operation should timeout
        with pytest.raises(Exception):  # AgentTimeoutError
            await test_agent.execute_with_timeout(slow_operation(), timeout=1)


class TestPropertyAgentRegistry:
    """Test PropertyAgentRegistry functionality"""
    
    @pytest.fixture
    def registry(self):
        """Create fresh registry for testing"""
        return PropertyAgentRegistry()
    
    @pytest.fixture
    def mock_api_service(self):
        """Create mock API service"""
        return Mock(spec=PropertyAPIService)
    
    def test_agent_registration(self, registry, mock_api_service):
        """Test agent registration"""
        agent = TestLangGraphAgent("test_agent", mock_api_service)
        
        registry.register_agent(
            agent_name="test_agent",
            agent_class=TestLangGraphAgent,
            agent_instance=agent
        )
        
        # Test retrieval
        retrieved_agent = registry.get_agent("test_agent")
        assert retrieved_agent is agent
        
        # Test listing
        agents = registry.list_agents()
        assert "test_agent" in agents
        
        # Test info
        info = registry.get_agent_info("test_agent")
        assert info is not None
        assert info["name"] == "test_agent"
    
    def test_nonexistent_agent(self, registry):
        """Test handling of nonexistent agents"""
        assert registry.get_agent("nonexistent") is None
        assert registry.get_agent_info("nonexistent") is None


def test_langraph_imports():
    """Test that LangGraph dependencies can be imported"""
    try:
        from langgraph.graph import StateGraph, END
        from langchain_core.language_models import BaseLanguageModel
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        # Test basic StateGraph creation
        from src.agents.base_agent import BaseAgentState
        graph = StateGraph(BaseAgentState)
        
        assert graph is not None
        
    except ImportError as e:
        pytest.fail(f"Failed to import LangGraph dependencies: {e}")


if __name__ == "__main__":
    # Run basic configuration test
    print("Testing LangGraph setup...")
    
    try:
        # Test configuration
        config = LangGraphConfig()
        print(f"✅ LangGraph configuration loaded")
        print(f"  - Model: {config.gemini_model.model_name}")
        print(f"  - Max iterations: {config.agent_system.max_iterations}")
        
        # Test integrated config
        integrated = IntegratedConfig()
        print(f"✅ Integrated configuration loaded")
        
        # Test agent config
        search_config = integrated.get_agent_config("search")
        print(f"✅ Agent-specific configuration loaded")
        print(f"  - Search agent temperature: {search_config['temperature']}")
        
        # Test imports
        from langgraph.graph import StateGraph
        from langchain_google_genai import ChatGoogleGenerativeAI
        print(f"✅ LangGraph dependencies imported successfully")
        
        # Test base agent
        from src.agents.base_agent import BasePropertyAgent
        print(f"✅ Base agent class loaded")
        
        print("\n🎉 LangGraph setup validation completed successfully!")
        
    except Exception as e:
        print(f"❌ LangGraph setup validation failed: {e}")
        import traceback
        traceback.print_exc()
