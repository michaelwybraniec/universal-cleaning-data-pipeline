"""API dependencies and security."""

from fastapi import Header, HTTPException
from typing import Optional


async def get_current_user(x_api_key: Optional[str] = Header(None)):
    """
    Get current user from API key (simplified for local development).
    In production, implement proper authentication.
    """
    # For local development, skip authentication
    # In production, validate API key against database
    return {"user_id": "local_user", "authenticated": True}

