#!/usr/bin/env python3
"""
Quick validation script for ConversationAgent implementation
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

async def validate_conversation_agent():
    """Validate ConversationAgent can be imported and initialized"""
    try:
        print("🔍 Testing ConversationAgent imports...")
        
        # Test schema imports
        from agents.schemas.conversation_schemas import (
            ConversationRequest, ConversationResponse, ConversationAgentState,
            IntentClassification, ConversationContext, UserIntent
        )
        print("✅ Conversation schemas imported successfully")
        
        # Test tools imports
        from agents.tools.conversation_tools import (
            classify_intent_tool, generate_response_tool
        )
        print("✅ Conversation tools imported successfully")
        
        # Test main agent import
        from agents.conversation_agent import ConversationAgent
        print("✅ ConversationAgent imported successfully")
        
        # Test basic functionality
        print("🧪 Testing basic functionality...")
        
        # Test schema validation
        request = ConversationRequest(
            message="Hello there!",
            user_id=12345,
            chat_id=67890
        )
        print("✅ ConversationRequest validation works")
        
        # Test intent classification
        intent = IntentClassification(
            intent=UserIntent.GREETING,
            confidence=0.9,
            entities={},
            reasoning="Test greeting"
        )
        print("✅ IntentClassification validation works")
        
        # Test conversation context
        context = ConversationContext()
        context.add_topic("test")
        context.add_flow_step("validation")
        assert "test" in context.last_topics
        assert "validation" in context.conversation_flow
        print("✅ ConversationContext methods work")
        
        print("\n🎉 All ConversationAgent components validated successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Validation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(validate_conversation_agent())
    sys.exit(0 if success else 1)
