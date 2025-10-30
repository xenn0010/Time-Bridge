"""
Session Service
Business logic for session management
"""

from typing import Optional, List
from datetime import datetime
import uuid
import logging
import os
import sys

# Add parent directory to path to import project modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from session_orchestrator import SessionOrchestrator

logger = logging.getLogger(__name__)

class SessionService:
    """
    Service layer for session management
    Integrates with SessionOrchestrator
    """

    def __init__(self):
        self.orchestrator = SessionOrchestrator()
        self.active_sessions = {}  # In-memory storage (replace with Redis/DB)

    async def start_session(self, user_id: str) -> dict:
        """
        Start a new conversation session
        """
        session_id = f"sess_{uuid.uuid4().hex[:12]}"

        # Load previous context
        self.orchestrator.load_context(user_id)
        context = self.orchestrator.current_context

        session = {
            "session_id": session_id,
            "user_id": user_id,
            "status": "active",
            "started_at": datetime.now(),
            "ended_at": None,
            "context_loaded": context is not None,
            "previous_context": context,
            "turn_count": 0,
            "duration_seconds": 0
        }

        self.active_sessions[session_id] = session
        logger.info(f"Created session {session_id} for user {user_id}")

        return session

    async def get_session(self, session_id: str) -> Optional[dict]:
        """
        Get session by ID
        """
        return self.active_sessions.get(session_id)

    async def get_session_status(self, session_id: str) -> Optional[dict]:
        """
        Get session status
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return None

        duration = (datetime.now() - session["started_at"]).total_seconds()

        return {
            "session_id": session_id,
            "status": session["status"],
            "duration_seconds": int(duration),
            "turn_count": session["turn_count"],
            "current_emotional_state": None  # TODO: Track emotional state
        }

    async def end_session(self, session_id: str) -> bool:
        """
        End a session
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return False

        session["status"] = "ended"
        session["ended_at"] = datetime.now()

        logger.info(f"Ended session {session_id}")
        return True

    async def list_sessions(self, user_id: str = None, limit: int = 10) -> List[dict]:
        """
        List sessions, optionally filtered by user
        """
        sessions = list(self.active_sessions.values())

        if user_id:
            sessions = [s for s in sessions if s["user_id"] == user_id]

        return sessions[:limit]
