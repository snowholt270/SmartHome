"""
Session management utilities for Telegram bot users.

This module provides functions to manage user sessions, conversation state,
search history, and user preferences.
"""

import logging
import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict, field
from enum import Enum

from ..models.property import SearchFilters


logger = logging.getLogger(__name__)


class ConversationState(Enum):
    """Conversation states for bot interactions."""
    IDLE = "idle"
    SEARCHING = "searching"
    FILTERING = "filtering"
    VIEWING_DETAILS = "viewing_details"
    INTERESTED = "interested"
    CONTACTING_AGENT = "contacting_agent"
    ASKING_AI = "asking_ai"


@dataclass
class UserSession:
    """User session data structure."""
    user_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    state: ConversationState = ConversationState.IDLE
    current_search: Optional[SearchFilters] = None
    current_page: int = 1
    last_results: List[Dict[str, Any]] = field(default_factory=list)
    search_history: List[Dict[str, Any]] = field(default_factory=list)
    interested_properties: List[int] = field(default_factory=list)
    preferences: Dict[str, Any] = field(default_factory=dict)
    last_activity: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)


class SessionManager:
    """Manage user sessions and conversation state."""
    
    def __init__(self, session_timeout_hours: int = 24):
        """
        Initialize session manager.
        
        Args:
            session_timeout_hours: Hours after which inactive sessions expire
        """
        self._sessions: Dict[int, UserSession] = {}
        self._session_timeout = timedelta(hours=session_timeout_hours)
        logger.info(f"SessionManager initialized with {session_timeout_hours}h timeout")
    
    async def get_session(self, user_id: int, user_data: Optional[Dict[str, Any]] = None) -> UserSession:
        """
        Get or create a user session.
        
        Args:
            user_id: Telegram user ID
            user_data: Optional user data from Telegram
            
        Returns:
            UserSession object
        """
        # Clean expired sessions first
        await self._cleanup_expired_sessions()
        
        # Get existing session or create new one
        if user_id in self._sessions:
            session = self._sessions[user_id]
            session.last_activity = datetime.now()
            
            # Update user data if provided
            if user_data:
                session.username = user_data.get('username')
                session.first_name = user_data.get('first_name')
                session.last_name = user_data.get('last_name')
        else:
            # Create new session
            session = UserSession(
                user_id=user_id,
                username=user_data.get('username') if user_data else None,
                first_name=user_data.get('first_name') if user_data else None,
                last_name=user_data.get('last_name') if user_data else None
            )
            self._sessions[user_id] = session
            logger.info(f"Created new session for user {user_id}")
        
        return session
    
    async def update_session_state(self, user_id: int, state: ConversationState) -> None:
        """
        Update user's conversation state.
        
        Args:
            user_id: Telegram user ID
            state: New conversation state
        """
        if user_id in self._sessions:
            self._sessions[user_id].state = state
            self._sessions[user_id].last_activity = datetime.now()
            logger.debug(f"Updated user {user_id} state to {state.value}")
        else:
            logger.warning(f"Attempted to update state for non-existent session: {user_id}")
    
    async def save_search_filters(self, user_id: int, filters: SearchFilters) -> None:
        """
        Save current search filters for user.
        
        Args:
            user_id: Telegram user ID
            filters: Search filters to save
        """
        session = await self.get_session(user_id)
        session.current_search = filters
        session.last_activity = datetime.now()
        
        # Add to search history (keep last 10)
        search_entry = {
            'filters': asdict(filters),
            'timestamp': datetime.now().isoformat()
        }
        session.search_history.insert(0, search_entry)
        session.search_history = session.search_history[:10]
        
        logger.debug(f"Saved search filters for user {user_id}")
    
    async def save_search_results(
        self, 
        user_id: int, 
        results: List[Dict[str, Any]], 
        current_page: int = 1
    ) -> None:
        """
        Save search results for user.
        
        Args:
            user_id: Telegram user ID
            results: Search results to save
            current_page: Current page number
        """
        session = await self.get_session(user_id)
        session.last_results = results
        session.current_page = current_page
        session.last_activity = datetime.now()
        
        logger.debug(f"Saved {len(results)} search results for user {user_id}")
    
    async def add_interested_property(self, user_id: int, property_id: int) -> None:
        """
        Add property to user's interested list.
        
        Args:
            user_id: Telegram user ID
            property_id: Property ID to add
        """
        session = await self.get_session(user_id)
        
        if property_id not in session.interested_properties:
            session.interested_properties.append(property_id)
            session.last_activity = datetime.now()
            logger.info(f"User {user_id} expressed interest in property {property_id}")
        else:
            logger.debug(f"Property {property_id} already in interested list for user {user_id}")
    
    async def remove_interested_property(self, user_id: int, property_id: int) -> None:
        """
        Remove property from user's interested list.
        
        Args:
            user_id: Telegram user ID
            property_id: Property ID to remove
        """
        session = await self.get_session(user_id)
        
        if property_id in session.interested_properties:
            session.interested_properties.remove(property_id)
            session.last_activity = datetime.now()
            logger.info(f"Removed property {property_id} from user {user_id} interested list")
    
    async def get_interested_properties(self, user_id: int) -> List[int]:
        """
        Get user's interested properties.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            List of property IDs
        """
        session = await self.get_session(user_id)
        return session.interested_properties.copy()
    
    async def update_preferences(self, user_id: int, preferences: Dict[str, Any]) -> None:
        """
        Update user preferences.
        
        Args:
            user_id: Telegram user ID
            preferences: User preferences to update
        """
        session = await self.get_session(user_id)
        session.preferences.update(preferences)
        session.last_activity = datetime.now()
        
        logger.debug(f"Updated preferences for user {user_id}: {list(preferences.keys())}")
    
    async def get_search_history(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Get user's search history.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            List of search history entries
        """
        session = await self.get_session(user_id)
        return session.search_history.copy()
    
    async def clear_session(self, user_id: int) -> None:
        """
        Clear user session data.
        
        Args:
            user_id: Telegram user ID
        """
        if user_id in self._sessions:
            del self._sessions[user_id]
            logger.info(f"Cleared session for user {user_id}")
    
    async def reset_conversation_state(self, user_id: int) -> None:
        """
        Reset user's conversation state to idle.
        
        Args:
            user_id: Telegram user ID
        """
        session = await self.get_session(user_id)
        session.state = ConversationState.IDLE
        session.last_activity = datetime.now()
        
        logger.debug(f"Reset conversation state for user {user_id}")
    
    async def get_active_sessions_count(self) -> int:
        """
        Get count of active sessions.
        
        Returns:
            Number of active sessions
        """
        await self._cleanup_expired_sessions()
        return len(self._sessions)
    
    async def get_session_stats(self) -> Dict[str, Any]:
        """
        Get session statistics.
        
        Returns:
            Dictionary with session statistics
        """
        await self._cleanup_expired_sessions()
        
        if not self._sessions:
            return {
                'total_sessions': 0,
                'active_states': {},
                'avg_session_age_hours': 0,
                'avg_searches_per_user': 0
            }
        
        # Count states
        state_counts = {}
        total_searches = 0
        total_age_seconds = 0
        
        for session in self._sessions.values():
            state = session.state.value
            state_counts[state] = state_counts.get(state, 0) + 1
            total_searches += len(session.search_history)
            
            age = datetime.now() - session.created_at
            total_age_seconds += age.total_seconds()
        
        return {
            'total_sessions': len(self._sessions),
            'active_states': state_counts,
            'avg_session_age_hours': round(total_age_seconds / len(self._sessions) / 3600, 2),
            'avg_searches_per_user': round(total_searches / len(self._sessions), 2)
        }
    
    async def _cleanup_expired_sessions(self) -> None:
        """Clean up expired sessions."""
        now = datetime.now()
        expired_users = []
        
        for user_id, session in self._sessions.items():
            if now - session.last_activity > self._session_timeout:
                expired_users.append(user_id)
        
        for user_id in expired_users:
            del self._sessions[user_id]
            logger.debug(f"Cleaned up expired session for user {user_id}")
        
        if expired_users:
            logger.info(f"Cleaned up {len(expired_users)} expired sessions")
    
    def to_dict(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Convert session to dictionary (for serialization).
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            Session data as dictionary or None if not found
        """
        if user_id not in self._sessions:
            return None
        
        session = self._sessions[user_id]
        data = asdict(session)
        
        # Convert datetime objects to ISO strings
        data['last_activity'] = session.last_activity.isoformat()
        data['created_at'] = session.created_at.isoformat()
        
        # Convert state enum to string
        data['state'] = session.state.value
        
        # Convert search filters to dict if present
        if session.current_search:
            data['current_search'] = asdict(session.current_search)
        
        return data
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        Load session from dictionary (for deserialization).
        
        Args:
            data: Session data as dictionary
        """
        user_id = data['user_id']
        
        # Convert datetime strings back to datetime objects
        last_activity = datetime.fromisoformat(data['last_activity'])
        created_at = datetime.fromisoformat(data['created_at'])
        
        # Convert state string back to enum
        state = ConversationState(data['state'])
        
        # Convert search filters dict back to SearchFilters if present
        current_search = None
        if data.get('current_search'):
            current_search = SearchFilters(**data['current_search'])
        
        session = UserSession(
            user_id=user_id,
            username=data.get('username'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            state=state,
            current_search=current_search,
            current_page=data.get('current_page', 1),
            last_results=data.get('last_results', []),
            search_history=data.get('search_history', []),
            interested_properties=data.get('interested_properties', []),
            preferences=data.get('preferences', {}),
            last_activity=last_activity,
            created_at=created_at
        )
        
        self._sessions[user_id] = session
        logger.debug(f"Loaded session for user {user_id}")
