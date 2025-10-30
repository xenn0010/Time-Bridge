# TRR Backend - Temporal Relationship Renderer

AI-powered conversation system with temporal context bridging across users and timezones.

## Features

- 🤖 **AI Conversations**: Gemini-powered multimodal conversations
- 🌐 **Real-time WebSocket**: Live audio/video streaming
- ⏰ **Temporal Bridge**: Context sharing across users in different timezones
- 📊 **Session Management**: Track and manage conversation sessions
- 🔄 **Context Continuity**: Conversations remember previous interactions
- 🐳 **Docker Ready**: Fully containerized with docker-compose

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Gemini API Key (get from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Setup

1. **Clone and configure**:
   ```bash
   cd TRR
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

2. **Start with Docker**:
   ```bash
   docker-compose up -d
   ```

3. **Access the API**:
   - API: http://localhost:8000
   - Docs: http://localhost:8000/api/docs
   - Health: http://localhost:8000/api/v1/health

### Development (Without Docker)

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the server**:
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```

## API Endpoints

### REST API

- `GET /api/v1/health` - Health check
- `POST /api/v1/sessions/start` - Start new session
- `GET /api/v1/sessions/{id}` - Get session details
- `POST /api/v1/sessions/{id}/end` - End session
- `GET /api/v1/users/{id}/context` - Get user context

### WebSocket

- `WS /api/v1/sessions/{id}/conversation` - Real-time conversation

## WebSocket Protocol

### Client → Server

```json
{
  "type": "text_input",
  "text": "Hello, how are you?"
}
```

```json
{
  "type": "audio_input",
  "audio_data": "base64_encoded_audio"
}
```

### Server → Client

```json
{
  "type": "ai_response",
  "text": "I'm doing well, thank you!",
  "emotional_assessment": "Positive",
  "timestamp": "2025-10-29T15:30:00Z"
}
```

## Frontend Integration (Next.js)

### Add to your docker-compose.yml:

```yaml
frontend:
  build: ./path-to-your-nextjs-repo
  ports:
    - "3000:3000"
  environment:
    - NEXT_PUBLIC_API_URL=http://backend:8000
    - NEXT_PUBLIC_WS_URL=ws://backend:8000
  depends_on:
    - backend
  networks:
    - trr-network
```

### Environment Variables for Frontend:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
NEXT_PUBLIC_API_KEY=dev-api-key-12345
```

### Example React Hook:

```javascript
import { useEffect, useState } from 'react';

export function useConversation(sessionId) {
  const [ws, setWs] = useState(null);
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    const websocket = new WebSocket(
      `${process.env.NEXT_PUBLIC_WS_URL}/api/v1/sessions/${sessionId}/conversation`
    );

    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'ai_response') {
        setMessages(prev => [...prev, data]);
      }
    };

    setWs(websocket);
    return () => websocket.close();
  }, [sessionId]);

  const sendMessage = (text) => {
    ws?.send(JSON.stringify({ type: 'text_input', text }));
  };

  return { messages, sendMessage };
}
```

## Project Structure

```
TRR/
├── api/
│   ├── main.py                 # FastAPI app
│   ├── dependencies.py         # Auth dependencies
│   ├── routes/
│   │   ├── health.py
│   │   ├── sessions.py
│   │   ├── conversations.py
│   │   └── users.py
│   ├── services/
│   │   └── session_service.py
│   ├── schemas/
│   │   ├── session.py
│   │   └── user.py
│   └── websocket/
│       ├── connection_manager.py
│       └── websocket_handler.py
├── gemini_live.py              # Gemini integration
├── session_orchestrator.py     # Session scheduling
├── pipelex_integration.py      # Pipelex workflows
├── workflows/
│   └── conversation_session.plx
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Authentication

Currently using simple API key authentication (for development).

**Headers required**:
```
X-API-Key: dev-api-key-12345
```

For production, implement JWT tokens:
```python
from api.dependencies import get_current_user

@router.get("/protected")
async def protected_route(user: dict = Depends(get_current_user)):
    return {"user": user}
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `TRR_API_KEY` | API authentication key | `dev-api-key-12345` |
| `ENVIRONMENT` | Environment mode | `development` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` |

## Docker Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build

# Access backend shell
docker exec -it trr-backend bash
```

## Development

### Run tests:
```bash
python test_pipelex_integration.py
```

### Check API health:
```bash
curl http://localhost:8000/api/v1/health
```

### Start a session:
```bash
curl -X POST http://localhost:8000/api/v1/sessions/start \
  -H "X-API-Key: dev-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123"}'
```

## Troubleshooting

### Port already in use:
```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Use different external port
```

### Gemini API errors:
1. Check your API key in `.env`
2. Verify key at https://makersuite.google.com/app/apikey
3. Check API quota limits

### WebSocket connection fails:
1. Ensure backend is running
2. Check CORS settings in `api/main.py`
3. Verify WebSocket URL format: `ws://` not `http://`

## Next Steps

1. ✅ Backend API running
2. 🔄 Connect Next.js frontend
3. 📝 Implement user authentication
4. 💾 Add PostgreSQL database
5. 🚀 Deploy to production

## Documentation

- **API Docs**: http://localhost:8000/api/docs
- **Full API Design**: See `API_DESIGN.md`
- **Pipelex Integration**: See `PIPELEX_INTEGRATION.md`

## License

MIT
