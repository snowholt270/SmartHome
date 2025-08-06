"""
SmartHome Telegram Bot - Main Entry Point

This is the main entry point for the SmartHome property search Telegram bot.
It initializes all services and starts the bot with proper error handling.
"""

import asyncio
import logging
import sys
from typing import Optional

# Import bot components
from config.settings import Settings
from src.handlers.bot_handlers import BotHandlers
from src.services.api_client import PropertyAPIService
from src.agents.search_agent import PropertySearchAgent
from src.ai.gemini_service import PropertySearchAI
from src.utils.session_manager import SessionManager
from src.utils.formatting import PropertyFormatter
from langchain_google_genai import ChatGoogleGenerativeAI

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class SmartHomeBotApp:
    """Main application class for the SmartHome Telegram bot."""
    
    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize the bot application.
        
        Args:
            settings: Optional settings object (uses default if not provided)
        """
        self.settings = settings or Settings()
        self.api_service: Optional[PropertyAPIService] = None
        self.search_agent: Optional[PropertySearchAgent] = None
        self.ai_service: Optional[PropertySearchAI] = None
        self.session_manager: Optional[SessionManager] = None
        self.formatter: Optional[PropertyFormatter] = None
        self.bot_handlers: Optional[BotHandlers] = None
        
        logger.info("SmartHome Bot Application initialized")
    
    async def initialize_services(self) -> None:
        """Initialize all bot services."""
        try:
            # Initialize core services
            logger.info("Initializing bot services...")
            
            # API service for backend communication
            self.api_service = PropertyAPIService(
                base_url=self.settings.django_api_base_url
            )
            
            # Initialize search agent with API service and Gemini model
            gemini_model = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash-exp",
                temperature=0.1,
                max_tokens=4096,
                google_api_key=self.settings.gemini_api_key
            )
            self.search_agent = PropertySearchAgent(
                api_service=self.api_service,
                gemini_model=gemini_model
            )
            
            # AI service for natural language processing
            self.ai_service = PropertySearchAI(
                api_key=self.settings.gemini_api_key
            )
            
            # Session manager for user state
            self.session_manager = SessionManager(
                session_timeout_hours=24
            )
            
            # Property formatter for Telegram messages
            self.formatter = PropertyFormatter()
            
            # Bot handlers with search agent
            self.bot_handlers = BotHandlers(
                bot_token=self.settings.telegram_bot_token,
                api_service=self.api_service,
                search_agent=self.search_agent,
                ai_service=self.ai_service,
                session_manager=self.session_manager,
                formatter=self.formatter
            )
            
            logger.info("All services initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize services: {e}")
            raise
    
    async def start_bot(self) -> None:
        """Start the Telegram bot."""
        try:
            if not self.bot_handlers:
                await self.initialize_services()
            
            logger.info("Starting SmartHome Telegram Bot...")
            await self.bot_handlers.start_bot()
            
        except Exception as e:
            logger.error(f"Failed to start bot: {e}")
            raise
    
    async def stop_bot(self) -> None:
        """Stop the Telegram bot gracefully."""
        try:
            if self.bot_handlers:
                logger.info("Stopping SmartHome Telegram Bot...")
                await self.bot_handlers.stop_bot()
                
            # Close API service connections
            if self.api_service:
                await self.api_service.close()
                
            logger.info("Bot stopped successfully")
            
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")
            raise
    
    async def run(self) -> None:
        """Run the bot with proper lifecycle management."""
        try:
            await self.initialize_services()
            await self.start_bot()
            
            # Keep running until interrupted
            logger.info("Bot application is running. Press Ctrl+C to stop.")
            while True:
                await asyncio.sleep(1)
            
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            sys.exit(1)
        finally:
            await self.stop_bot()


async def main():
    """Main entry point for the bot application."""
    try:
        # Load settings
        settings = Settings()
        
        # Validate required environment variables
        if not settings.telegram_bot_token:
            logger.error("TELEGRAM_BOT_TOKEN environment variable is required")
            sys.exit(1)
        
        if not settings.gemini_api_key:
            logger.error("GEMINI_API_KEY environment variable is required")
            sys.exit(1)
        
        logger.info("Starting SmartHome Bot Application...")
        logger.info(f"Backend URL: {settings.django_api_base_url}")
        logger.info(f"Debug Mode: {settings.debug}")
        
        # Create and run the bot application
        app = SmartHomeBotApp(settings)
        await app.run()
        
    except Exception as e:
        logger.error(f"Fatal error in main: {e}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)
