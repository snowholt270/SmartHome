# Development Configuration

This directory contains configuration files to suppress development-time linting errors while maintaining code functionality.

## Files Overview

### `pyrightconfig.json`
Main Pyright/Pylance configuration that:
- Disables import error reporting for missing packages
- Reduces type checking strictness for development
- Configures Python path resolution

### `.vscode/settings.json`
VS Code specific settings that:
- Points to the virtual environment Python interpreter
- Configures Pylance diagnostic overrides
- Sets up extra paths for module resolution
- Enables automatic environment activation

### `typings/`
Type stub files for packages that may not be available during development:
- `telegram.pyi` - Type definitions for python-telegram-bot
- Provides type safety while suppressing import errors

### `.pylintrc`
Pylint configuration for more lenient linting during development.

### `.pythonpath`
Helper script for Python path configuration.

## Usage

1. **For VS Code**: The settings will be automatically applied when opening the project
2. **For other editors**: Use `pyrightconfig.json` for Pyright/Pylance integration
3. **Virtual Environment**: Always activate the virtual environment for full functionality

## Notes

- These configurations are for **development-time only**
- The actual application still requires proper dependencies installed in the virtual environment
- Runtime functionality is not affected by these linting configurations
- When the virtual environment is active, all imports work correctly
