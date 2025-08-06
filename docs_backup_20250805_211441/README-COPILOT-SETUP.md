# SmartHome Project - Setup and Configuration Guide

## 📁 Project Structure

```
SmartHome/
├── .github/                     # GitHub and Copilot configuration
│   ├── copilot-instructions.md  # Main Copilot instructions
│   ├── instructions/            # Specific instruction files
│   │   ├── python-guidelines.instructions.md
│   │   └── telegram-bot-guidelines.instructions.md
│   ├── prompts/                 # Reusable prompts
│   │   ├── create-bot-command.prompt.md
│   │   ├── create-api-service.prompt.md
│   │   └── code-review.prompt.md
│   └── chatmodes/               # Custom chat modes
│       ├── planning.chatmode.md
│       └── code-review.chatmode.md
├── .vscode/                     # VS Code configuration
│   ├── settings.json           # Workspace settings
│   ├── launch.json             # Debug configurations
│   └── extensions.json         # Recommended extensions
├── backend/                     # Django backend (developed by team)
└── frontend/                   # Your frontend development area
    └── telegramBot/            # Telegram bot implementation
```

## 🤖 GitHub Copilot Configuration

### Custom Instructions
Your project now includes comprehensive custom instructions that will guide Copilot to:
- Follow SmartHome project architecture and patterns
- Implement proper Python and Django best practices
- Create scalable Telegram bot features
- Follow security and performance guidelines
- Use the project's reporting template

### Available Prompts
Use these prompts with `/prompt-name` in chat:

1. **`/create-bot-command`** - Create new Telegram bot commands with proper structure
2. **`/create-api-service`** - Build API integration services
3. **`/code-review`** - Perform comprehensive code reviews

### Custom Chat Modes
Switch between specialized modes:

1. **Planning Mode** - Generate implementation plans without making code changes
2. **Code Review Mode** - Analyze code quality, security, and best practices

## 🛠️ VS Code Setup

### Required Extensions
The workspace recommends essential extensions for:
- Python development and debugging
- GitHub Copilot integration
- Django development support
- Code quality and testing tools

### Debug Configurations
Pre-configured launch configurations for:
- Django backend server
- Telegram bot development
- Python testing with pytest
- Current file debugging

## 🚀 Getting Started

### 1. Enable Copilot Instructions
Make sure this setting is enabled in VS Code:
```json
"github.copilot.chat.codeGeneration.useInstructionFiles": true
```

### 2. Install Recommended Extensions
VS Code will prompt you to install recommended extensions when opening the workspace.

### 3. Use Custom Instructions
All instructions are automatically applied to your Copilot interactions. The system will:
- Apply Python guidelines to `.py` files
- Apply Telegram bot guidelines to bot-related files
- Follow project conventions and reporting templates

### 4. Access Custom Prompts and Modes
- Use `/create-bot-command` to scaffold new bot commands
- Use `/code-review` for comprehensive code analysis
- Switch to "Planning" mode for feature planning
- Switch to "Code Review" mode for quality assessment

## 🖥️ **Running the System**

### **Prerequisites**
1. Ensure both backend and frontend virtual environments are set up
2. Configure your Telegram bot token in the frontend environment
3. Django backend should have database migrations applied

### **Starting the Backend Server**
```bash
# Terminal 1: Django Backend
cd /home/snowholt/coding/python/smarthome/backend
source venv/bin/activate
python manage.py runserver 0.0.0.0:8000
```

The Django API will be available at: `http://localhost:8000`

### **Starting the Telegram Bot**
```bash
# Terminal 2: Telegram Bot (run in separate terminal)
cd /home/snowholt/coding/python/smarthome/frontend/telegramBot
source venv/bin/activate
python main.py
```

The bot will start polling for Telegram messages and connect to the Django backend.

### **System Architecture**
- **Backend**: Django REST API serving property data and listings
- **Frontend**: AI-powered Telegram bot providing user interface
- **Communication**: HTTP requests from bot to Django API endpoints
- **AI Features**: Natural language processing, smart search, personalized recommendations

### **Available Endpoints**
- Property search: `/listing/listings/`
- Property details: `/listing/listings/{id}/`
- Filtering and pagination supported
- Simple and detailed response formats

### **Bot Features**
- 🔍 **Natural Language Search**: "Find 3 bedroom apartments in Miami under $500k"
- 📱 **Inline Keyboards**: Interactive buttons for navigation and actions
- 📄 **Pagination**: Browse properties page by page
- 🖼️ **Rich Media**: Property photos and detailed descriptions
- 🤖 **AI Recommendations**: Smart suggestions based on user preferences
- 📊 **User Session Management**: Maintains conversation context

## 📋 Development Workflow

### **Daily Development Process**
1. **Start Backend**: Run Django server in Terminal 1
2. **Start Bot**: Run Telegram bot in Terminal 2  
3. **Test Integration**: Send messages to bot to test API connectivity
4. **Development**: Use Copilot instructions for feature development

### Creating New Features
1. Switch to **Planning Mode** to design the feature
2. Use **`/create-bot-command`** or **`/create-api-service`** prompts
3. Implement following the generated plan
4. Use **Code Review Mode** to validate implementation

### Code Quality Assurance
1. All code automatically follows project guidelines
2. Custom instructions ensure consistent patterns
3. Use **`/code-review`** prompt for detailed analysis
4. Follow the project's reporting template for progress updates

### **Testing and Debugging**
- Monitor Django logs in Terminal 1 for API requests
- Check bot console output in Terminal 2 for errors
- Use VS Code debug configurations for detailed debugging
- Test bot commands in Telegram to verify functionality

## 🏗️ **Project Goals & Architecture**

### **Current Phase: Property Search Bot**
✅ **Implemented Features:**
- AI-powered natural language property search
- Django backend integration for property listings
- Telegram bot with inline keyboards and pagination
- Rich media support (photos, descriptions, details)
- User session management and conversation context
- Professional error handling and user guidance

### **Target User Experience:**
1. **Search**: User types natural language query ("Find apartments in Miami")
2. **Browse**: Bot shows paginated results with photos and basic info
3. **Details**: User clicks "Get Details" for comprehensive property information
4. **Navigation**: Smooth pagination and menu system
5. **Assistance**: AI suggests improvements and alternatives

### **Future Roadmap:**
- 🏠 **Supplier Interface**: Allow property owners to list properties
- 🔔 **Notifications**: Alert users about new matching properties
- 💰 **Market Analysis**: Price trends and investment insights
- 🗺️ **Location Features**: Map integration and neighborhood data
- 📱 **Multi-platform**: Expand beyond Telegram to web/mobile

## 🔧 Customization

### Adding New Instructions
Create new `.instructions.md` files in `.github/instructions/` with:
```markdown
---
description: "Brief description"
applyTo: "**/*.py"  # File pattern
---

Your instruction content here...
```

### Creating New Prompts
Add `.prompt.md` files in `.github/prompts/` with:
```markdown
---
mode: agent
description: "Prompt description"
tools: ['codebase', 'edit']
---

Your prompt content here...
```

### Custom Chat Modes
Create `.chatmode.md` files in `.github/chatmodes/` with:
```markdown
---
description: "Mode description"
tools: ['codebase', 'search']
---

Mode instructions here...
```

## 📊 Report Template Usage

When completing tasks, always use this format:

```markdown
## ✅ **Step X.Y: [Task Name] - COMPLETED**

**What was implemented:**
- ✅ **Main Feature**: Description
- ✅ **Key Components**: Components created
- ✅ **Integration**: How it connects

**Key files touched/created:**
```
- `path/to/file` - Description
```

**Notable decisions:**
- **Technical Choice**: Explanation
- **Pattern Used**: Design pattern and rationale

**✅ Step X.Y Complete!**
```

This configuration ensures consistent, high-quality development with comprehensive AI assistance tailored to your SmartHome project needs!




----
The Right Prompts to Use:
For Background Processes:

"Create and run a VS Code task to start the Django server in the background"
For Testing/Monitoring:

"Create and run a separate VS Code task to test the API endpoints"
For Checking Outputs:

"Check the output of the Django server task and the API test task"
What You Can Ask Me:
"Start Django server in background task and then test the API in a separate task"
"Run [command] as a background task, then run [other command] in a new task"
"Create tasks for [process1] and [process2] and run them separately"


-----------------
I want to create an AI based telegram chat bot, 
1. We are developing the backend by Django, `backend`, and other teamate works to develop endpoints.
2. The goal is creating an AI powerd chat bot to interact with backend and user, provide UI to user, for the Pitch phase of our startup,
3. The goal is showing the UI interface to user to search from the list of houses (by calling endpoint), page by page, in-line button telegram, each page show a photo, a description, little details, and if user see this as interested, and click on interested/ get details, we will call another endpoint to show the more information, more photos, 
4. in this phase, we just respond to demands, later we will add endpoint to respond to spullyers (the one has house now they want to sell or rent them)
5. It is important that this chat bot will be scalable and professional, user-friendly, while considerign the concerns user may chat, and it always should be ready to react by showing the buttons and menus, photos,




fix this:
Proceed to implement the solution to fix the recommendation issues and pass the all tests,  and verify the following files are using the correct format and rely on right schema as we provided in `backend/Listing/README_API.md`:
1. `frontend/telegramBot/src/agents/recommendation_agent.py`
2. `frontend/telegramBot/src/agents/tools/recommendation_tools.py`
3. `frontend/telegramBot/src/agents/schemas/recommendation_schemas.py`
4. `frontend/telegramBot/tests/test_recommendation_agent.py`
5. `frontend/telegramBot/src/agents/base_agent.py`
6. `frontend/telegramBot/src/services/api_client.py`

