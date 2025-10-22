from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum
from bson import ObjectId

class EventType(str, Enum):
    TASK = "task"
    MEETING = "meeting"
    REMINDER = "reminder"
    BIRTHDAY = "birthday"
    APPOINTMENT = "appointment"
    DEADLINE = "deadline"
    VACATION = "vacation"
    OTHER = "other"

class EventPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class RecurrenceType(str, Enum):
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"

class EventBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    start_date: datetime
    end_date: Optional[datetime] = None
    all_day: bool = False
    event_type: EventType = EventType.OTHER
    priority: EventPriority = EventPriority.MEDIUM
    location: Optional[str] = Field(None, max_length=200)
    attendees: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    recurrence: RecurrenceType = RecurrenceType.NONE
    recurrence_end: Optional[datetime] = None
    reminder_minutes: List[int] = Field(default_factory=lambda: [15])  # Default 15 minutes before
    is_reminder_sent: bool = False
    external_calendar_id: Optional[str] = None
    calendar_source: str = "aura"

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    all_day: Optional[bool] = None
    event_type: Optional[EventType] = None
    priority: Optional[EventPriority] = None
    location: Optional[str] = Field(None, max_length=200)
    attendees: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    recurrence: Optional[RecurrenceType] = None
    recurrence_end: Optional[datetime] = None
    reminder_minutes: Optional[List[int]] = None
    is_reminder_sent: Optional[bool] = None

class EventInDB(EventBase):
    id: str = Field(..., alias="_id")
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by_ai: bool = False
    ai_context: Optional[str] = None
    linked_task_id: Optional[str] = None
    
    @field_validator('id', mode='before')
    @classmethod
    def validate_object_id(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        return v
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {
            ObjectId: str
        }
        json_schema_extra = {
            "example": {
                "_id": "507f1f77bcf86cd799439011",
                "title": "Birthday Reminder",
                "description": "Remember John's birthday",
                "start_date": "2025-10-08T09:00:00Z",
                "all_day": True,
                "event_type": "birthday",
                "priority": "medium",
                "reminder_minutes": [1440, 60],  # 1 day and 1 hour before
                "user_id": "507f1f77bcf86cd799439012",
                "created_at": "2024-01-01T08:00:00Z",
                "updated_at": "2024-01-01T08:00:00Z"
            }
        }

class EventResponse(EventInDB):
    pass

class CalendarViewRequest(BaseModel):
    start_date: datetime
    end_date: datetime
    event_types: Optional[List[EventType]] = None
    include_tasks: bool = True
    include_reminders: bool = True

class CalendarViewResponse(BaseModel):
    events: List[EventResponse]
    tasks_as_events: List[Any] = Field(default_factory=list)
    total_count: int
    view_start: datetime
    view_end: datetime

class ReminderRequest(BaseModel):
    title: str
    description: Optional[str] = None
    remind_at: datetime
    event_type: EventType = EventType.REMINDER
    priority: EventPriority = EventPriority.MEDIUM
    tags: List[str] = Field(default_factory=list)

class BirthdayReminderRequest(BaseModel):
    person_name: str
    birthday_date: datetime  # Can include year or just month/day
    reminder_days_before: List[int] = Field(default_factory=lambda: [7, 1])  # 1 week and 1 day before
    notes: Optional[str] = None

class EventExtractionResult(BaseModel):
    is_calendar_request: bool
    event_type: Optional[EventType] = None
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    all_day: bool = False
    priority: Optional[EventPriority] = None
    location: Optional[str] = None
    reminder_minutes: List[int] = Field(default_factory=list)
    recurrence: Optional[RecurrenceType] = None
    needs_clarification: bool = False
    missing_info: List[str] = Field(default_factory=list)
    confidence: float = 0.0

class QuickEventRequest(BaseModel):
    natural_language: str = Field(..., description="Natural language event description")
    timezone: Optional[str] = Field(default="UTC", description="User's timezone")