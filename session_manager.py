"""
Session Manager
Persistent conversation sessions with file storage
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SessionManager:
    """Manage persistent conversation sessions"""
    
    def __init__(self, sessions_dir="sessions"):
        """
        Initialize session manager
        
        Args:
            sessions_dir: Directory to store session files
        """
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
    
    def create_session(self, session_id: str, user_name: str = "User") -> Dict:
        """
        Create a new session
        
        Args:
            session_id: Unique session identifier
            user_name: User display name
            
        Returns:
            Session data dictionary
        """
        session_data = {
            'session_id': session_id,
            'user_name': user_name,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'conversation_history': [],
            'document_context': [],
            'settings': {
                'k': 4,  # Number of chunks to retrieve
                'temperature': 0.3
            }
        }
        
        self._save_session(session_id, session_data)
        logger.info(f"Created new session: {session_id}")
        
        return session_data
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """
        Load a session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None if not found
        """
        session_file = self.sessions_dir / f"{session_id}.json"
        
        if not session_file.exists():
            return None
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            logger.info(f"Loaded session: {session_id}")
            return session_data
        except Exception as e:
            logger.error(f"Error loading session {session_id}: {str(e)}")
            return None
    
    def save_conversation(
        self,
        session_id: str,
        question: str,
        answer: str,
        sources: List[Dict],
        context_used: str = ""
    ) -> bool:
        """
        Save a conversation exchange to session
        
        Args:
            session_id: Session identifier
            question: User question
            answer: Assistant answer
            sources: Source documents used
            context_used: Raw context text
            
        Returns:
            Success boolean
        """
        session_data = self.get_session(session_id)
        
        if not session_data:
            # Create new session if doesn't exist
            session_data = self.create_session(session_id)
        
        # Add conversation entry
        entry = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'answer': answer,
            'sources': sources,
            'context_used': context_used
        }
        
        session_data['conversation_history'].append(entry)
        session_data['updated_at'] = datetime.now().isoformat()
        
        return self._save_session(session_id, session_data)
    
    def get_conversation_history(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[Dict]:
        """
        Get conversation history for a session
        
        Args:
            session_id: Session identifier
            limit: Maximum number of entries to return
            
        Returns:
            List of conversation entries
        """
        session_data = self.get_session(session_id)
        
        if not session_data:
            return []
        
        history = session_data.get('conversation_history', [])
        
        if limit:
            history = history[-limit:]
        
        return history
    
    def list_sessions(self) -> List[Dict]:
        """
        List all available sessions
        
        Returns:
            List of session metadata
        """
        sessions = []
        
        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Extract metadata
                sessions.append({
                    'session_id': data['session_id'],
                    'user_name': data.get('user_name', 'User'),
                    'created_at': data['created_at'],
                    'updated_at': data['updated_at'],
                    'message_count': len(data.get('conversation_history', []))
                })
            except Exception as e:
                logger.error(f"Error reading session file {session_file}: {str(e)}")
        
        # Sort by update time (most recent first)
        sessions.sort(key=lambda x: x['updated_at'], reverse=True)
        
        return sessions
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Success boolean
        """
        session_file = self.sessions_dir / f"{session_id}.json"
        
        try:
            if session_file.exists():
                session_file.unlink()
                logger.info(f"Deleted session: {session_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {str(e)}")
            return False
    
    def clear_conversation(self, session_id: str) -> bool:
        """
        Clear conversation history but keep session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Success boolean
        """
        session_data = self.get_session(session_id)
        
        if not session_data:
            return False
        
        session_data['conversation_history'] = []
        session_data['updated_at'] = datetime.now().isoformat()
        
        return self._save_session(session_id, session_data)
    
    def update_session_settings(
        self,
        session_id: str,
        settings: Dict
    ) -> bool:
        """
        Update session settings
        
        Args:
            session_id: Session identifier
            settings: Settings dictionary
            
        Returns:
            Success boolean
        """
        session_data = self.get_session(session_id)
        
        if not session_data:
            return False
        
        session_data['settings'].update(settings)
        session_data['updated_at'] = datetime.now().isoformat()
        
        return self._save_session(session_id, session_data)
    
    def _save_session(self, session_id: str, session_data: Dict) -> bool:
        """
        Save session to file
        
        Args:
            session_id: Session identifier
            session_data: Session data dictionary
            
        Returns:
            Success boolean
        """
        session_file = self.sessions_dir / f"{session_id}.json"
        
        try:
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error saving session {session_id}: {str(e)}")
            return False
    
    def export_session(self, session_id: str, format='json') -> Optional[str]:
        """
        Export session in various formats
        
        Args:
            session_id: Session identifier
            format: Export format ('json', 'txt', 'md')
            
        Returns:
            Exported data as string or None
        """
        session_data = self.get_session(session_id)
        
        if not session_data:
            return None
        
        if format == 'json':
            return json.dumps(session_data, indent=2, ensure_ascii=False)
        
        elif format == 'txt':
            lines = [
                f"Session: {session_data['session_id']}",
                f"Created: {session_data['created_at']}",
                "=" * 60,
                ""
            ]
            
            for entry in session_data['conversation_history']:
                lines.append(f"[{entry['timestamp']}]")
                lines.append(f"Q: {entry['question']}")
                lines.append(f"A: {entry['answer']}")
                lines.append("")
            
            return "\n".join(lines)
        
        elif format == 'md':
            lines = [
                f"# Session: {session_data['session_id']}",
                f"**Created:** {session_data['created_at']}",
                "",
                "---",
                ""
            ]
            
            for entry in session_data['conversation_history']:
                lines.append(f"### {entry['timestamp']}")
                lines.append(f"**Q:** {entry['question']}")
                lines.append(f"**A:** {entry['answer']}")
                lines.append("")
            
            return "\n".join(lines)
        
        return None


if __name__ == "__main__":
    # Test session manager
    print("Testing Session Manager")
    print("=" * 60)
    
    manager = SessionManager("test_sessions")
    
    # Create session
    session = manager.create_session("test-123", "Test User")
    print(f"✓ Created session: {session['session_id']}")
    
    # Save conversation
    manager.save_conversation(
        "test-123",
        "What is Python?",
        "Python is a programming language.",
        [{'source': 'test.pdf', 'chunk_id': 0}]
    )
    print("✓ Saved conversation")
    
    # Get history
    history = manager.get_conversation_history("test-123")
    print(f"✓ Retrieved {len(history)} conversation(s)")
    
    # List sessions
    sessions = manager.list_sessions()
    print(f"✓ Found {len(sessions)} session(s)")


