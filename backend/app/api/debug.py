"""Debug endpoint for authentication testing"""
from fastapi import APIRouter, Depends, HTTPException, Request
from typing import Optional
import logging

from app.models.user import UserInDB
from app.api.auth import get_current_user
from app.core.security import verify_token

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/debug/auth")
async def debug_auth(request: Request):
    """Debug authentication without requiring auth"""
    try:
        # Get authorization header
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return {
                "status": "no_auth_header",
                "message": "No Authorization header found",
                "headers": dict(request.headers)
            }
        
        # Check if Bearer token format
        if not auth_header.startswith("Bearer "):
            return {
                "status": "invalid_format",
                "message": "Authorization header not in Bearer format",
                "header": auth_header[:50] + "..." if len(auth_header) > 50 else auth_header
            }
        
        # Extract token
        token = auth_header.replace("Bearer ", "")
        
        # Verify token
        user_id = verify_token(token)
        
        if not user_id:
            return {
                "status": "invalid_token",
                "message": "Token verification failed",
                "token_preview": token[:20] + "..." if len(token) > 20 else token
            }
        
        return {
            "status": "valid_token",
            "message": "Token is valid",
            "user_id": user_id,
            "token_preview": token[:20] + "..." if len(token) > 20 else token
        }
        
    except Exception as e:
        logger.error(f"Debug auth error: {e}")
        return {
            "status": "error",
            "message": str(e),
            "error_type": type(e).__name__
        }

@router.get("/debug/auth-required")
async def debug_auth_required(current_user: UserInDB = Depends(get_current_user)):
    """Debug endpoint that requires authentication"""
    return {
        "status": "authenticated",
        "user_id": current_user.id,
        "email": current_user.email,
        "message": "Authentication successful"
    }

@router.get("/debug/calendar-events")
async def debug_calendar_events(current_user: UserInDB = Depends(get_current_user)):
    """Debug calendar events endpoint"""
    try:
        from app.services.event_service import EventService, get_event_service
        event_service = get_event_service()
        
        # Try to get events for the current user
        events = await event_service.get_user_events(current_user.id, limit=10)
        
        return {
            "status": "success", 
            "user_id": current_user.id,
            "events_count": len(events),
            "events": [{"id": e.id, "title": e.title} for e in events] if events else []
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "user_id": current_user.id
        }