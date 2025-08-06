---
description: Python-specific coding guidelines and best practices for the SmartHome project
applyTo: "**/*.py"
---

# Python Development Instructions

## Code Style & Formatting
- Follow PEP 8 style guidelines strictly
- Use 4 spaces for indentation (no tabs)
- Maximum line length of 88 characters (Black formatter standard)
- Use meaningful variable and function names in snake_case
- Use PascalCase for class names
- Use SCREAMING_SNAKE_CASE for constants

## Type Hints & Documentation
- Always use type hints for function parameters and return values
- Use Union, Optional, List, Dict from typing module for complex types
- Write comprehensive docstrings using Google or NumPy style
- Include parameter descriptions, return value info, and example usage
- Use inline comments for complex logic explanations

## Error Handling
- Use specific exception types instead of broad Exception catching
- Always log errors with appropriate log levels
- Implement graceful degradation for non-critical failures
- Use try-except-finally blocks appropriately
- Create custom exception classes for domain-specific errors

## Import Organization
- Group imports in this order: standard library, third-party, local imports
- Use absolute imports whenever possible
- Sort imports alphabetically within each group
- Remove unused imports
- Use `from module import specific_function` sparingly

## Code Structure
- Keep functions small and focused on single responsibility
- Use dataclasses or Pydantic models for structured data
- Implement proper logging with different levels (DEBUG, INFO, WARNING, ERROR)
- Use environment variables for configuration
- Follow the Service Layer Pattern for business logic

## Django-Specific Guidelines
- Use Django's built-in validators and form validation
- Implement proper model relationships and constraints
- Use select_related() and prefetch_related() for query optimization
- Write custom managers for complex queries
- Use Django's migration system properly
- Implement proper permissions and authentication

## Testing Requirements
- Write unit tests using pytest or Django's TestCase
- Use mock objects for external dependencies
- Test both success and failure scenarios
- Maintain at least 80% code coverage
- Use descriptive test names that explain what is being tested
- Separate unit tests from integration tests

## Performance Optimization
- Use list comprehensions and generator expressions appropriately
- Implement proper caching strategies
- Use async/await for I/O bound operations
- Profile code for performance bottlenecks
- Optimize database queries and API calls
- Use connection pooling for database connections

## Security Best Practices
- Validate and sanitize all user inputs
- Use parameterized queries to prevent SQL injection
- Implement proper authentication and authorization
- Use secure coding practices for handling sensitive data
- Follow OWASP guidelines for web application security
- Use environment variables for secrets and API keys
