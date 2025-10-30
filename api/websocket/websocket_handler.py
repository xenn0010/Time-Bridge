"""
WebSocket Handler
Handles real-time conversation WebSocket connections
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from api.websocket.connection_manager import manager
from datetime import datetime
import logging
import json
import base64
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from pipelex_integration import PipelexWorkflowRunner

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/sessions/{session_id}/conversation")
async def conversation_websocket(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time conversation

    Client sends:
    - audio_input: Audio data (base64 encoded)
    - video_frame: Video frame data (base64 encoded)
    - text_input: Direct text input
    - end_session: End the session

    Server sends:
    - transcription: Audio-to-text result
    - ai_response: AI generated response
    - status: Processing status updates
    - error: Error messages
    """
    await manager.connect(session_id, websocket)

    # Initialize Pipelex runner
    runner = PipelexWorkflowRunner()
    context = None  # TODO: Load from database
    conversation_history = []

    try:
        # Send connection confirmation
        await manager.send_message(session_id, {
            "type": "connected",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "message": "WebSocket connected successfully"
        })

        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message_type = data.get("type")

            logger.info(f"Received message type: {message_type} for session {session_id}")

            if message_type == "audio_input":
                await handle_audio_input(session_id, data, runner, context, conversation_history)

            elif message_type == "video_frame":
                await handle_video_frame(session_id, data)

            elif message_type == "text_input":
                await handle_text_input(session_id, data, runner, context, conversation_history)

            elif message_type == "end_session":
                await manager.send_message(session_id, {
                    "type": "session_ended",
                    "session_id": session_id,
                    "timestamp": datetime.now().isoformat()
                })
                break

            elif message_type == "ping":
                await manager.send_message(session_id, {
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })

            else:
                await manager.send_message(session_id, {
                    "type": "error",
                    "message": f"Unknown message type: {message_type}"
                })

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session: {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error for session {session_id}: {e}")
        try:
            await manager.send_message(session_id, {
                "type": "error",
                "message": str(e)
            })
        except:
            pass
    finally:
        manager.disconnect(session_id)

async def handle_audio_input(session_id: str, data: dict, runner, context, history):
    """
    Handle audio input from client
    """
    try:
        # Send processing status
        await manager.send_message(session_id, {
            "type": "status",
            "status": "processing",
            "message": "Processing audio..."
        })

        # Decode audio (base64)
        audio_data = data.get("audio_data", "")
        # TODO: Implement actual speech recognition
        # For now, use placeholder text
        transcribed_text = "Audio transcription placeholder"

        # Send transcription
        await manager.send_message(session_id, {
            "type": "transcription",
            "text": transcribed_text,
            "confidence": 0.95,
            "timestamp": datetime.now().isoformat()
        })

        # Process with AI
        user_input = {
            "audio_text": transcribed_text,
            "video_frame_analysis": None,
            "timestamp": datetime.now().isoformat()
        }

        result = runner.process_conversation(user_input, context)

        # Send AI response
        await manager.send_message(session_id, {
            "type": "ai_response",
            "text": result.get("response_text", "No response generated"),
            "emotional_assessment": result.get("emotional_assessment", "Neutral"),
            "timestamp": datetime.now().isoformat()
        })

        # Update history
        history.append({
            "user": transcribed_text,
            "ai": result.get("response_text", "")
        })

    except Exception as e:
        logger.error(f"Error handling audio input: {e}")
        await manager.send_message(session_id, {
            "type": "error",
            "message": f"Error processing audio: {str(e)}"
        })

async def handle_video_frame(session_id: str, data: dict):
    """
    Handle video frame from client
    """
    try:
        # TODO: Implement video frame processing (emotion detection)
        await manager.send_message(session_id, {
            "type": "emotion_detected",
            "emotion": "neutral",
            "confidence": 0.0,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error handling video frame: {e}")

async def handle_text_input(session_id: str, data: dict, runner, context, history):
    """
    Handle direct text input from client
    """
    try:
        text = data.get("text", "")

        # Send processing status
        await manager.send_message(session_id, {
            "type": "status",
            "status": "processing",
            "message": "Generating response..."
        })

        # Process with AI
        user_input = {
            "audio_text": text,
            "video_frame_analysis": None,
            "timestamp": datetime.now().isoformat()
        }

        result = runner.process_conversation(user_input, context)

        # Send AI response
        await manager.send_message(session_id, {
            "type": "ai_response",
            "text": result.get("response_text", "No response generated"),
            "emotional_assessment": result.get("emotional_assessment", "Neutral"),
            "timestamp": datetime.now().isoformat()
        })

        # Update history
        history.append({
            "user": text,
            "ai": result.get("response_text", "")
        })

    except Exception as e:
        logger.error(f"Error handling text input: {e}")
        await manager.send_message(session_id, {
            "type": "error",
            "message": f"Error processing text: {str(e)}"
        })
