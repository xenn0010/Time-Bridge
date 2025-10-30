# TRR API Stack Design

## Recommended Stack: FastAPI + WebSockets + Redis

### Why FastAPI?
- ✅ Native async/await support (matches your Pipelex integration)
- ✅ Built-in WebSocket support (real-time audio/video streaming)
- ✅ Automatic OpenAPI/Swagger documentation
- ✅ Type safety with Pydantic models
- ✅ High performance (Starlette + uvicorn)
- ✅ Easy integration with your existing Python code

---

## Architecture Overview

```
Frontend (React/Next.js)
    ↓
FastAPI REST + WebSocket API
    ↓
┌─────────────┬─────────────┬─────────────┐
│  Session    │   Gemini    │   Context   │
│ Orchestrator│    Live     │   Storage   │
└─────────────┴─────────────┴─────────────┘
    ↓               ↓               ↓
  Schedule      AI Models      JSON/DB
```

---

## API Endpoints Structure

### 1. Authentication & User Management

```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/logout
GET    /api/v1/auth/me
PUT    /api/v1/auth/profile
```

**Data Models:**
```python
# Request
{
  "email": "user@example.com",
  "password": "secure_password",
  "name": "User A",
  "timezone": "America/New_York"
}

# Response
{
  "user_id": "usr_abc123",
  "email": "user@example.com",
  "name": "User A",
  "timezone": "America/New_York",
  "token": "jwt_token_here"
}
```

---

### 2. Session Management

```
GET    /api/v1/sessions
GET    /api/v1/sessions/{session_id}
POST   /api/v1/sessions/start
POST   /api/v1/sessions/{session_id}/end
GET    /api/v1/sessions/{session_id}/status
```

**Start Session:**
```python
# Request
POST /api/v1/sessions/start
{
  "user_id": "usr_abc123"
}

# Response
{
  "session_id": "sess_xyz789",
  "user_id": "usr_abc123",
  "status": "active",
  "started_at": "2025-10-29T15:30:00Z",
  "context_loaded": true,
  "previous_context": {
    "key_topics": "Weather and hiking",
    "emotional_tone": "Positive",
    "last_message": "That sounds great!"
  }
}
```

**Session Status:**
```python
# Response
{
  "session_id": "sess_xyz789",
  "status": "active",  // active | paused | ended
  "duration_seconds": 245,
  "turn_count": 12,
  "current_emotional_state": "Engaged"
}
```

---

### 3. Real-Time Conversation (WebSocket)

```
WS     /api/v1/sessions/{session_id}/conversation
```

**WebSocket Protocol:**

```javascript
// Client → Server (Send audio)
{
  "type": "audio_input",
  "session_id": "sess_xyz789",
  "audio_data": "base64_encoded_audio",
  "timestamp": "2025-10-29T15:30:05Z"
}

// Client → Server (Send video frame)
{
  "type": "video_frame",
  "session_id": "sess_xyz789",
  "frame_data": "base64_encoded_image",
  "timestamp": "2025-10-29T15:30:05Z"
}

// Server → Client (Transcription)
{
  "type": "transcription",
  "text": "What trail do you recommend?",
  "confidence": 0.95,
  "timestamp": "2025-10-29T15:30:06Z"
}

// Server → Client (AI Response)
{
  "type": "ai_response",
  "text": "Based on your interest in scenic views...",
  "emotional_assessment": "Helpful and enthusiastic",
  "audio_url": "/audio/responses/resp_123.mp3",  // TTS audio
  "timestamp": "2025-10-29T15:30:08Z"
}

// Server → Client (Status Updates)
{
  "type": "status",
  "status": "processing",  // listening | processing | responding
  "message": "Generating response..."
}

// Client → Server (End session)
{
  "type": "end_session",
  "session_id": "sess_xyz789"
}
```

---

### 4. Conversation History

```
GET    /api/v1/sessions/{session_id}/history
GET    /api/v1/users/{user_id}/conversations
GET    /api/v1/conversations/search
```

**Get History:**
```python
# Response
{
  "session_id": "sess_xyz789",
  "user_id": "usr_abc123",
  "turns": [
    {
      "turn_id": "turn_001",
      "timestamp": "2025-10-29T15:30:05Z",
      "user_input": "What trail do you recommend?",
      "ai_response": "Based on your interest in scenic views...",
      "emotional_tone": "Curious",
      "duration_ms": 3200
    },
    // ... more turns
  ],
  "total_turns": 12,
  "session_duration_seconds": 245
}
```

---

### 5. Context & Summaries

```
GET    /api/v1/users/{user_id}/context
GET    /api/v1/sessions/{session_id}/summary
POST   /api/v1/sessions/{session_id}/summary/regenerate
```

**Get User Context:**
```python
# Response
{
  "user_id": "usr_abc123",
  "current_context": {
    "key_topics": "AI, machine learning, neural networks",
    "emotional_tone": "Engaged and curious",
    "last_message": "That's fascinating, thank you!",
    "last_session_date": "2025-10-29T15:30:00Z",
    "conversation_count": 15
  },
  "recent_topics": [
    "Machine learning types",
    "Neural networks",
    "Deep learning applications"
  ],
  "full_history": [
    {"user": "...", "ai": "..."},
    // Last 10 turns
  ]
}
```

---

### 6. Scheduling & Availability

```
GET    /api/v1/users/{user_id}/schedule
PUT    /api/v1/users/{user_id}/schedule
GET    /api/v1/users/{user_id}/next-session
POST   /api/v1/scheduling/check-availability
```

**Update Schedule:**
```python
# Request
PUT /api/v1/users/{user_id}/schedule
{
  "timezone": "America/New_York",
  "availability_windows": [
    {
      "day": "monday",
      "start_time": "08:00",
      "end_time": "22:00"
    },
    {
      "day": "tuesday",
      "start_time": "09:00",
      "end_time": "21:00"
    }
    // ... other days
  ],
  "session_duration_minutes": 30
}

# Response
{
  "user_id": "usr_abc123",
  "timezone": "America/New_York",
  "next_available_slot": "2025-10-30T08:00:00-04:00",
  "schedule_updated": true
}
```

---

### 7. Temporal Bridge (Multi-User Context)

```
GET    /api/v1/bridge/connections
GET    /api/v1/bridge/users/{user_id}/connected-contexts
POST   /api/v1/bridge/link-users
```

**Link Users for Context Sharing:**
```python
# Request
POST /api/v1/bridge/link-users
{
  "user_a_id": "usr_abc123",
  "user_b_id": "usr_def456",
  "bridge_type": "temporal",  // temporal | collaborative | mentor
  "share_context": true
}

# Response
{
  "bridge_id": "brg_xyz789",
  "users": ["usr_abc123", "usr_def456"],
  "context_sharing_enabled": true,
  "created_at": "2025-10-29T15:30:00Z"
}
```

**Get Connected Contexts:**
```python
# Response
{
  "user_id": "usr_abc123",
  "connected_users": [
    {
      "user_id": "usr_def456",
      "name": "User B",
      "timezone": "Europe/London",
      "last_session": "2025-10-29T10:00:00Z",
      "shared_topics": ["AI", "Technology trends"],
      "context_influence": "User B discussed AI ethics in their last session"
    }
  ]
}
```

---

### 8. Analytics & Monitoring

```
GET    /api/v1/analytics/sessions
GET    /api/v1/analytics/users/{user_id}/stats
GET    /api/v1/analytics/emotional-trends
GET    /api/v1/health
```

**User Statistics:**
```python
# Response
{
  "user_id": "usr_abc123",
  "total_sessions": 45,
  "total_conversation_time_minutes": 1350,
  "average_session_duration_minutes": 30,
  "emotional_trends": {
    "dominant_tone": "Engaged",
    "tone_distribution": {
      "Positive": 0.65,
      "Neutral": 0.25,
      "Curious": 0.10
    }
  },
  "top_topics": [
    "AI and Machine Learning",
    "Technology trends",
    "Personal productivity"
  ],
  "session_frequency_per_week": 3.5
}
```

---

### 9. Admin & Configuration

```
GET    /api/v1/admin/system/status
POST   /api/v1/admin/sessions/force-end
GET    /api/v1/admin/users
PUT    /api/v1/admin/config
```

---

## WebSocket Events Summary

### Client → Server
| Event Type | Description |
|------------|-------------|
| `audio_input` | Send audio chunk for transcription |
| `video_frame` | Send video frame for emotion analysis |
| `text_input` | Send text input directly |
| `end_session` | Terminate current session |
| `ping` | Keep connection alive |

### Server → Client
| Event Type | Description |
|------------|-------------|
| `transcription` | Audio converted to text |
| `ai_response` | AI generated response |
| `status` | Processing status update |
| `emotion_detected` | Emotion analysis result |
| `error` | Error message |
| `session_ended` | Session terminated |
| `pong` | Heartbeat response |

---

## Data Models (Pydantic)

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class User(BaseModel):
    user_id: str
    email: str
    name: str
    timezone: str
    created_at: datetime

class ConversationTurn(BaseModel):
    turn_id: str
    timestamp: datetime
    user_input: str
    ai_response: str
    emotional_tone: str
    duration_ms: int

class SessionContext(BaseModel):
    user_id: str
    key_topics: str
    emotional_tone: str
    last_message: str
    full_history: List[dict]

class Session(BaseModel):
    session_id: str
    user_id: str
    status: str  # active, paused, ended
    started_at: datetime
    ended_at: Optional[datetime]
    context: Optional[SessionContext]
    turn_count: int

class AudioInput(BaseModel):
    audio_data: str  # base64 encoded
    format: str  # wav, mp3, webm
    sample_rate: int

class AIResponse(BaseModel):
    text: str
    emotional_assessment: str
    key_points: List[str]
    audio_url: Optional[str]
```

---

## Technology Stack Details

### Backend
```
FastAPI          - Web framework
uvicorn          - ASGI server
Pydantic         - Data validation
SQLAlchemy       - ORM (if using database)
Redis            - Session storage, caching, pub/sub
python-jose      - JWT tokens
passlib          - Password hashing
python-multipart - File uploads
aiofiles         - Async file operations
```

### Real-Time
```
websockets       - WebSocket support (built into FastAPI)
Redis Pub/Sub    - Message broadcasting
Server-Sent Events (SSE) - Alternative for one-way streaming
```

### Storage Options
```
Option 1: PostgreSQL + JSON fields (structured + flexible)
Option 2: MongoDB (document-oriented, flexible schema)
Option 3: Keep JSON files + SQLite (simple, existing approach)
```

### Audio/Video Processing
```
ffmpeg-python    - Audio/video conversion
soundfile        - Audio file I/O
pillow           - Image processing
```

---

## File Structure

```
TRR/
├── api/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app
│   ├── dependencies.py            # Auth, DB connections
│   ├── routes/
│   │   ├── auth.py
│   │   ├── sessions.py
│   │   ├── conversations.py
│   │   ├── users.py
│   │   ├── analytics.py
│   │   └── websocket.py
│   ├── models/
│   │   ├── user.py
│   │   ├── session.py
│   │   └── conversation.py
│   ├── schemas/
│   │   ├── user.py                # Pydantic models
│   │   ├── session.py
│   │   └── conversation.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── session_service.py
│   │   ├── conversation_service.py
│   │   └── gemini_service.py
│   └── websocket/
│       ├── connection_manager.py
│       └── handlers.py
├── gemini_live.py                 # Your existing code
├── session_orchestrator.py        # Your existing code
├── pipelex_integration.py         # Your existing code
└── config.py                      # Configuration
```

---

## Example FastAPI Implementation

```python
# api/main.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="TRR API", version="1.0.0")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from api.routes import auth, sessions, conversations, users

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(conversations.router, prefix="/api/v1/conversations", tags=["conversations"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])

@app.get("/")
async def root():
    return {"message": "TRR API v1.0.0", "status": "operational"}

@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "gemini": "operational",
            "orchestrator": "operational"
        }
    }
```

```python
# api/routes/sessions.py
from fastapi import APIRouter, HTTPException, Depends
from api.schemas.session import SessionCreate, SessionResponse
from api.services.session_service import SessionService

router = APIRouter()

@router.post("/start", response_model=SessionResponse)
async def start_session(
    session: SessionCreate,
    service: SessionService = Depends()
):
    """Start a new conversation session"""
    return await service.start_session(session.user_id)

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    service: SessionService = Depends()
):
    """Get session details"""
    session = await service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session
```

```python
# api/websocket/connection_manager.py
from fastapi import WebSocket
from typing import Dict, List
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket

    def disconnect(self, session_id: str):
        self.active_connections.pop(session_id, None)

    async def send_message(self, session_id: str, message: dict):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(message)

    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            await connection.send_json(message)

manager = ConnectionManager()
```

```python
# api/routes/websocket.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from api.websocket.connection_manager import manager
from pipelex_integration import PipelexWorkflowRunner
import base64
import json

router = APIRouter()

@router.websocket("/sessions/{session_id}/conversation")
async def conversation_websocket(websocket: WebSocket, session_id: str):
    await manager.connect(session_id, websocket)

    runner = PipelexWorkflowRunner()
    context = None  # Load from DB

    try:
        while True:
            data = await websocket.receive_json()

            if data["type"] == "audio_input":
                # Process audio
                audio_bytes = base64.b64decode(data["audio_data"])
                # Transcribe...
                text = "transcribed text"

                await manager.send_message(session_id, {
                    "type": "transcription",
                    "text": text,
                    "timestamp": data["timestamp"]
                })

                # Generate AI response
                user_input = {
                    "audio_text": text,
                    "video_frame_analysis": None,
                    "timestamp": data["timestamp"]
                }

                result = runner.process_conversation(user_input, context)

                await manager.send_message(session_id, {
                    "type": "ai_response",
                    "text": result["response_text"],
                    "emotional_assessment": result["emotional_assessment"],
                    "timestamp": data["timestamp"]
                })

            elif data["type"] == "end_session":
                await manager.send_message(session_id, {
                    "type": "session_ended",
                    "session_id": session_id
                })
                break

    except WebSocketDisconnect:
        manager.disconnect(session_id)
```

---

## Frontend Integration Example (React)

```javascript
// useConversation.js hook
import { useState, useEffect, useRef } from 'react';

export const useConversation = (sessionId) => {
  const [messages, setMessages] = useState([]);
  const [status, setStatus] = useState('connecting');
  const ws = useRef(null);

  useEffect(() => {
    ws.current = new WebSocket(
      `ws://localhost:8000/api/v1/sessions/${sessionId}/conversation`
    );

    ws.current.onopen = () => {
      setStatus('connected');
    };

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === 'transcription') {
        setMessages(prev => [...prev, {
          role: 'user',
          text: data.text
        }]);
      }

      if (data.type === 'ai_response') {
        setMessages(prev => [...prev, {
          role: 'assistant',
          text: data.text
        }]);
      }

      if (data.type === 'status') {
        setStatus(data.status);
      }
    };

    return () => ws.current?.close();
  }, [sessionId]);

  const sendAudio = (audioBlob) => {
    const reader = new FileReader();
    reader.onload = () => {
      const base64 = reader.result.split(',')[1];
      ws.current.send(JSON.stringify({
        type: 'audio_input',
        session_id: sessionId,
        audio_data: base64,
        timestamp: new Date().toISOString()
      }));
    };
    reader.readAsDataURL(audioBlob);
  };

  return { messages, status, sendAudio };
};
```

---

## Security Considerations

### 1. Authentication
```python
# JWT-based auth
from jose import JWTError, jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
```

### 2. Rate Limiting
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/v1/sessions/start")
@limiter.limit("10/minute")
async def start_session(...):
    ...
```

### 3. Input Validation
- Pydantic models validate all inputs
- File size limits for audio/video
- Sanitize text inputs

### 4. CORS
- Whitelist specific frontend domains
- Credentials only for trusted origins

---

## Deployment Recommendations

### Development
```bash
uvicorn api.main:app --reload --port 8000
```

### Production
```bash
# Using Docker + Gunicorn + Uvicorn workers
gunicorn api.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Infrastructure
- **API**: AWS ECS / Google Cloud Run / Railway
- **Database**: PostgreSQL (RDS / Cloud SQL)
- **Redis**: ElastiCache / Cloud Memorystore
- **Storage**: S3 / Cloud Storage (for audio files)
- **CDN**: CloudFront / Cloud CDN (for TTS audio)

---

## Next Steps to Implement

1. **Install FastAPI stack**:
   ```bash
   pip install fastapi uvicorn sqlalchemy redis python-jose passlib
   ```

2. **Create basic API structure** (above file structure)

3. **Implement authentication** (JWT-based)

4. **Build WebSocket handler** for real-time conversation

5. **Connect to existing code** (gemini_live.py, session_orchestrator.py)

6. **Add database layer** (PostgreSQL or MongoDB)

7. **Build frontend** (React/Next.js with WebSocket support)

8. **Deploy** (Docker + cloud platform)

---

## Summary

**Recommended API Stack:**
- **Framework**: FastAPI
- **Real-time**: WebSockets + Redis Pub/Sub
- **Database**: PostgreSQL with JSON fields
- **Auth**: JWT tokens
- **Deployment**: Docker containers

This stack gives you:
- ✅ High performance async operations
- ✅ Real-time bidirectional communication
- ✅ Type-safe API with auto-docs
- ✅ Scalable architecture
- ✅ Modern developer experience
