---
description: Telegram Bot development guidelines and patterns for scalable bot architecture
applyTo: "**/telegram*/**/*.py,**/bot*/**/*.py"
---

# Telegram Bot Development Instructions

## Bot Architecture & Structure
- Use the python-telegram-bot library with Application class
- Implement proper handler hierarchy: ErrorHandler → ConversationHandler → MessageHandler
- Use middleware pattern for common functionality (logging, authentication, rate limiting)
- Separate bot logic into modules: handlers, services, utils, models
- Implement proper state management for conversational flows

## Handler Implementation
- Use ConversationHandler for multi-step user interactions
- Implement proper state transitions and validation
- Use CallbackQueryHandler for inline keyboards
- Implement CommandHandler for bot commands with proper help text
- Use MessageHandler with filters for specific message types

## Error Handling & Resilience
- Implement comprehensive error handling for all bot interactions
- Use try-except blocks around API calls and user interactions
- Implement graceful degradation when backend API is unavailable
- Log all errors with context (user_id, message, timestamp)
- Provide user-friendly error messages and recovery options

## API Integration Patterns
- Use async HTTP clients (aiohttp) for backend API communication
- Implement proper timeout handling and retry mechanisms
- Use circuit breaker pattern for API reliability
- Cache API responses when appropriate
- Implement proper authentication token management

## User Experience & Flow
- Provide clear command descriptions and help text
- Implement intuitive conversation flows with back/cancel options
- Use inline keyboards for better user interaction
- Provide progress indicators for long-running operations
- Implement proper input validation with helpful error messages

## State Management
- Use bot's context for temporary conversation state
- Implement persistent storage for user preferences and session data
- Use proper session cleanup and timeout handling
- Implement user authentication and session validation
- Store minimal necessary data and respect privacy

## Performance & Scalability
- Use webhooks instead of polling for better performance
- Implement proper rate limiting to prevent spam
- Use async/await patterns for non-blocking operations
- Implement connection pooling for database and API connections
- Use background tasks for heavy operations

## Security & Privacy
- Validate all user inputs before processing
- Implement proper user authentication and authorization
- Use secure token storage and transmission
- Implement flood protection and spam detection
- Follow Telegram's Bot API security guidelines
- Respect user privacy and data protection laws

## Testing Strategy
- Write unit tests for all handler functions
- Mock Telegram API calls in tests
- Test conversation flows end-to-end
- Test error scenarios and edge cases
- Use pytest-asyncio for async test functions
- Test bot commands with different user roles

## Deployment & Monitoring
- Use environment variables for configuration
- Implement proper logging with structured format
- Use health checks and monitoring endpoints
- Implement graceful shutdown handling
- Use containerization for deployment
- Monitor bot performance and user metrics

## Code Examples and Patterns

### Handler Structure
```python
async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start command handler with proper error handling."""
    try:
        user = update.effective_user
        await update.message.reply_text(f"Hello {user.first_name}!")
        return MAIN_MENU
    except Exception as e:
        logger.error(f"Error in start_handler: {e}", exc_info=True)
        await update.message.reply_text("Sorry, something went wrong. Please try again.")
        return ConversationHandler.END
```

### API Integration Pattern
```python
async def fetch_from_api(endpoint: str, params: dict = None) -> dict:
    """Fetch data from backend API with proper error handling."""
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{API_BASE_URL}/{endpoint}", params=params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"API error: {response.status}")
                    return None
        except asyncio.TimeoutError:
            logger.error("API timeout")
            return None
        except Exception as e:
            logger.error(f"API error: {e}")
            return None
```
