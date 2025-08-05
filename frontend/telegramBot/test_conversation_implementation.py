#!/usr/bin/env python3
"""
Simple test script to validate ConversationAgent implementation
"""

import sys
import os
import asyncio

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test all imports work correctly"""
    try:
        print("Testing ConversationAgent imports...")
        
        # Test schemas import
        from agents.schemas.conversation_schemas import (
            ConversationRequest, ConversationResponse, IntentClassification, UserIntent
        )
        print("✅ Conversation schemas imported")
        
        # Test tools import
        from agents.tools.conversation_tools import classify_intent_tool
        print("✅ Conversation tools imported")
        
        # Test main agent import
        from agents.conversation_agent import ConversationAgent
        print("✅ ConversationAgent imported")
        
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_basic_functionality():
    """Test basic functionality without external dependencies"""
    try:
        print("\nTesting basic functionality...")
        
        from agents.schemas.conversation_schemas import ConversationRequest, UserIntent, IntentClassification
        
        # Test request creation
        request = ConversationRequest(
            message="Hello world!",
            user_id=12345,
            chat_id=67890
        )
        print("✅ ConversationRequest creation works")
        
        # Test intent classification
        intent = IntentClassification(
            intent=UserIntent.GREETING,
            confidence=0.9,
            entities={},
            reasoning="Test classification"
        )
        print("✅ IntentClassification creation works")
        
        return True
    except Exception as e:
        print(f"❌ Functionality error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("🔍 ConversationAgent Implementation Validation")
    print("=" * 50)
    
    # Test imports
    if not test_imports():
        return False
    
    # Test basic functionality
    if not test_basic_functionality():
        return False
    
    print("\n🎉 All ConversationAgent tests passed!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
