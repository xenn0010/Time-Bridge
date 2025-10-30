"""
Pydantic schemas for Session API
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class SessionCreate(BaseModel):
    user_id: str = Field(..., description="User identifier")

class SessionContext(BaseModel):
    key_topics: str
    emotional_tone: str
    last_message: str
    full_history: List[Dict]

class SessionResponse(BaseModel):
    session_id: str
    user_id: str
    status: str  # active, paused, ended
    started_at: datetime
    ended_at: Optional[datetime] = None
    context_loaded: bool
    previous_context: Optional[SessionContext] = None
    turn_count: int = 0
    duration_seconds: int = 0

class SessionStatus(BaseModel):
    session_id: str
    status: str
    duration_seconds: int
    turn_count: int
    current_emotional_state: Optional[str] = None

class ConversationTurn(BaseModel):
    turn_id: str
    timestamp: datetime
    user_input: str
    ai_response: str
    emotional_tone: str
    duration_ms: int

class SessionHistory(BaseModel):
    session_id: str
    user_id: str
    turns: List[ConversationTurn]
    total_turns: int
    session_duration_seconds: int
