"""
Session Management Endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from api.schemas.session import SessionCreate, SessionResponse, SessionStatus
from api.services.session_service import SessionService
from api.dependencies import get_current_user
from typing import List
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/start", response_model=SessionResponse)
async def start_session(
    session_data: SessionCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Start a new conversation session
    """
    logger.info(f"Starting session for user: {session_data.user_id}")

    service = SessionService()
    session = await service.start_session(session_data.user_id)

    return session

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get session details by ID
    """
    service = SessionService()
    session = await service.get_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return session

@router.get("/{session_id}/status", response_model=SessionStatus)
async def get_session_status(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get real-time session status
    """
    service = SessionService()
    status = await service.get_session_status(session_id)

    if not status:
        raise HTTPException(status_code=404, detail="Session not found")

    return status

@router.post("/{session_id}/end")
async def end_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    End an active session
    """
    logger.info(f"Ending session: {session_id}")

    service = SessionService()
    result = await service.end_session(session_id)

    if not result:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session_id,
        "status": "ended",
        "message": "Session ended successfully"
    }

@router.get("/", response_model=List[SessionResponse])
async def list_sessions(
    user_id: str = None,
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """
    List sessions (optionally filtered by user)
    """
    service = SessionService()
    sessions = await service.list_sessions(user_id=user_id, limit=limit)

    return sessions
