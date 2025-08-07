"""
SmartHome Real Estate Bot - Agents Package
Multi-agent system powered by LangGraph for intelligent property search and recommendations
"""

from .base_agent import BasePropertyAgent
from .search_agent import PropertySearchAgent
from .conversation_agent import ConversationAgent
from .recommendation_agent import RecommendationAgent

__all__ = [
    "BasePropertyAgent",
    "PropertySearchAgent", 
    "ConversationAgent",
    "RecommendationAgent",
]

# Version info
__version__ = "1.0.0"
__author__ = "SmartHome Bot Team"
__description__ = "LangGraph-powered multi-agent system for real estate operations"
