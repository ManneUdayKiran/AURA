"""
Temporary calendar endpoints without authentication for debugging
"""
from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.models.calendar import EventResponse
from app.services.event_service import EventService, get_event_service

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/events-debug", response_model=List[EventResponse])
async def get_events_debug(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 100,
    event_service: EventService = Depends(get_event_service)
):
    """Get events without authentication - DEBUG ONLY"""
    try:
        # Use a test user ID for debugging
        test_user_id = "debug_user"
        
        if start_date or end_date:
            # Default to next 30 days if no dates provided
            if not start_date:
                start_date = datetime.utcnow()
            if not end_date:
                end_date = start_date + timedelta(days=30)
            events = await event_service.get_events_by_date_range(
                test_user_id, start_date, end_date
            )
        else:
            events = await event_service.get_user_events(
                test_user_id, limit=limit
            )
        
        return events
    except Exception as e:
        logger.error(f"Error getting debug events: {e}")
        # Return empty list instead of error for debugging
        return []

@router.get("/auth-test-debug")
async def test_auth_debug():
    """Test endpoint to check if the issue is with all endpoints or just calendar"""
    return {
        "message": "This endpoint works without authentication",
        "timestamp": datetime.utcnow().isoformat(),
        "status": "success"
    }