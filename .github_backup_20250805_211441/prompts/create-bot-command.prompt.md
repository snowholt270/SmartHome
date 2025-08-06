---
mode: agent
description: Create a new Telegram bot command with proper error handling, documentation, and testing
tools: ['codebase', 'edit', 'create', 'terminal']
---

# Create Telegram Bot Command

You are tasked with creating a new Telegram bot command for the SmartHome project. Follow these guidelines:

## Implementation Requirements

### 1. Command Structure
- Create the command handler in the appropriate module
- Implement proper error handling and logging
- Add command to the bot's command list and help system
- Include proper type hints and docstrings

### 2. API Integration
- If the command needs backend data, implement proper API calls
- Use async/await patterns for API communication
- Implement proper timeout and error handling
- Cache responses when appropriate

### 3. User Experience
- Provide clear feedback to users
- Implement input validation with helpful error messages
- Use inline keyboards for better interaction when needed
- Support command arguments and help text

### 4. Testing
- Write unit tests for the command handler
- Test both success and error scenarios
- Mock external API calls in tests
- Test with different user inputs and edge cases

## Code Template

Use this template as a starting point:

```python
import logging
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler

logger = logging.getLogger(__name__)

async def your_command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /your_command command.
    
    Args:
        update: The Telegram update object
        context: The callback context
    """
    try:
        user = update.effective_user
        logger.info(f"User {user.id} executed /your_command")
        
        # Implementation here
        
        await update.message.reply_text("Command executed successfully!")
        
    except Exception as e:
        logger.error(f"Error in your_command_handler: {e}", exc_info=True)
        await update.message.reply_text(
            "Sorry, something went wrong. Please try again later."
        )

# Register the handler
def register_handlers(application):
    """Register command handlers with the application."""
    application.add_handler(CommandHandler("your_command", your_command_handler))
```

## What to implement:

**Command Name**: ${input:commandName:Enter the command name (without /)}
**Description**: ${input:description:Describe what this command should do}
**API Endpoint**: ${input:apiEndpoint:Backend API endpoint if needed (optional)}

## Expected Output

Implement the following:
1. Command handler function with proper error handling
2. Unit tests for the command
3. Documentation update (add to help system)
4. Integration with existing bot structure

Reference the existing codebase structure and patterns: [../frontend/telegramBot](../frontend/telegramBot)
