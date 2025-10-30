"""
FastAPI Dependencies
Shared dependencies for authentication, database connections, etc.
"""

from typing import Optional
from fastapi import Header, HTTPException, Depends
import os

# Simple API key authentication (enhance with JWT later)
API_KEY = os.getenv("TRR_API_KEY", "dev-api-key-12345")

async def verify_api_key(x_api_key: str = Header(None)) -> str:
    """
    Verify API key from header
    For development: Use simple API key
    For production: Replace with JWT tokens
    """
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key required")

    if x_api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")

    return x_api_key

async def get_current_user(api_key: str = Depends(verify_api_key)) -> dict:
    """
    Get current user from API key
    TODO: Implement proper JWT-based authentication
    """
    return {
        "user_id": "dev_user",
        "email": "dev@example.com",
        "name": "Development User"
    }
