"""
TRR FastAPI Application
Main entry point for the Temporal Relationship Renderer API
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="TRR API",
    description="Temporal Relationship Renderer - AI Conversation System",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS Configuration for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js dev server
        "http://localhost:3001",
        "http://frontend:3000",   # Docker service name
        "https://your-production-domain.com",  # Add your production domain
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from api.routes import sessions, conversations, users, health
from api.websocket import websocket_handler

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(conversations.router, prefix="/api/v1/conversations", tags=["conversations"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])

# WebSocket endpoint
app.include_router(websocket_handler.router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    logger.info("TRR API starting up...")
    logger.info(f"Started at: {datetime.now().isoformat()}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("TRR API shutting down...")

@app.get("/")
async def root():
    return {
        "message": "TRR API v1.0.0",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "docs": "/api/docs"
    }

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc)
        }
    )
