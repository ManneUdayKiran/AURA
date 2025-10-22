"""Calendar and event management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

from app.models.calendar import (
    EventCreate, EventUpdate, EventResponse, EventType, EventPriority,
    CalendarViewRequest, CalendarViewResponse, ReminderRequest, 
    BirthdayReminderRequest, QuickEventRequest
)
from app.models.user import UserInDB
from app.services.event_service import EventService, get_event_service
from app.services.event_extraction_service import EventExtractionService
from app.services.google_calendar_service import GoogleCalendarService, get_google_calendar_service
from app.services.ai_service import get_ai_service, AIService
from app.api.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

# Dependencies
async def get_event_extraction_service(ai_service: AIService = Depends(get_ai_service)):
    return EventExtractionService(ai_service)

@router.post("/events", response_model=EventResponse)
async def create_event(
    event_data: EventCreate,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Create a new calendar event."""
    try:
        event = await event_service.create_event(event_data, current_user.id)
        return event
    except Exception as e:
        logger.error(f"Error creating event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create event"
        )

@router.get("/events/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Get event by ID."""
    event = await event_service.get_event_by_id(event_id, current_user.id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    return event

@router.put("/events/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Update event."""
    event = await event_service.update_event(event_id, event_data, current_user.id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found or no changes made"
        )
    return event

@router.delete("/events/{event_id}")
async def delete_event(
    event_id: str,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Delete event."""
    success = await event_service.delete_event(event_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    return {"message": "Event deleted successfully"}

@router.post("/calendar/view", response_model=CalendarViewResponse)
async def get_calendar_view(
    view_request: CalendarViewRequest,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Get calendar view for date range."""
    try:
        events = await event_service.get_events_by_date_range(
            current_user.id,
            view_request.start_date,
            view_request.end_date
        )
        
        # Filter by event types if specified
        if view_request.event_types:
            events = [e for e in events if e.event_type in view_request.event_types]
        
        # TODO: Include tasks as events if requested
        tasks_as_events = []
        
        return CalendarViewResponse(
            events=events,
            tasks_as_events=tasks_as_events,
            total_count=len(events),
            view_start=view_request.start_date,
            view_end=view_request.end_date
        )
    except Exception as e:
        logger.error(f"Error getting calendar view: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get calendar view"
        )

@router.get("/events")
async def get_events(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    event_type: Optional[EventType] = None,
    limit: int = 100,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Get user events with optional filters."""
    try:
        if event_type:
            events = await event_service.get_events_by_type(current_user.id, event_type)
        elif start_date or end_date:
            # Default to next 30 days if no dates provided
            if not start_date:
                start_date = datetime.utcnow()
            if not end_date:
                end_date = start_date + timedelta(days=30)
            events = await event_service.get_events_by_date_range(
                current_user.id, start_date, end_date
            )
        else:
            events = await event_service.get_user_events(
                current_user.id, limit=limit
            )
        
        return events
    except Exception as e:
        logger.error(f"Error getting events: {e}")
        # Return empty list instead of error for better UX
        return []

@router.get("/events/upcoming", response_model=List[EventResponse])
async def get_upcoming_events(
    days: int = 7,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Get upcoming events."""
    try:
        events = await event_service.get_upcoming_events(current_user.id, days)
        return events
    except Exception as e:
        logger.error(f"Error getting upcoming events: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get upcoming events"
        )

@router.post("/reminders/quick")
async def create_quick_reminder(
    reminder: ReminderRequest,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Create a quick reminder."""
    try:
        event = await event_service.create_quick_reminder(
            current_user.id,
            reminder.title,
            reminder.remind_at,
            reminder.description,
            reminder.priority
        )
        return {"message": "Reminder created successfully", "event": event}
    except Exception as e:
        logger.error(f"Error creating reminder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create reminder"
        )

@router.post("/reminders/birthday")
async def create_birthday_reminder(
    birthday: BirthdayReminderRequest,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Create birthday reminder."""
    try:
        events = await event_service.create_birthday_reminder(
            current_user.id,
            birthday.person_name,
            birthday.birthday_date,
            birthday.reminder_days_before,
            birthday.notes
        )
        return {
            "message": f"Birthday reminder created for {birthday.person_name}",
            "events_created": len(events),
            "events": events
        }
    except Exception as e:
        logger.error(f"Error creating birthday reminder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create birthday reminder"
        )

@router.post("/events/extract")
async def extract_event_from_text(
    request: QuickEventRequest,
    current_user: UserInDB = Depends(get_current_user),
    extraction_service: EventExtractionService = Depends(get_event_extraction_service)
):
    """Extract event information from natural language."""
    try:
        extraction_result = extraction_service.extract_event_info(request.natural_language)
        return extraction_result
    except Exception as e:
        logger.error(f"Error extracting event: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to extract event information"
        )

@router.post("/events/smart-create")
async def smart_create_event(
    request: QuickEventRequest,
    current_user: UserInDB = Depends(get_current_user),
    extraction_service: EventExtractionService = Depends(get_event_extraction_service),
    event_service: EventService = Depends(get_event_service)
):
    """Intelligently create event from natural language."""
    try:
        # Extract event information
        extraction_result = extraction_service.extract_event_info(request.natural_language)
        
        if not extraction_result.get("is_calendar_request"):
            return {
                "success": False,
                "message": "This doesn't appear to be a calendar event request.",
                "extraction": extraction_result
            }
        
        if extraction_result.get("needs_clarification"):
            # Generate clarification response
            clarification = await extraction_service.generate_clarification_response(extraction_result)
            return {
                "success": False,
                "needs_clarification": True,
                "message": clarification,
                "extraction": extraction_result
            }
        
        # Create event from extracted information
        event_data_dict = extraction_service.create_event_from_extracted_info(extraction_result)
        
        # Handle special case for birthday reminders
        if extraction_result.get("event_type") == EventType.BIRTHDAY:
            person_name = extraction_result.get("title", "").replace("'s Birthday", "").replace(" Birthday", "")
            if person_name:
                events = await event_service.create_birthday_reminder(
                    current_user.id,
                    person_name,
                    event_data_dict["start_date"],
                    event_data_dict.get("reminder_minutes", [1440, 60]),  # Convert to days
                    event_data_dict.get("description")
                )
                return {
                    "success": True,
                    "message": f"Created birthday reminder for {person_name} with {len(events)} events",
                    "events": events,
                    "extraction": extraction_result
                }
        
        # Create regular event
        event_create = EventCreate(**event_data_dict)
        event = await event_service.create_event(event_create, current_user.id)
        
        return {
            "success": True,
            "message": f"Successfully created {extraction_result.get('event_type', 'event')} '{event.title}'",
            "event": event,
            "extraction": extraction_result
        }
        
    except Exception as e:
        logger.error(f"Error in smart event creation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create event: {str(e)}"
        )

@router.get("/events/search")
async def search_events(
    q: str,
    limit: int = 20,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    """Search events."""
    try:
        events = await event_service.search_events(current_user.id, q, limit)
        return events
    except Exception as e:
        logger.error(f"Error searching events: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search events"
        )

# Google Calendar Integration Endpoints
@router.get("/google/auth-url")
async def get_google_calendar_auth_url(
    current_user: UserInDB = Depends(get_current_user),
    google_service: GoogleCalendarService = Depends(get_google_calendar_service)
):
    """Get Google Calendar authorization URL."""
    try:
        auth_url = await google_service.get_authorization_url(current_user.id)
        return {
            "auth_url": auth_url,
            "instructions": "If you get 'Error 403: access_denied', add your email as a test user in Google Cloud Console",
            "help_url": "https://console.cloud.google.com/apis/credentials/consent",
            "note": "App is in testing mode. Only approved test users can connect."
        }
    except Exception as e:
        logger.error(f"Error getting Google Calendar auth URL: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate authorization URL. Check Google Cloud Console configuration."
        )

@router.post("/google/authorize")
async def authorize_google_calendar(
    auth_code: str,
    current_user: UserInDB = Depends(get_current_user),
    google_service: GoogleCalendarService = Depends(get_google_calendar_service)
):
    """Complete Google Calendar authorization."""
    try:
        success = await google_service.complete_authorization(current_user.id, auth_code)
        if success:
            return {
                "message": "Google Calendar authorized successfully",
                "success": True
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid authorization code. Please try connecting again."
            )
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error authorizing Google Calendar: {error_msg}")
        
        # Check for specific error types
        if "403" in error_msg or "access_denied" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error": "access_denied",
                    "message": "App not verified. Add your email as test user in Google Cloud Console.",
                    "instructions": "1. Go to https://console.cloud.google.com/apis/credentials/consent\n2. Click 'ADD USERS' under Test users\n3. Add your email\n4. Try again in 5 minutes",
                    "alternative": "Use AURA's built-in calendar instead (no Google login required)"
                }
            )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to authorize Google Calendar: {error_msg}"
        )

@router.get("/google/callback")
async def google_calendar_callback(
    code: str,
    state: str,
    google_service: GoogleCalendarService = Depends(get_google_calendar_service)
):
    """Handle Google Calendar OAuth callback."""
    try:
        # Use the state parameter as user_id
        user_id = state
        success = await google_service.complete_authorization(user_id, code)
        
        if success:
            # Redirect to frontend with success
            return {
                "message": "Authorization successful! You can close this window and return to the app.",
                "success": True,
                "redirect_url": "http://localhost:3000/calendar?auth_success=true"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid authorization code"
            )
    except Exception as e:
        logger.error(f"Error in Google Calendar callback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to complete authorization"
        )

@router.get("/google/status")
async def get_google_calendar_status(
    current_user: UserInDB = Depends(get_current_user),
    google_service: GoogleCalendarService = Depends(get_google_calendar_service)
):
    """Check Google Calendar connection status."""
    try:
        initialized = await google_service.initialize(current_user.id)
        
        return {
            "connected": initialized,
            "status": "connected" if initialized else "not_connected",
            "message": "Google Calendar is connected" if initialized else "Google Calendar not connected",
            "setup_instructions": {
                "step1": "Click 'Connect Google Calendar' button",
                "step2": "If you get Error 403, add your email as test user in Google Cloud Console",
                "step3": "Visit: https://console.cloud.google.com/apis/credentials/consent",
                "step4": "Click 'ADD USERS' and add your email",
                "alternative": "Use AURA's built-in calendar (no setup required)"
            }
        }
    except Exception as e:
        logger.error(f"Error checking Google Calendar status: {e}")
        return {
            "connected": False,
            "status": "error",
            "message": str(e),
            "alternative": "Use AURA's built-in calendar instead"
        }

@router.post("/google/sync")
async def sync_events_to_google(
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service),
    google_service: GoogleCalendarService = Depends(get_google_calendar_service)
):
    """Sync events to Google Calendar."""
    try:
        # Initialize Google Calendar service for user
        initialized = await google_service.initialize(current_user.id)
        if not initialized:
            return {
                "success": False,
                "message": "Google Calendar not authorized",
                "needs_auth": True
            }
        
        # Get user's events
        events = await event_service.get_user_events(current_user.id)
        
        # Sync to Google Calendar
        synced_ids = await google_service.sync_events_to_google(events)
        
        return {
            "success": True,
            "message": f"Synced {len(synced_ids)} events to Google Calendar",
            "synced_count": len(synced_ids),
            "google_event_ids": synced_ids
        }
        
    except Exception as e:
        logger.error(f"Error syncing to Google Calendar: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to sync events to Google Calendar"
        )

@router.post("/google/create-event")
async def create_event_in_google(
    event_data: EventCreate,
    current_user: UserInDB = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service),
    google_service: GoogleCalendarService = Depends(get_google_calendar_service)
):
    """Create event in both internal calendar and Google Calendar."""
    try:
        # Create event in internal system first
        event = await event_service.create_event(event_data, current_user.id)
        
        # Initialize Google Calendar service
        google_initialized = await google_service.initialize(current_user.id)
        
        google_event_id = None
        if google_initialized:
            try:
                # Create in Google Calendar
                google_event = await google_service.create_event(event_data)
                google_event_id = google_event.get('id') if google_event else None
                
                # Update internal event with Google Calendar ID
                if google_event_id:
                    # TODO: Update event service to store Google Calendar ID
                    logger.info(f"Created event {event.id} in Google Calendar: {google_event_id}")
                    
            except Exception as google_error:
                logger.warning(f"Failed to create event in Google Calendar: {google_error}")
        
        return {
            "success": True,
            "event": event,
            "google_calendar_id": google_event_id,
            "google_synced": google_event_id is not None
        }
        
    except Exception as e:
        logger.error(f"Error creating event with Google sync: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create event"
        )