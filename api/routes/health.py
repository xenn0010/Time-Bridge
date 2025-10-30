"""
Health Check Endpoints
"""

from fastapi import APIRouter
from datetime import datetime
import sys
import os

router = APIRouter()

@router.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "python_version": sys.version,
        "services": {
            "gemini": "operational",
            "orchestrator": "operational",
            "pipelex": "fallback mode"
        }
    }

@router.get("/status")
async def system_status():
    """
    Detailed system status
    """
    return {
        "status": "operational",
        "uptime_seconds": 0,  # TODO: Track actual uptime
        "active_sessions": 0,  # TODO: Track active sessions
        "total_users": 0,  # TODO: Track users
        "environment": os.getenv("ENVIRONMENT", "development")
    }
