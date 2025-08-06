---
mode: ask
description: Perform comprehensive code review focusing on quality, security, and best practices
tools: ['codebase', 'search', 'findTestFiles']
---

# Code Review Prompt

Perform a comprehensive code review of the selected code or files. Focus on the following areas:

## Review Checklist

### 🏗️ **Architecture & Design**
- [ ] Follows established project patterns and conventions
- [ ] Proper separation of concerns and single responsibility principle
- [ ] Scalable and maintainable code structure
- [ ] Appropriate use of design patterns

### 🐍 **Python Code Quality**
- [ ] Follows PEP 8 style guidelines
- [ ] Proper use of type hints and docstrings
- [ ] No unused imports or dead code
- [ ] Meaningful variable and function names
- [ ] Appropriate error handling and logging

### 🔒 **Security**
- [ ] Input validation and sanitization
- [ ] Proper authentication and authorization
- [ ] No hardcoded secrets or credentials
- [ ] SQL injection prevention
- [ ] XSS and CSRF protection where applicable

### 🚀 **Performance**
- [ ] Efficient algorithms and data structures
- [ ] Proper database query optimization
- [ ] Appropriate use of caching
- [ ] Async/await patterns for I/O operations
- [ ] Resource management and cleanup

### 🧪 **Testing & Documentation**
- [ ] Adequate test coverage
- [ ] Clear and comprehensive documentation
- [ ] Proper error scenario testing
- [ ] Integration test coverage

### 🤖 **Bot-Specific (if applicable)**
- [ ] Proper error handling for bot interactions
- [ ] User-friendly error messages
- [ ] Conversation flow validation
- [ ] Rate limiting and flood protection

## Review Process

1. **Analyze the codebase structure** - Review file organization and module dependencies
2. **Check code quality** - Verify adherence to coding standards and best practices
3. **Security review** - Identify potential security vulnerabilities
4. **Performance analysis** - Look for optimization opportunities
5. **Test coverage** - Verify adequate testing and documentation

## Expected Output

Provide detailed feedback in this format:

### ✅ **Strengths**
- List what the code does well
- Highlight good practices and patterns used

### ⚠️ **Issues Found**
- **Critical**: Security vulnerabilities, major bugs
- **High**: Performance issues, architectural problems
- **Medium**: Code quality improvements, minor bugs
- **Low**: Style issues, documentation gaps

### 🔧 **Recommendations**
- Specific actionable improvements
- Code examples for fixes
- Performance optimization suggestions
- Security hardening recommendations

### 📋 **Action Items**
- [ ] Prioritized list of changes to implement
- [ ] Testing requirements
- [ ] Documentation updates needed

## File to Review
${selection}
