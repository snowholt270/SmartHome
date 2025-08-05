#!/usr/bin/env python3
"""
Quick test script to validate bot configuration and imports.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("🔧 Testing SmartHome Bot Configuration...")
    
    # Test settings loading
    print("1. Testing settings loading...")
    from config.settings import Settings
    settings = Settings()
    print(f"   ✅ Settings loaded successfully")
    print(f"   📡 Bot Token: {settings.telegram_bot_token[:10]}...")
    print(f"   🤖 Gemini Key: {settings.gemini_api_key[:10]}...")
    print(f"   🌐 Backend URL: {settings.django_api_base_url}")
    
    # Test main imports
    print("2. Testing main imports...")
    from src.handlers.bot_handlers import BotHandlers
    from src.services.api_client import PropertyAPIService
    from src.ai.gemini_service import PropertySearchAI
    from src.utils.session_manager import SessionManager
    from src.utils.formatting import PropertyFormatter
    print("   ✅ All main imports successful")
    
    # Test service initialization
    print("3. Testing service initialization...")
    api_service = PropertyAPIService(base_url=settings.django_api_base_url)
    ai_service = PropertySearchAI(api_key=settings.gemini_api_key)
    session_manager = SessionManager()
    formatter = PropertyFormatter()
    print("   ✅ All services initialized successfully")
    
    print("\n🎉 All tests passed! The bot is ready to run.")
    print("\n📝 To start the bot:")
    print("   1. Make sure Django backend is running: python manage.py runserver")
    print("   2. Run the bot: python main.py")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
