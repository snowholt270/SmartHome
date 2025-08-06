"""
Simplified Telegram bot handlers for the SmartHome real estate bot.

This module contains essential handlers for the Telegram bot interface.
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

# Telegram Bot imports - these may show linting errors when venv is not active
try:
    from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton  # type: ignore
    from telegram.constants import ParseMode  # type: ignore
    from telegram.ext import (  # type: ignore
        Application,
        CommandHandler,
        MessageHandler,
        CallbackQueryHandler,
        ContextTypes,
        filters,
    )
    TELEGRAM_AVAILABLE = True
except ImportError:
    # Fallbacks for development when telegram is not installed
    TELEGRAM_AVAILABLE = False
    Update = Any
    InlineKeyboardMarkup = Any
    InlineKeyboardButton = Any
    ParseMode = Any
    Application = Any
    CommandHandler = Any
    MessageHandler = Any
    CallbackQueryHandler = Any
    ContextTypes = Any
    filters = Any
    Update = Any
    InlineKeyboardMarkup = Any
    InlineKeyboardButton = Any
    ParseMode = Any
    Application = Any
    CommandHandler = Any
    MessageHandler = Any
    CallbackQueryHandler = Any
    ContextTypes = Any
    filters = Any

from src.models.property import Listing, SearchFilters
from src.services.api_client import PropertyAPIService
from src.ai.gemini_service import PropertySearchAI
from src.utils.formatting import PropertyFormatter
from src.utils.session_manager import SessionManager, ConversationState

logger = logging.getLogger(__name__)


class BotHandlers:
    """Main bot handlers class."""
    
    def __init__(self, bot_token: str, api_service: PropertyAPIService, 
                 search_agent: Any, ai_service: PropertySearchAI, 
                 session_manager: SessionManager, formatter: PropertyFormatter):
        """Initialize bot handlers."""
        self.bot_token = bot_token
        self.api_service = api_service
        self.search_agent = search_agent
        self.ai_service = ai_service
        self.session_manager = session_manager
        self.formatter = formatter
        self.application: Optional[Any] = None
        
    async def start_bot(self) -> None:
        """Start the Telegram bot."""
        if not TELEGRAM_AVAILABLE:
            logger.error("Telegram library not available")
            return
            
        self.application = Application.builder().token(self.bot_token).build()
        
        # Add handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Manual initialization and start for async control
        logger.info("Initializing Telegram bot...")
        await self.application.initialize()
        await self.application.start()
        
        # Start polling without blocking
        logger.info("Starting bot polling...")
        await self.application.updater.start_polling()
        
        logger.info("Bot is now running and listening for messages...")
        
    async def stop_bot(self) -> None:
        """Stop the Telegram bot."""
        if self.application:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            logger.info("Bot stopped successfully")
        
    async def start_command(self, update: Any, context: Any) -> None:
        """Handle /start command."""
        if not TELEGRAM_AVAILABLE:
            return
            
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        logger.info(f"User {user.id} started the bot")
        
        # Initialize user session
        session = await self.session_manager.get_session(user.id, {
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name
        })
        await self.session_manager.update_session_state(user.id, ConversationState.IDLE)

        welcome_message = f"""🏠 **Welcome to SmartHome Bot, {user.first_name}!**

I'm Lumina, your AI-powered real estate assistant. I'm here to help you find the perfect property!

🔍 **What I can do:**
• Search properties with natural language
• Filter by price, location, bedrooms, and more
• Show detailed property information
• Save your favorite properties
• Connect you with agents

📱 **Get Started:**
Use the buttons below or just tell me what you're looking for!

*Example: "I want a 3-bedroom house under $500,000 in downtown"*"""

        # Create welcome keyboard
        keyboard = [
            [
                InlineKeyboardButton("🔍 Start Searching", callback_data="start_search"),
                InlineKeyboardButton("ℹ️ How It Works", callback_data="how_it_works")
            ],
            [
                InlineKeyboardButton("📋 Browse All Properties", callback_data="browse_all")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            welcome_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
        
    async def handle_message(self, update: Any, context: Any) -> None:
        """Handle text messages."""
        if not TELEGRAM_AVAILABLE:
            return
            
        user_id = update.effective_user.id
        message_text = update.message.text
        
        logger.info(f"User {user_id} sent message: {message_text}")
        
        try:
            # Get user session
            session = await self.session_manager.get_session(user_id)
            
            # First, classify the intent to determine which service to use
            intent_result = await self.ai_service.extract_search_intent(message_text)
            intent = intent_result.get('intent', 'other')
            confidence = intent_result.get('confidence', 0.0)
            
            logger.info(f"Intent classified: {intent} (confidence: {confidence})")
            
            # Use PropertySearchAgent only for search-related queries
            if intent == 'search' and confidence > 0.6:
                # Use the search agent for property search workflow
                try:
                    # Run the search agent with user query
                    agent_result = await self.search_agent.search_properties(
                        query=message_text,
                        user_context={"user_id": user_id, "chat_id": update.effective_chat.id}
                    )
                    
                    # Handle agent result
                    if agent_result and agent_result.success and agent_result.results:
                        api_response = agent_result.results
                        properties = api_response.results if api_response.results else []
                        
                        if properties:
                            # Format and display search results
                            await self._display_search_results(update, properties, message_text)
                        else:
                            await update.message.reply_text(
                                "I couldn't find any properties matching your criteria. "
                                "Try adjusting your search or browse all available properties.",
                                reply_markup=InlineKeyboardMarkup([[
                                    InlineKeyboardButton("📋 Browse All", callback_data="browse_all")
                                ]])
                            )
                    else:
                        # Agent didn't return properties, provide helpful response
                        response_text = agent_result.formatted_message if agent_result else None
                        if not response_text:
                            response_text = (
                                "I understand you're looking for properties. Could you provide more details? "
                                "For example: 'I want a 3-bedroom house under $400,000 in downtown'"
                            )
                        await update.message.reply_text(response_text)
                        
                except Exception as agent_error:
                    logger.warning(f"Search agent failed: {agent_error}, falling back to AI service")
                    
                    # Fallback to AI service if agent fails
                    ai_response = await self.ai_service.process_user_query(message_text)
                    
                    if ai_response.get('search_filters'):
                        # Handle property search with filters
                        filters = SearchFilters(**ai_response['search_filters'])
                        await self._handle_property_search(update, filters)
                    else:
                        # Handle general conversation
                        response_text = ai_response.get('response', 
                            "I understand you're looking for properties. Could you provide more details about what you're looking for?")
                        await update.message.reply_text(response_text)
            
            else:
                # Handle non-search queries with the basic AI service
                logger.info(f"Using basic AI service for intent: {intent}")
                
                if intent == 'help':
                    # Show help information
                    await self._show_help_message(update)
                elif intent == 'greeting':
                    # Handle greetings
                    await self._handle_greeting(update)
                else:
                    # Use basic AI service for general conversation
                    ai_response = await self.ai_service.process_user_query(message_text)
                    response_text = ai_response.get('response', 
                        "I'm here to help you find properties! Try asking about specific properties you're looking for.")
                    await update.message.reply_text(response_text)
                
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await update.message.reply_text(
                "I'm sorry, I encountered an error. Please try again or use /start to restart."
            )
    
    async def handle_callback(self, update: Any, context: Any) -> None:
        """Handle callback queries from inline keyboards."""
        if not TELEGRAM_AVAILABLE:
            return
            
        query = update.callback_query
        user_id = query.from_user.id
        data = query.data
        
        logger.info(f"User {user_id} pressed button: {data}")
        
        try:
            await query.answer()
            
            if data == "start_search":
                await self._show_search_options(query)
            elif data == "how_it_works":
                await self._show_how_it_works(query)
            elif data == "browse_all":
                await self._handle_browse_all(query)
            elif data.startswith("property_details_"):
                property_id = int(data.split("_")[-1])
                await self._show_property_details(query, property_id)
            elif data.startswith("page_"):
                page_num = int(data.split("_")[-1])
                await self._handle_pagination(query, page_num)
            else:
                await query.edit_message_text("Unknown action. Please try again.")
                
        except Exception as e:
            logger.error(f"Error handling callback: {e}")
            await query.edit_message_text("An error occurred. Please try again.")
    
    async def _show_search_options(self, query: Any) -> None:
        """Show search type options."""
        message = """🔍 **Choose Your Search Type:**

What type of property are you looking for?"""
        keyboard = [
            [
                InlineKeyboardButton("🏠 Residential", callback_data="search_residential"),
                InlineKeyboardButton("🏢 Commercial", callback_data="search_commercial")
            ],
            [
                InlineKeyboardButton("📋 Browse All", callback_data="browse_all"),
                InlineKeyboardButton("🔧 Advanced Filters", callback_data="advanced_filters")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_how_it_works(self, query: Any) -> None:
        """Show how the bot works."""
        message = """ℹ️ **How SmartHome Bot Works:**

🔍 **Search Methods:**
1. **Natural Language**: Just tell me what you want
   - "3 bedroom house under $400k"
   - "Condo near downtown with parking"

2. **Filters**: Use specific criteria
   - Price range, bedrooms, location
   - Property type, amenities

3. **Browse**: Explore all available properties

🤖 **AI Assistant:**
I understand natural language and can help you:
- Refine your search criteria
- Compare properties
- Answer questions about listings
- Connect you with agents

📱 **Navigation:**
- Use buttons for quick actions
- Type messages for custom searches
- Save favorites for later

Ready to start searching?"""
        keyboard = [
            [InlineKeyboardButton("🔍 Start Searching Now", callback_data="start_search")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _handle_browse_all(self, query: Any) -> None:
        """Handle browsing all properties."""
        try:
            # Get properties from API
            response = await self.api_service.search_properties()
            
            if response.results:
                properties = response.results
                total_count = response.count or len(properties)
                
                # Format results
                message = f"📋 **All Properties** ({total_count} total)\n\n"
                
                for i, prop in enumerate(properties[:5], 1):
                    # Handle both Pydantic models and dictionaries
                    if isinstance(prop, dict):
                        prop_id = prop.get('id', 'N/A')
                        list_price = prop.get('list_price', 'N/A')
                        status = prop.get('status', 'N/A')
                    else:
                        prop_id = getattr(prop, 'id', 'N/A')
                        list_price = getattr(prop, 'list_price', 'N/A')
                        status = getattr(prop, 'status', 'N/A')
                    
                    message += f"**{i}.** Property #{prop_id}\n"
                    message += f"💰 ${list_price}\n"
                    message += f"📍 {status}\n\n"
                
                # Create keyboard with property buttons
                keyboard = []
                for i, prop in enumerate(properties[:5], 1):
                    if isinstance(prop, dict):
                        prop_id = prop.get('id')
                    else:
                        prop_id = getattr(prop, 'id', None)
                        
                    if prop_id:
                        keyboard.append([
                            InlineKeyboardButton(
                                f"📋 Details #{i}", 
                                callback_data=f"property_details_{prop_id}"
                            )
                        ])
                
                if total_count > 5:
                    keyboard.append([
                        InlineKeyboardButton("Next Page ▶️", callback_data="page_2")
                    ])
                
                reply_markup = InlineKeyboardMarkup(keyboard)
                await query.edit_message_text(message, reply_markup=reply_markup)
            else:
                await query.edit_message_text("No properties found. Please try again later.")
                
        except Exception as e:
            logger.error(f"Error browsing properties: {e}")
            await query.edit_message_text("Error loading properties. Please try again.")
    
    async def _show_property_details(self, query: Any, property_id: int) -> None:
        """Show detailed property information."""
        try:
            # Get property details from API
            property_data = await self.api_service.get_property_details(property_id)
            
            if property_data:
                # Handle both Pydantic models and dictionaries
                if isinstance(property_data, dict):
                    list_price = property_data.get('list_price', 'N/A')
                    status = property_data.get('status', 'N/A')
                    property_class = property_data.get('property_class', 'N/A')
                    mls_number = property_data.get('mls_number', 'N/A')
                    address = property_data.get('address', {})
                    city = address.get('city', 'N/A') if isinstance(address, dict) else 'N/A'
                    state = address.get('state', 'N/A') if isinstance(address, dict) else 'N/A'
                    details = property_data.get('details')
                else:
                    list_price = getattr(property_data, 'list_price', 'N/A')
                    status = getattr(property_data, 'status', 'N/A')
                    property_class = getattr(property_data, 'property_class', 'N/A')
                    mls_number = getattr(property_data, 'mls_number', 'N/A')
                    address = getattr(property_data, 'address', None)
                    city = getattr(address, 'city', 'N/A') if address else 'N/A'
                    state = getattr(address, 'state', 'N/A') if address else 'N/A'
                    details = getattr(property_data, 'details', None)
                
                # Format property details
                message = f"""🏠 **Property Details - #{property_id}**

💰 **Price:** ${list_price}
📊 **Status:** {status}
🏠 **Type:** {property_class}
🏷️ **MLS:** {mls_number}

📍 **Location:**
{city}, {state}

📝 **Details:**"""
                
                if details:
                    if isinstance(details, dict):
                        bedrooms = details.get('num_bedrooms')
                        bathrooms = details.get('num_bathrooms')
                    else:
                        bedrooms = getattr(details, 'num_bedrooms', None)
                        bathrooms = getattr(details, 'num_bathrooms', None)
                        
                    if bedrooms:
                        message += f"\n🛏️ Bedrooms: {bedrooms}"
                    if bathrooms:
                        message += f"\n🛁 Bathrooms: {details['num_bathrooms']}"
                    if details.get('sqft'):
                        message += f"\n📐 Square Feet: {details['sqft']}"
                
                keyboard = [
                    [
                        InlineKeyboardButton("❤️ Interested", callback_data=f"interested_{property_id}"),
                        InlineKeyboardButton("📷 Photos", callback_data=f"photos_{property_id}")
                    ],
                    [InlineKeyboardButton("◀️ Back to Results", callback_data="browse_all")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(message, reply_markup=reply_markup)
            else:
                await query.edit_message_text("Property not found. Please try again.")
                
        except Exception as e:
            logger.error(f"Error showing property details: {e}")
            await query.edit_message_text("Error loading property details. Please try again.")
    
    async def _handle_property_search(self, update: Any, filters: SearchFilters) -> None:
        """Handle property search with filters."""
        try:
            # Search using the API service
            response = await self.api_service.search_properties(filters=filters)
            
            if response.results:
                properties = response.results
                total_count = response.count or len(properties)
                
                message = f"🔍 **Search Results** ({total_count} found)\n\n"
                
                for i, prop in enumerate(properties[:5], 1):
                    # Handle both Pydantic models and dictionaries
                    if isinstance(prop, dict):
                        prop_id = prop.get('id', 'N/A')
                        list_price = prop.get('list_price', 'N/A')
                        status = prop.get('status', 'N/A')
                    else:
                        prop_id = getattr(prop, 'id', 'N/A')
                        list_price = getattr(prop, 'list_price', 'N/A')
                        status = getattr(prop, 'status', 'N/A')
                        
                    message += f"**{i}.** Property #{prop_id}\n"
                    message += f"� ${list_price}\n"
                    message += f"📍 {status}\n\n"
                
                # Create keyboard
                keyboard = []
                for i, prop in enumerate(properties[:5], 1):
                    # Handle both Pydantic models and dictionaries
                    if isinstance(prop, dict):
                        prop_id = prop.get('id')
                    else:
                        prop_id = getattr(prop, 'id', None)
                        
                    if prop_id:
                        keyboard.append([
                            InlineKeyboardButton(
                                f"📋 Details #{i}", 
                                callback_data=f"property_details_{prop_id}"
                            )
                        ])
                
                keyboard.append([
                    InlineKeyboardButton("🔍 New Search", callback_data="start_search")
                ])
                
                reply_markup = InlineKeyboardMarkup(keyboard)
                await update.message.reply_text(message, reply_markup=reply_markup)
            else:
                await update.message.reply_text(
                    "No properties found matching your criteria. Try adjusting your search or browse all properties.",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("📋 Browse All", callback_data="browse_all")
                    ]])
                )
                
        except Exception as e:
            logger.error(f"Error searching properties: {e}")
            await update.message.reply_text("Error searching properties. Please try again.")
    
    async def _handle_pagination(self, query: Any, page_num: int) -> None:
        """Handle pagination for search results."""
        # For now, just show a message about pagination
        await query.edit_message_text(f"Pagination to page {page_num} - Feature coming soon!")
    
    async def _display_search_results(self, update: Any, properties: List[Any], original_query: str) -> None:
        """Display search results from the agent."""
        try:
            total_count = len(properties)
            message = f"🔍 **Search Results for: '{original_query}'**\n\n"
            message += f"Found {total_count} matching properties:\n\n"
            
            # Show first 5 properties
            display_properties = properties[:5]
            
            for i, prop in enumerate(display_properties, 1):
                # Handle both Pydantic models and dictionaries
                if isinstance(prop, dict):
                    prop_id = prop.get('id', 'N/A')
                    list_price = prop.get('list_price', 'N/A')
                    address = prop.get('address', {})
                    city = address.get('city', 'N/A') if isinstance(address, dict) else 'N/A'
                    state = address.get('state', 'N/A') if isinstance(address, dict) else 'N/A'
                    details = prop.get('details', {})
                    bedrooms = details.get('num_bedrooms') if isinstance(details, dict) else None
                    bathrooms = details.get('num_bathrooms') if isinstance(details, dict) else None
                else:
                    prop_id = getattr(prop, 'id', 'N/A')
                    list_price = getattr(prop, 'list_price', 'N/A')
                    address = getattr(prop, 'address', None)
                    city = getattr(address, 'city', 'N/A') if address else 'N/A'
                    state = getattr(address, 'state', 'N/A') if address else 'N/A'
                    details = getattr(prop, 'details', None)
                    bedrooms = getattr(details, 'num_bedrooms', None) if details else None
                    bathrooms = getattr(details, 'num_bathrooms', None) if details else None
                
                message += f"**{i}.** Property #{prop_id}\n"
                message += f"💰 ${list_price:,}" if isinstance(list_price, (int, float)) else f"💰 ${list_price}"
                message += f"\n📍 {city}, {state}\n"
                
                if bedrooms or bathrooms:
                    specs = []
                    if bedrooms:
                        specs.append(f"{bedrooms} bed")
                    if bathrooms:
                        specs.append(f"{bathrooms} bath")
                    message += f"🏠 {' • '.join(specs)}\n"
                
                message += "\n"
            
            if total_count > 5:
                message += f"_Showing first 5 of {total_count} results..._\n"
            
            # Create keyboard with property detail buttons
            keyboard = []
            for i, prop in enumerate(display_properties, 1):
                if isinstance(prop, dict):
                    prop_id = prop.get('id')
                else:
                    prop_id = getattr(prop, 'id', None)
                    
                if prop_id:
                    keyboard.append([
                        InlineKeyboardButton(
                            f"📋 View Details #{i}", 
                            callback_data=f"property_details_{prop_id}"
                        )
                    ])
            
            # Add action buttons
            keyboard.append([
                InlineKeyboardButton("🔍 New Search", callback_data="start_search"),
                InlineKeyboardButton("📋 Browse All", callback_data="browse_all")
            ])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(
                message, 
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Error displaying search results: {e}")
            await update.message.reply_text(
                "Found properties but encountered an error displaying them. Please try again."
            )
    
    async def _show_help_message(self, update: Any) -> None:
        """Show help information to the user."""
        help_message = """ℹ️ **How I Can Help You:**

🔍 **Property Search:**
- "Find me a 3-bedroom house under $400k"
- "Houses in Miami with pool"
- "Condos near downtown under $300k"

📋 **Browse Properties:**
- Use the Browse All button
- View detailed property information
- See photos and amenities

🤖 **Ask Questions:**
- "What can you do?"
- "How does this work?"
- "Tell me about available properties"

**Just tell me what you're looking for and I'll help you find the perfect property!**"""

        keyboard = [
            [
                InlineKeyboardButton("🔍 Start Searching", callback_data="start_search"),
                InlineKeyboardButton("📋 Browse All", callback_data="browse_all")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            help_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def _handle_greeting(self, update: Any) -> None:
        """Handle greeting messages."""
        user = update.effective_user
        greeting_message = f"""👋 **Hello {user.first_name}!**

I'm Lumina, your AI real estate assistant. I'm here to help you find the perfect property!

🏠 **What I can do:**
• Search for properties using natural language
• Show detailed property information
• Help you filter by price, location, bedrooms, and more

**Ready to start? Try saying:**
- "I want a 3-bedroom house under $500k"
- "Show me condos in downtown"
- "Browse all properties"

What are you looking for today?"""

        keyboard = [
            [
                InlineKeyboardButton("🔍 Start Searching", callback_data="start_search"),
                InlineKeyboardButton("📋 Browse All", callback_data="browse_all")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            greeting_message,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )


# Export the main class
__all__ = ['BotHandlers']
