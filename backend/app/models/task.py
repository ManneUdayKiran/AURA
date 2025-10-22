from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum
from bson import ObjectId

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskSource(str, Enum):
    USER = "user"
    AI_SUGGESTED = "ai_suggested"
    AI_GENERATED = "ai_generated"

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    due_date: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)
    source: TaskSource = TaskSource.USER
    estimated_duration: Optional[int] = Field(None, description="Estimated duration in minutes")
    actual_duration: Optional[int] = Field(None, description="Actual time spent in minutes")
    is_recurring: bool = False
    recurrence_pattern: Optional[str] = Field(None, description="Cron-like pattern for recurring tasks")
    ai_context: Optional[str] = Field(None, description="AI context used for suggestion")

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[TaskPriority] = None
    status: Optional[TaskStatus] = None
    due_date: Optional[datetime] = None
    tags: Optional[List[str]] = None
    estimated_duration: Optional[int] = None
    actual_duration: Optional[int] = None
    is_recurring: Optional[bool] = None
    recurrence_pattern: Optional[str] = None

class TaskInDB(TaskBase):
    id: str = Field(..., alias="_id")
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    paused_at: Optional[datetime] = None
    time_tracked: int = Field(default=0, description="Total time tracked in minutes")
    is_active: bool = Field(default=False, description="Whether task is currently being tracked")
    email_notifications: bool = Field(default=True, description="Send email notifications for this task")
    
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
                "title": "Complete project proposal",
                "description": "Write and review the Q4 project proposal document",
                "priority": "high",
                "status": "pending",
                "due_date": "2024-01-15T10:00:00Z",
                "tags": ["work", "urgent"],
                "user_id": "507f1f77bcf86cd799439012",
                "created_at": "2024-01-01T08:00:00Z",
                "updated_at": "2024-01-01T08:00:00Z"
            }
        }

class TaskResponse(TaskInDB):
    pass

class TaskSuggestionRequest(BaseModel):
    user_context: str = Field(..., description="Context for task suggestions (e.g., current goals, projects)")
    preferences: dict = Field(..., description="User preferences for task suggestions")
    num_suggestions: int = Field(default=5, ge=1, le=10, description="Number of task suggestions to generate")
    priority_preference: Optional[TaskPriority] = Field(None, description="Preferred priority level")
    time_available: Optional[int] = Field(None, description="Available time in minutes")

class TaskSuggestion(BaseModel):
    title: str
    description: str
    priority: TaskPriority
    estimated_duration: int
    tags: List[str]
    reasoning: str = Field(..., description="AI's reasoning for this suggestion")

class TaskSuggestionResponse(BaseModel):
    suggestions: List[TaskSuggestion]
    context_analysis: str = Field(..., description="AI's analysis of the provided context")
    
class TaskTrackingAction(str, Enum):
    START = "start"
    PAUSE = "pause"
    STOP = "stop"
    RESUME = "resume"

class TaskTrackingRequest(BaseModel):
    action: TaskTrackingAction

class TaskTrackingResponse(BaseModel):
    task_id: str
    action: TaskTrackingAction
    timestamp: datetime
    duration: Optional[int] = Field(None, description="Duration in minutes for completed sessions")
    is_active: bool
    total_time: int = Field(..., description="Total time tracked for this task in minutes")