"""
WebSocket Connection Manager
Manages active WebSocket connections for real-time communication
"""

from fastapi import WebSocket
from typing import Dict, List
import logging
import json

logger = logging.getLogger(__name__)

class ConnectionManager:
    """
    Manages WebSocket connections for real-time sessions
    """

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        """
        Accept and store a new WebSocket connection
        """
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"WebSocket connected for session: {session_id}")

    def disconnect(self, session_id: str):
        """
        Remove a WebSocket connection
        """
        if session_id in self.active_connections:
            self.active_connections.pop(session_id)
            logger.info(f"WebSocket disconnected for session: {session_id}")

    async def send_message(self, session_id: str, message: dict):
        """
        Send a message to a specific session
        """
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to {session_id}: {e}")
                self.disconnect(session_id)

    async def send_text(self, session_id: str, text: str):
        """
        Send raw text to a specific session
        """
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_text(text)
            except Exception as e:
                logger.error(f"Error sending text to {session_id}: {e}")
                self.disconnect(session_id)

    async def broadcast(self, message: dict):
        """
        Broadcast a message to all connected sessions
        """
        disconnected = []
        for session_id, connection in self.active_connections.items():
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {session_id}: {e}")
                disconnected.append(session_id)

        # Clean up disconnected sessions
        for session_id in disconnected:
            self.disconnect(session_id)

    def get_connection_count(self) -> int:
        """
        Get number of active connections
        """
        return len(self.active_connections)

# Global connection manager instance
manager = ConnectionManager()
