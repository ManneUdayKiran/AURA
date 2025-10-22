"""
Event Extraction Service - Intelligently extracts calendar events from natural language
"""
import json
import re
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta, date
from app.services.ai_service import AIService
from app.models.calendar import EventType, EventPriority, EventExtractionResult

class EventExtractionService:
    """Service for extracting calendar events from natural language."""
    
    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service
        self.conversation_contexts = {}
    
    def extract_event_info(self, user_message: str, conversation_id: str = None) -> Dict[str, Any]:
        """Extract calendar event information from user message using AI and pattern matching."""
        
        # Get conversation context
        context = self._get_conversation_context(conversation_id) if conversation_id else {}
        
        # Calendar event indicators
        event_indicators = [
            r'add.*reminder', r'remind.*me', r'birthday.*reminder',
            r'schedule.*meeting', r'book.*appointment', r'calendar.*event',
            r'set.*reminder', r'create.*event', r'add.*to.*calendar',
            r'meeting.*with', r'appointment.*at', r'birthday.*on',
            r'deadline.*on', r'due.*on', r'remember.*to'
        ]
        
        # Check if this is event-related
        is_event_request = any(re.search(pattern, user_message.lower()) for pattern in event_indicators)
        
        if not is_event_request:
            return {"is_calendar_request": False}
        
        # Extract basic information using patterns
        extracted_info = {
            "is_calendar_request": True,
            "title": self._extract_title(user_message),
            "description": self._extract_description(user_message),
            "start_date": self._extract_start_date(user_message),
            "end_date": self._extract_end_date(user_message),
            "all_day": self._is_all_day_event(user_message),
            "event_type": self._extract_event_type(user_message),
            "priority": self._extract_priority(user_message),
            "location": self._extract_location(user_message),
            "reminder_minutes": self._extract_reminder_times(user_message),
            "context": context
        }
        
        # Use AI to enhance extraction
        enhanced_info = self._ai_enhance_extraction(user_message, extracted_info, context)
        
        # Determine what information is missing
        missing_info = self._identify_missing_info(enhanced_info)
        
        return {
            **enhanced_info,
            "missing_info": missing_info,
            "needs_clarification": len(missing_info) > 0,
            "confidence": self._calculate_confidence(enhanced_info)
        }
    
    def _extract_title(self, text: str) -> Optional[str]:
        """Extract event title from text."""
        
        # Patterns for different event types
        title_patterns = [
            # Birthday patterns
            r'birthday.*?(?:reminder|for)\s+([^.!?\n]+)',
            r'([^\'\"]*?)\'?s?\s+birthday',
            # General reminder patterns
            r'remind.*?me.*?(?:to|about)\s+([^.!?\n]+)',
            r'reminder.*?(?:for|about)\s+([^.!?\n]+)', 
            # Meeting/appointment patterns
            r'meeting.*?(?:with|about)\s+([^.!?\n]+)',
            r'appointment.*?(?:with|for)\s+([^.!?\n]+)',
            # General event patterns
            r'add.*?(?:event|reminder).*?["\']([^"\']+)["\']',
            r'(?:schedule|book|create)\s+([^.!?\n]+)',
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                # Clean up common words
                title = re.sub(r'\s+(on|at|by|for|in|to|the)\s+.*$', '', title, flags=re.IGNORECASE)
                if len(title) > 2 and len(title) < 100:
                    return title.strip()
        
        # Fallback: look for quoted text or key phrases
        quoted_match = re.search(r'["\']([^"\']{3,50})["\']', text)
        if quoted_match:
            return quoted_match.group(1).strip()
        
        return None
    
    def _extract_description(self, text: str) -> Optional[str]:
        """Extract event description from text."""
        
        # Look for description indicators
        desc_patterns = [
            r'(?:details?|notes?|description)[:\s]+([^.!?\n]{10,})',
            r'(?:about|regarding)[:\s]+([^.!?\n]{10,})',
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Use the original text as description if it's detailed enough
        if len(text) > 50:
            return text[:300] + "..." if len(text) > 300 else text
        
        return None
    
    def _extract_start_date(self, text: str) -> Optional[datetime]:
        """Extract start date from text."""
        
        # Date patterns
        date_patterns = [
            # Specific dates - with typos support
            r'on\s+(\d{1,2})\s+(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec|cotober|ocotber|obtober|sepember|septmber|setember|novmber|novemer|novebmer|feburary|febuary|febraury)\s+(\d{2,4})',
            r'(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})',
            r'(\d{4})-(\d{1,2})-(\d{1,2})',
            # Relative dates
            r'tomorrow',
            r'today', 
            r'next\s+week',
            r'next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)',
            r'in\s+(\d+)\s+days?',
            r'in\s+(\d+)\s+weeks?',
        ]
        
        current_year = datetime.now().year
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if 'tomorrow' in pattern:
                    return datetime.now() + timedelta(days=1)
                elif 'today' in pattern:
                    return datetime.now()
                elif 'next week' in pattern:
                    return datetime.now() + timedelta(days=7)
                elif 'in' in pattern and 'days' in pattern:
                    days = int(match.group(1))
                    return datetime.now() + timedelta(days=days)
                elif 'in' in pattern and 'weeks' in pattern:
                    weeks = int(match.group(1))
                    return datetime.now() + timedelta(weeks=weeks)
                elif 'next' in pattern:  # next [weekday]
                    weekday = match.group(1).lower()
                    days_ahead = self._days_until_weekday(weekday)
                    return datetime.now() + timedelta(days=days_ahead)
                elif len(match.groups()) >= 3:  # Full date
                    try:
                        if match.group(2).isalpha():  # Month name format
                            day = int(match.group(1))
                            month_name = match.group(2).lower()
                            year = int(match.group(3))
                            if year < 100:
                                year += 2000
                            
                            month_map = {
                                'january': 1, 'february': 2, 'march': 3, 'april': 4,
                                'may': 5, 'june': 6, 'july': 7, 'august': 8,
                                'september': 9, 'october': 10, 'november': 11, 'december': 12,
                                # Common typos
                                'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'jun': 6,
                                'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
                                'cotober': 10, 'ocotber': 10, 'obtober': 10,  # Common October typos
                                'sepember': 9, 'septmber': 9, 'setember': 9,   # Common September typos
                                'novmber': 11, 'novemer': 11, 'novebmer': 11,  # Common November typos
                                'feburary': 2, 'febuary': 2, 'febraury': 2     # Common February typos
                            }
                            month = month_map.get(month_name.lower(), 1)
                            return datetime(year, month, day)
                        else:  # Numeric date format
                            if '/' in text:  # MM/DD/YYYY or DD/MM/YYYY
                                month, day, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
                            else:  # YYYY-MM-DD
                                year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
                            
                            if year < 100:
                                year += 2000
                                
                            return datetime(year, month, day)
                    except (ValueError, KeyError):
                        continue
        
        return None
    
    def _extract_end_date(self, text: str) -> Optional[datetime]:
        """Extract end date from text."""
        # Look for end time patterns
        end_patterns = [
            r'(?:until|to|through)\s+(\d{1,2}:\d{2})',
            r'for\s+(\d+)\s+(?:hours?|hrs?)',
            r'for\s+(\d+)\s+(?:minutes?|mins?)',
        ]
        
        for pattern in end_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                # This would need more sophisticated parsing
                # For now, return None and let the system use default durations
                pass
        
        return None
    
    def _is_all_day_event(self, text: str) -> bool:
        """Determine if this is an all-day event."""
        all_day_indicators = [
            r'all\s+day', r'birthday', r'anniversary', r'holiday',
            r'vacation', r'conference', r'deadline'
        ]
        
        return any(re.search(pattern, text.lower()) for pattern in all_day_indicators)
    
    def _extract_event_type(self, text: str) -> EventType:
        """Extract event type from text."""
        
        type_patterns = {
            EventType.BIRTHDAY: [r'birthday', r'bday', r'born'],
            EventType.MEETING: [r'meeting', r'call', r'conference', r'discussion'],
            EventType.APPOINTMENT: [r'appointment', r'visit', r'checkup', r'consultation'],
            EventType.REMINDER: [r'reminder', r'remind', r'remember', r'don\'t forget'],
            EventType.DEADLINE: [r'deadline', r'due', r'submit', r'finish'],
            EventType.VACATION: [r'vacation', r'holiday', r'leave', r'off'],
        }
        
        text_lower = text.lower()
        
        for event_type, patterns in type_patterns.items():
            if any(re.search(pattern, text_lower) for pattern in patterns):
                return event_type
        
        return EventType.OTHER
    
    def _extract_priority(self, text: str) -> EventPriority:
        """Extract priority from text."""
        
        priority_patterns = {
            EventPriority.URGENT: [r'urgent', r'asap', r'critical', r'emergency', r'important'],
            EventPriority.HIGH: [r'high\s+priority', r'high', r'soon', r'quickly'],
            EventPriority.LOW: [r'low\s+priority', r'low', r'whenever', r'eventually'],
        }
        
        text_lower = text.lower()
        
        for priority, patterns in priority_patterns.items():
            if any(re.search(pattern, text_lower) for pattern in patterns):
                return priority
        
        return EventPriority.MEDIUM
    
    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location from text."""
        location_patterns = [
            r'(?:at|in|location)\s+([^.!?\n]{2,50})',
            r'meeting\s+(?:room|at)\s+([^.!?\n]{2,50})',
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                if len(location) > 2:
                    return location
        
        return None
    
    def _extract_reminder_times(self, text: str) -> List[int]:
        """Extract reminder times in minutes before event."""
        
        reminder_patterns = [
            r'remind.*?(\d+)\s+(?:minutes?|mins?)\s+before',
            r'remind.*?(\d+)\s+(?:hours?|hrs?)\s+before',
            r'remind.*?(\d+)\s+(?:days?)\s+before',
        ]
        
        reminders = []
        
        for pattern in reminder_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = int(match.group(1))
                if 'minutes' in pattern or 'mins' in pattern:
                    reminders.append(value)
                elif 'hours' in pattern or 'hrs' in pattern:
                    reminders.append(value * 60)
                elif 'days' in pattern:
                    reminders.append(value * 24 * 60)
        
        # Default reminders if none specified
        if not reminders:
            event_type = self._extract_event_type(text)
            if event_type == EventType.BIRTHDAY:
                return [1440, 60]  # 1 day and 1 hour before
            elif event_type == EventType.MEETING:
                return [15, 60]    # 15 minutes and 1 hour before
            else:
                return [60]        # 1 hour before
        
        return reminders
    
    def _days_until_weekday(self, weekday: str) -> int:
        """Calculate days until next occurrence of weekday."""
        weekdays = {
            'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3,
            'friday': 4, 'saturday': 5, 'sunday': 6
        }
        
        target_day = weekdays.get(weekday.lower(), 0)
        current_day = datetime.now().weekday()
        
        days_ahead = target_day - current_day
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        
        return days_ahead
    
    def _ai_enhance_extraction(self, user_message: str, extracted_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Use AI to enhance and validate extracted information."""
        # For now, return extracted info as-is
        # Could be enhanced with AI validation and enrichment
        return extracted_info
    
    def _identify_missing_info(self, extracted_info: Dict[str, Any]) -> List[str]:
        """Identify what required information is missing."""
        missing = []
        
        # Title is required
        if not extracted_info.get("title"):
            missing.append("title")
        
        # Date is required
        if not extracted_info.get("start_date"):
            missing.append("date")
        
        return missing
    
    def _calculate_confidence(self, extracted_info: Dict[str, Any]) -> float:
        """Calculate confidence score for extraction."""
        confidence = 0.0
        
        if extracted_info.get("title"):
            confidence += 0.4
        if extracted_info.get("start_date"):
            confidence += 0.4
        if extracted_info.get("event_type") != EventType.OTHER:
            confidence += 0.1
        if extracted_info.get("description"):
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _get_conversation_context(self, conversation_id: str) -> Dict[str, Any]:
        """Get stored conversation context."""
        return self.conversation_contexts.get(conversation_id, {})
    
    def _update_conversation_context(self, conversation_id: str, extracted_info: Dict[str, Any]):
        """Update conversation context with new information."""
        if conversation_id not in self.conversation_contexts:
            self.conversation_contexts[conversation_id] = {}
        
        context = self.conversation_contexts[conversation_id]
        
        # Merge new information with existing context
        for key, value in extracted_info.items():
            if value and key not in ["missing_info", "needs_clarification", "confidence"]:
                context[key] = value
        
        context["last_updated"] = datetime.now().isoformat()
    
    def create_event_from_extracted_info(self, extracted_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create calendar event object from extracted information."""
        
        start_date = extracted_info.get("start_date")
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        
        # Set default end date if not provided
        end_date = extracted_info.get("end_date")
        if not end_date and start_date:
            if extracted_info.get("all_day", False):
                end_date = start_date.replace(hour=23, minute=59)
            else:
                end_date = start_date + timedelta(hours=1)  # Default 1 hour duration
        
        return {
            "title": extracted_info.get("title", "Untitled Event"),
            "description": extracted_info.get("description"),
            "start_date": start_date,
            "end_date": end_date,
            "all_day": extracted_info.get("all_day", False),
            "event_type": extracted_info.get("event_type", EventType.OTHER),
            "priority": extracted_info.get("priority", EventPriority.MEDIUM),
            "location": extracted_info.get("location"),
            "reminder_minutes": extracted_info.get("reminder_minutes", [60]),
            "tags": ["ai-created"],
            "created_by_ai": True,
            "ai_context": f"Created from natural language"
        }
    
    async def generate_clarification_response(self, extracted_info: Dict[str, Any], conversation_id: str = None) -> str:
        """Generate AI response asking for missing event information."""
        
        missing_info = extracted_info.get("missing_info", [])
        
        if not missing_info:
            return await self._generate_event_confirmation_response(extracted_info)
        
        # Create AI prompt for asking clarification
        clarification_prompt = f"""
        A user wants to create a calendar event. I've extracted this information:
        - Title: {extracted_info.get('title', 'Not specified')}
        - Date: {extracted_info.get('start_date', 'Not specified')}
        - Event Type: {extracted_info.get('event_type', 'Not specified')}
        - Priority: {extracted_info.get('priority', 'Medium')}
        
        Missing information: {', '.join(missing_info)}
        
        Generate a helpful response that:
        1. Acknowledges what I understood about the event
        2. Asks for the missing information in a natural way
        3. Provides helpful examples or suggestions
        4. Keeps the conversation flowing naturally
        
        Use plain text only, no markdown formatting.
        """
        
        try:
            response = await self.ai_service.chat_completion(
                message=clarification_prompt,
                conversation_history=[],
                temperature=0.7
            )
            
            # Store context for next interaction
            if conversation_id:
                self._update_conversation_context(conversation_id, extracted_info)
            
            return response.get("message", "I need more information to create this event. What date would you like?")
        except Exception as e:
            return f"I'd like to help you create this event! Could you please specify the {' and '.join(missing_info)}?"
    
    async def _generate_event_confirmation_response(self, extracted_info: Dict[str, Any]) -> str:
        """Generate confirmation response when all event info is available."""
        
        try:
            start_date = extracted_info.get('start_date')
            date_str = start_date.strftime('%B %d, %Y') if start_date else 'the specified date'
            
            return f"Perfect! I'll create a {extracted_info.get('event_type', 'calendar').replace('_', ' ')} event '{extracted_info.get('title')}' on {date_str}. The event will be added to your calendar with appropriate reminders."
            
        except Exception:
            return "Great! I'll create that calendar event for you."