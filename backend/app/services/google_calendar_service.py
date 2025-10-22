"""Google Calendar API integration service."""
import os
import json
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.models.calendar import EventCreate, EventResponse, EventType

logger = logging.getLogger(__name__)

# Scopes required for calendar access
SCOPES = [
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/calendar.events'
]

class GoogleCalendarService:
    """Service for integrating with Google Calendar API."""
    
    def __init__(self):
        self.service = None
        self.credentials = None
        
    async def initialize(self, user_id: str) -> bool:
        """Initialize Google Calendar service for a user."""
        try:
            # Load user credentials
            creds = await self._load_user_credentials(user_id)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                    await self._save_user_credentials(user_id, creds)
                else:
                    # Need to authorize
                    logger.info(f"User {user_id} needs to authorize Google Calendar access")
                    return False
            
            self.credentials = creds
            self.service = build('calendar', 'v3', credentials=creds)
            return True
            
        except Exception as e:
            logger.error(f"Error initializing Google Calendar service: {e}")
            return False
    
    async def get_authorization_url(self, user_id: str) -> str:
        """Get authorization URL for Google Calendar access."""
        try:
            # Load client configuration
            client_config = await self._load_client_config()
            
            flow = InstalledAppFlow.from_client_config(
                client_config, 
                SCOPES,
                redirect_uri='http://localhost:8000/api/v1/calendar/google/callback'
            )
            
            # Generate authorization URL
            auth_url, _ = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                state=user_id
            )
            
            # Store flow for later use
            await self._store_auth_flow(user_id, flow)
            
            return auth_url
            
        except Exception as e:
            logger.error(f"Error generating authorization URL: {e}")
            raise
    
    async def complete_authorization(self, user_id: str, auth_code: str) -> bool:
        """Complete OAuth authorization process."""
        try:
            # Retrieve stored flow
            flow = await self._get_auth_flow(user_id)
            if not flow:
                raise ValueError("Authorization flow not found")
            
            # Exchange code for credentials
            flow.fetch_token(code=auth_code)
            credentials = flow.credentials
            
            # Save credentials
            await self._save_user_credentials(user_id, credentials)
            
            # Initialize service
            self.credentials = credentials
            self.service = build('calendar', 'v3', credentials=credentials)
            
            return True
            
        except Exception as e:
            logger.error(f"Error completing authorization: {e}")
            return False
    
    async def create_event(self, event_data: EventCreate) -> Optional[Dict[str, Any]]:
        """Create event in Google Calendar."""
        try:
            if not self.service:
                raise ValueError("Google Calendar service not initialized")
            
            # Convert internal event format to Google Calendar format
            google_event = self._convert_to_google_event(event_data)
            
            # Create event
            created_event = self.service.events().insert(
                calendarId='primary',
                body=google_event
            ).execute()
            
            logger.info(f"Created Google Calendar event: {created_event.get('id')}")
            return created_event
            
        except HttpError as e:
            logger.error(f"Google Calendar API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error creating Google Calendar event: {e}")
            raise
    
    async def update_event(self, google_event_id: str, event_data: EventCreate) -> Optional[Dict[str, Any]]:
        """Update event in Google Calendar."""
        try:
            if not self.service:
                raise ValueError("Google Calendar service not initialized")
            
            # Convert internal event format to Google Calendar format
            google_event = self._convert_to_google_event(event_data)
            
            # Update event
            updated_event = self.service.events().update(
                calendarId='primary',
                eventId=google_event_id,
                body=google_event
            ).execute()
            
            logger.info(f"Updated Google Calendar event: {updated_event.get('id')}")
            return updated_event
            
        except HttpError as e:
            logger.error(f"Google Calendar API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error updating Google Calendar event: {e}")
            raise
    
    async def delete_event(self, google_event_id: str) -> bool:
        """Delete event from Google Calendar."""
        try:
            if not self.service:
                raise ValueError("Google Calendar service not initialized")
            
            self.service.events().delete(
                calendarId='primary',
                eventId=google_event_id
            ).execute()
            
            logger.info(f"Deleted Google Calendar event: {google_event_id}")
            return True
            
        except HttpError as e:
            if e.resp.status == 404:
                logger.warning(f"Google Calendar event not found: {google_event_id}")
                return True  # Consider it deleted
            logger.error(f"Google Calendar API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error deleting Google Calendar event: {e}")
            return False
    
    async def get_events(self, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
        """Get events from Google Calendar."""
        try:
            if not self.service:
                raise ValueError("Google Calendar service not initialized")
            
            # Get events from Google Calendar
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_time.isoformat() + 'Z',
                timeMax=end_time.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            logger.info(f"Retrieved {len(events)} events from Google Calendar")
            return events
            
        except HttpError as e:
            logger.error(f"Google Calendar API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting Google Calendar events: {e}")
            raise
    
    async def sync_events_to_google(self, events: List[EventResponse]) -> List[str]:
        """Sync internal events to Google Calendar."""
        try:
            synced_ids = []
            
            for event in events:
                # Skip if already synced
                if hasattr(event, 'google_calendar_id') and event.google_calendar_id:
                    continue
                
                # Convert and create in Google Calendar
                event_create = EventCreate(
                    title=event.title,
                    description=event.description,
                    start_date=event.start_date,
                    end_date=event.end_date,
                    event_type=event.event_type,
                    priority=event.priority,
                    location=event.location,
                    attendees=event.attendees or [],
                    reminder_minutes=event.reminder_minutes,
                    is_all_day=event.is_all_day
                )
                
                google_event = await self.create_event(event_create)
                if google_event:
                    synced_ids.append(google_event.get('id'))
            
            return synced_ids
            
        except Exception as e:
            logger.error(f"Error syncing events to Google Calendar: {e}")
            raise
    
    def _convert_to_google_event(self, event_data: EventCreate) -> Dict[str, Any]:
        """Convert internal event format to Google Calendar event format."""
        google_event = {
            'summary': event_data.title,
            'description': event_data.description or '',
            'location': event_data.location or '',
        }
        
        # Handle start and end times
        if event_data.is_all_day:
            # All-day event
            start_date = datetime.fromisoformat(event_data.start_date.replace('Z', '+00:00')).date()
            google_event['start'] = {'date': start_date.isoformat()}
            
            if event_data.end_date:
                end_date = datetime.fromisoformat(event_data.end_date.replace('Z', '+00:00')).date()
            else:
                end_date = start_date + timedelta(days=1)
            google_event['end'] = {'date': end_date.isoformat()}
        else:
            # Timed event
            google_event['start'] = {
                'dateTime': event_data.start_date,
                'timeZone': 'UTC',
            }
            
            if event_data.end_date:
                end_time = event_data.end_date
            else:
                # Default to 1 hour duration
                start_time = datetime.fromisoformat(event_data.start_date.replace('Z', '+00:00'))
                end_time = (start_time + timedelta(hours=1)).isoformat() + 'Z'
            
            google_event['end'] = {
                'dateTime': end_time,
                'timeZone': 'UTC',
            }
        
        # Add attendees
        if event_data.attendees:
            google_event['attendees'] = [
                {'email': email} for email in event_data.attendees
            ]
        
        # Add reminders
        if event_data.reminder_minutes:
            google_event['reminders'] = {
                'useDefault': False,
                'overrides': [
                    {'method': 'popup', 'minutes': event_data.reminder_minutes}
                ]
            }
        
        # Add recurrence if specified
        if hasattr(event_data, 'recurrence_pattern') and event_data.recurrence_pattern:
            google_event['recurrence'] = [event_data.recurrence_pattern]
        
        return google_event
    
    async def _load_client_config(self) -> Dict[str, Any]:
        """Load Google OAuth client configuration."""
        try:
            # Try to load from environment variable first
            client_config_json = os.getenv('GOOGLE_CALENDAR_CLIENT_CONFIG')
            if client_config_json:
                return json.loads(client_config_json)
            
            # Try to load from file
            config_file = os.getenv('GOOGLE_CALENDAR_CREDENTIALS_FILE', 'credentials.json')
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    return json.load(f)
            
            raise FileNotFoundError("Google Calendar client configuration not found")
            
        except Exception as e:
            logger.error(f"Error loading Google client configuration: {e}")
            raise
    
    async def _load_user_credentials(self, user_id: str) -> Optional[Credentials]:
        """Load user's Google Calendar credentials."""
        try:
            # In production, store in database
            # For now, use file-based storage
            credentials_dir = os.getenv('GOOGLE_CREDENTIALS_DIR', 'google_credentials')
            os.makedirs(credentials_dir, exist_ok=True)
            
            token_file = os.path.join(credentials_dir, f"{user_id}_token.json")
            
            if os.path.exists(token_file):
                return Credentials.from_authorized_user_file(token_file, SCOPES)
            
            return None
            
        except Exception as e:
            logger.error(f"Error loading user credentials: {e}")
            return None
    
    async def _save_user_credentials(self, user_id: str, credentials: Credentials):
        """Save user's Google Calendar credentials."""
        try:
            credentials_dir = os.getenv('GOOGLE_CREDENTIALS_DIR', 'google_credentials')
            os.makedirs(credentials_dir, exist_ok=True)
            
            token_file = os.path.join(credentials_dir, f"{user_id}_token.json")
            
            with open(token_file, 'w') as f:
                f.write(credentials.to_json())
                
            logger.info(f"Saved Google Calendar credentials for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error saving user credentials: {e}")
            raise
    
    async def _store_auth_flow(self, user_id: str, flow: InstalledAppFlow):
        """Store authorization flow for later completion in a file."""
        try:
            flow_dir = os.getenv('GOOGLE_OAUTH_FLOW_DIR', 'google_oauth_flows')
            os.makedirs(flow_dir, exist_ok=True)
            state_value = flow.oauth2session.state
            if callable(state_value):
                state_value = state_value()
            flow_data = {
                "user_id": user_id,
                "state": str(state_value),
                "code_verifier": getattr(flow, "code_verifier", None),
                "created_at": datetime.utcnow().isoformat(),
            }
            flow_file = os.path.join(flow_dir, f"{user_id}_flow.json")
            with open(flow_file, 'w') as f:
                json.dump(flow_data, f)
            logger.info(f"Stored Google OAuth flow for user {user_id} in file {flow_file}")
        except Exception as e:
            logger.error(f"Error storing Google OAuth flow in file: {e}")
    
    async def _get_auth_flow(self, user_id: str) -> Optional[InstalledAppFlow]:
        """Retrieve stored authorization flow from file and reconstruct."""
        try:
            flow_dir = os.getenv('GOOGLE_OAUTH_FLOW_DIR', 'google_oauth_flows')
            flow_file = os.path.join(flow_dir, f"{user_id}_flow.json")
            if not os.path.exists(flow_file):
                logger.error(f"No stored Google OAuth flow file for user {user_id}")
                return None
            with open(flow_file, 'r') as f:
                flow_data = json.load(f)
            client_config = await self._load_client_config()
            flow = InstalledAppFlow.from_client_config(
                client_config,
                SCOPES,
                redirect_uri='http://localhost:8000/api/v1/calendar/google/callback'
            )
            flow.oauth2session.state = flow_data.get("state")
            if flow_data.get("code_verifier"):
                flow.code_verifier = flow_data["code_verifier"]
            return flow
        except Exception as e:
            logger.error(f"Error retrieving Google OAuth flow from file: {e}")
            return None

# Global service instance
google_calendar_service = GoogleCalendarService()

async def get_google_calendar_service() -> GoogleCalendarService:
    """Get Google Calendar service instance."""
    return google_calendar_service