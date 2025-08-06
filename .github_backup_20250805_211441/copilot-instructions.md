# SmartHome Project - GitHub Copilot Instructions

## 🏠 Project Overview
This is a **SmartHome** project with two main components:
1. **Backend**: Django REST API (developed by team member)
2. **Frontend**: Scalable Telegram Bot + Future React Native Web UI (your responsibility)

## 🎯 Project Architecture & Structure
- **Backend**: `/backend/` - Django project with apps: `core`, `Listing`, `smarthome`
- **Frontend**: `/frontend/` - Telegram bot and future React Native components
- **Separation of Concerns**: Backend and frontend are completely separate projects
- **API Communication**: Frontend consumes REST API endpoints from Django backend

## 🔧 Code Quality Standards

### **Clean Code Principles**
- Write self-documenting code with meaningful variable and function names
- No dead code, no duplicate services, no unused imports
- Follow DRY (Don't Repeat Yourself) principle
- Implement proper error handling and logging
- Use type hints in Python code
- Write comprehensive docstrings for functions and classes

### **Code Structure & Patterns**
- **Service Layer Pattern**: Separate business logic from presentation layer
- **Repository Pattern**: Abstract data access layer
- **Dependency Injection**: Use dependency injection for better testability
- **Modular Design**: Create reusable, loosely coupled components
- **Scalable Architecture**: Design for growth and maintainability

### **Python/Django Best Practices**
- Follow PEP 8 style guidelines
- Use virtual environments for dependency management
- Implement proper database migrations
- Use Django's built-in security features
- Write unit tests and integration tests
- Use environment variables for configuration
- Implement proper logging with different levels
- Follow Django's MVT (Model-View-Template) pattern

### **Bot Development Best Practices**
- Implement proper error handling for bot commands
- Use middleware for common functionality
- Implement rate limiting and flood protection
- Use proper session management
- Implement graceful degradation for API failures
- Use webhook instead of polling for better performance
- Implement proper state management for conversational flows

## ♿ Accessibility & User Experience
- Follow established accessibility patterns
- Implement clear user feedback and error messages
- Provide help commands and usage instructions
- Support multiple languages where applicable
- Ensure responsive design for web components
- Implement proper keyboard navigation
- Use semantic markup and ARIA labels

## 🚨 Development Guidelines

### **Do NOT Invent**
- Do not create endpoints or API beyond the existing specification
- Do not invent new database schemas without team approval
- Do not create UI components beyond the defined requirements
- Stick to established patterns and conventions

### **Reuse Existing Patterns**
- Leverage existing Django apps and models
- Reuse existing API endpoints when possible
- Follow established coding conventions in the codebase
- Use existing utility functions and helpers
- Maintain consistency with current architecture

### **Code Review Focus**
- Ensure code follows current project structure and conventions
- Verify scalability and professional implementation
- Check for proper error handling and edge cases
- Validate security best practices
- Confirm test coverage and documentation

## 🔍 Technology Stack

### **Backend (Reference Only)**
- **Framework**: Django + Django REST Framework
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: Django's built-in auth system
- **API**: RESTful endpoints with proper serializers

### **Frontend (Your Focus)**
- **Primary**: Python Telegram Bot (python-telegram-bot library)
- **Future**: React Native for cross-platform web/mobile UI
- **HTTP Client**: requests/aiohttp for API communication
- **State Management**: Session-based for bot conversations
- **Deployment**: Docker containers for scalability

## 📋 Required Clarification Process

### **If Clarification Needed**
Before proceeding with any implementation, if requirements are unclear:

1. **Stop immediately** and create a "## Clarifying Questions" section
2. **List specific questions** about:
   - Unclear requirements or specifications
   - Missing API endpoints or data structures
   - Undefined user flows or business logic
   - Integration points that need clarification
   - Performance or scalability requirements
3. **Do not proceed** without clear answers
4. **Request specific examples** or acceptance criteria when needed

## 📊 Reporting Template

When completing tasks, always follow this structured reporting format:

```markdown
## ✅ **Step X.Y: [Step Name] - COMPLETED**

**What was implemented:**
- ✅ **Main Feature**: Brief description of the primary functionality
- ✅ **Key Components**: List of components/modules created or modified
- ✅ **Integration**: How it connects to existing system/API

**Key files touched/created:**
```
- `path/to/file` - Description of what was added/modified
- `path/to/service` - Service layer updates and business logic
- `path/to/test` - Test files and coverage additions
```

**Notable decisions:**
- **Technical Choice**: Explanation of architectural decisions made
- **Pattern Implementation**: Which design patterns were used and why
- **Performance Considerations**: Any optimizations or scalability measures

**Testing & Validation:**
- **Unit Tests**: Coverage and test cases added
- **Integration Tests**: API/bot command testing
- **Manual Testing**: User flow validation

**✅ Step X.Y Complete!**
```

## 🔒 Security Best Practices
- Validate all user inputs and API responses
- Implement proper authentication and authorization
- Use environment variables for sensitive configuration
- Sanitize data before database operations
- Implement rate limiting and DDoS protection
- Use HTTPS for all external communications
- Follow OWASP security guidelines
- Implement proper session management and token handling

## 🧪 Testing Requirements
- Write unit tests for all business logic
- Create integration tests for API interactions
- Test bot commands and user flows
- Implement error scenario testing
- Use mocking for external dependencies
- Maintain minimum 80% code coverage
- Write performance tests for critical paths

## 📈 Performance & Scalability
- Implement proper caching strategies
- Use async/await for I/O operations
- Optimize database queries and API calls
- Implement connection pooling
- Use background tasks for heavy operations
- Monitor and log performance metrics
- Design for horizontal scaling

This instruction set ensures consistent, high-quality development that aligns with professional standards and project requirements.
