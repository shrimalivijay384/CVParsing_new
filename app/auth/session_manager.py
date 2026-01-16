"""
Session Management Module
Handles session creation, validation, and inactivity timeout

Features:
- Session creation with unique tokens
- Inactivity timeout (120 seconds default)
- Automatic session expiration
- Session data persistence
- Activity tracking
"""

import uuid
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import json
from pathlib import Path


class SessionManager:
    """Manages user sessions with inactivity timeout"""
    
    def __init__(self, inactivity_timeout: int = 120, session_dir: str = 'sessions'):
        """
        Initialize session manager
        
        Args:
            inactivity_timeout: Seconds of inactivity before session expires (default: 120)
            session_dir: Directory to store session files
        """
        self.inactivity_timeout = inactivity_timeout
        self.session_dir = Path(session_dir)
        self.session_dir.mkdir(exist_ok=True)
        
        # In-memory session storage (for development)
        # In production, use Redis or database
        self.sessions = {}
    
    def create_session(self, user_id: int, username: str, role: str) -> str:
        """
        Create a new session for a user
        
        Args:
            user_id: Unique user ID
            username: Username of the user
            role: User role (admin, analyst, recruiter, viewer)
            
        Returns:
            Session token (UUID)
        """
        session_token = str(uuid.uuid4())
        current_time = time.time()
        
        # Session data structure
        session_data = {
            'token': session_token,
            'user_id': user_id,
            'username': username,
            'role': role,
            'created_at': current_time,
            'last_activity': current_time,
            'expires_at': current_time + self.inactivity_timeout,
            'is_active': True
        }
        
        # Store in memory (production: use Redis)
        self.sessions[session_token] = session_data
        
        # Also save to file for persistence
        self._save_session_to_file(session_token, session_data)
        
        return session_token
    
    def validate_session(self, session_token: str) -> tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Validate if session is still active
        
        Args:
            session_token: Session token to validate
            
        Returns:
            Tuple of (is_valid, session_data, message)
        """
        if not session_token or session_token not in self.sessions:
            return False, None, "Session not found"
        
        session_data = self.sessions[session_token]
        current_time = time.time()
        
        # Check if session has expired
        if current_time > session_data['expires_at']:
            # Session expired due to inactivity
            self._destroy_session(session_token)
            return False, None, "Session expired due to inactivity"
        
        # Session is valid - update last activity
        session_data['last_activity'] = current_time
        session_data['expires_at'] = current_time + self.inactivity_timeout
        
        return True, session_data, None
    
    def update_activity(self, session_token: str) -> bool:
        """
        Update the last activity timestamp for a session
        
        Args:
            session_token: Session token to update
            
        Returns:
            True if successful, False otherwise
        """
        if session_token not in self.sessions:
            return False
        
        session_data = self.sessions[session_token]
        current_time = time.time()
        
        # Check if already expired
        if current_time > session_data['expires_at']:
            self._destroy_session(session_token)
            return False
        
        # Update activity
        session_data['last_activity'] = current_time
        session_data['expires_at'] = current_time + self.inactivity_timeout
        
        return True
    
    def get_session_info(self, session_token: str) -> Optional[Dict[str, Any]]:
        """
        Get session information
        
        Args:
            session_token: Session token
            
        Returns:
            Session data or None if invalid/expired
        """
        is_valid, session_data, _ = self.validate_session(session_token)
        return session_data if is_valid else None
    
    def get_time_until_expiry(self, session_token: str) -> Optional[float]:
        """
        Get seconds until session expires
        
        Args:
            session_token: Session token
            
        Returns:
            Seconds until expiry, or None if invalid
        """
        if session_token not in self.sessions:
            return None
        
        session_data = self.sessions[session_token]
        current_time = time.time()
        
        time_until_expiry = session_data['expires_at'] - current_time
        return max(0, time_until_expiry)
    
    def destroy_session(self, session_token: str) -> bool:
        """
        Destroy a session (logout)
        
        Args:
            session_token: Session token to destroy
            
        Returns:
            True if successful, False if not found
        """
        return self._destroy_session(session_token)
    
    def _destroy_session(self, session_token: str) -> bool:
        """
        Internal method to destroy a session
        
        Args:
            session_token: Session token to destroy
            
        Returns:
            True if successful
        """
        if session_token in self.sessions:
            del self.sessions[session_token]
            
            # Remove session file
            session_file = self.session_dir / f"{session_token}.json"
            if session_file.exists():
                session_file.unlink()
            
            return True
        
        return False
    
    def _save_session_to_file(self, session_token: str, session_data: Dict[str, Any]) -> None:
        """
        Save session to file for persistence
        
        Args:
            session_token: Session token
            session_data: Session data to save
        """
        try:
            session_file = self.session_dir / f"{session_token}.json"
            with open(session_file, 'w') as f:
                json.dump(session_data, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save session to file: {e}")
    
    def cleanup_expired_sessions(self) -> int:
        """
        Remove all expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        current_time = time.time()
        expired_tokens = [
            token for token, data in self.sessions.items()
            if current_time > data['expires_at']
        ]
        
        for token in expired_tokens:
            self._destroy_session(token)
        
        return len(expired_tokens)
    
    def get_active_sessions_count(self) -> int:
        """Get count of active sessions"""
        # Clean up expired first
        self.cleanup_expired_sessions()
        return len(self.sessions)
    
    def get_user_sessions(self, user_id: int) -> list[Dict[str, Any]]:
        """
        Get all sessions for a specific user
        
        Args:
            user_id: User ID to find sessions for
            
        Returns:
            List of session data for the user
        """
        user_sessions = []
        current_time = time.time()
        
        for token, session_data in self.sessions.items():
            # Skip expired sessions
            if current_time > session_data['expires_at']:
                continue
            
            if session_data['user_id'] == user_id:
                user_sessions.append(session_data)
        
        return user_sessions
    
    def revoke_user_sessions(self, user_id: int, except_token: Optional[str] = None) -> int:
        """
        Revoke all sessions for a user (e.g., when password changed)
        
        Args:
            user_id: User ID to revoke sessions for
            except_token: Session token to keep active (optional)
            
        Returns:
            Number of sessions revoked
        """
        tokens_to_revoke = [
            token for token, session_data in self.sessions.items()
            if session_data['user_id'] == user_id and token != except_token
        ]
        
        count = 0
        for token in tokens_to_revoke:
            if self._destroy_session(token):
                count += 1
        
        return count
