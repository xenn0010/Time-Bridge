"""
Pydantic schemas for User API
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    name: str
    timezone: str = Field(default="UTC", description="User timezone (e.g., America/New_York)")

class UserResponse(BaseModel):
    user_id: str
    email: EmailStr
    name: str
    timezone: str
    created_at: datetime

class UserContext(BaseModel):
    user_id: str
    key_topics: str
    emotional_tone: str
    last_message: str
    last_session_date: Optional[datetime]
    conversation_count: int
    recent_topics: List[str]
    full_history: List[dict]

class AvailabilityWindow(BaseModel):
    day: str  # monday, tuesday, etc.
    start_time: str  # HH:MM format
    end_time: str

class UserSchedule(BaseModel):
    timezone: str
    availability_windows: List[AvailabilityWindow]
    session_duration_minutes: int = 30

class UserScheduleResponse(BaseModel):
    user_id: str
    timezone: str
    next_available_slot: Optional[datetime]
    schedule_updated: bool
