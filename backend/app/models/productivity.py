"""
Productivity-related database models
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from app.models.base import BaseDocument


class FocusSession(BaseDocument):
    """Focus session tracking model"""
    user_id: str
    task_id: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: int = 0  # in minutes
    interruptions: int = 0
    focus_score: int = 0  # 0-100
    activity_type: str = "work"
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


class DistractionLog(BaseDocument):
    """Distraction event tracking"""
    user_id: str
    session_id: Optional[str] = None  # Link to focus session if applicable
    type: str  # 'social_media', 'notification', 'website', 'phone', 'other'
    source: str
    duration: int  # in minutes
    impact: str = "medium"  # 'low', 'medium', 'high'
    timestamp: datetime = Field(default_factory=datetime.now)


class ProductivityGoal(BaseDocument):
    """User productivity goals"""
    user_id: str
    title: str
    description: str
    target_value: float
    current_value: float = 0
    unit: str  # 'tasks', 'hours', 'points', etc.
    category: str = "productivity"  # 'productivity', 'learning', 'health', 'career'
    deadline: datetime
    daily_target: float
    status: str = "active"  # 'active', 'completed', 'paused', 'cancelled'
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class DailyMetrics(BaseDocument):
    """Daily productivity metrics"""
    user_id: str
    date: date
    tasks_completed: int = 0
    tasks_planned: int = 0
    completion_rate: float = 0.0
    total_focus_time: int = 0  # in minutes
    distraction_events: int = 0
    productivity_score: int = 0  # 0-100
    top_time_wasters: List[Dict[str, Any]] = []
    achievements: List[str] = []
    focus_sessions_count: int = 0
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class WeeklyMetrics(BaseDocument):
    """Weekly productivity summary"""
    user_id: str
    week_start: date
    week_end: date
    total_productive_hours: float = 0
    avg_daily_completion_rate: float = 0
    best_day: Optional[Dict[str, Any]] = None
    worst_day: Optional[Dict[str, Any]] = None
    trends: Dict[str, str] = {}
    recommendations: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)


class TimeBlock(BaseDocument):
    """Time blocking for schedule management"""
    user_id: str
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    category: str = "work"
    priority: str = "medium"  # 'low', 'medium', 'high'
    status: str = "planned"  # 'planned', 'in_progress', 'completed', 'cancelled'
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    effectiveness_score: Optional[int] = None  # 0-100
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


class ActivityLog(BaseDocument):
    """Detailed activity tracking"""
    user_id: str
    activity_name: str
    category: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: int = 0  # in minutes
    productivity_rating: int = 5  # 1-10
    tags: List[str] = []
    notes: Optional[str] = None
    automatic: bool = False  # True if logged automatically, False if manual
    created_at: datetime = Field(default_factory=datetime.now)


class ProductivityInsightLog(BaseDocument):
    """Generated insights and recommendations"""
    user_id: str
    insight_type: str  # 'achievement', 'improvement', 'warning', 'suggestion'
    title: str
    description: str
    data: Optional[Dict[str, Any]] = None
    actionable: bool = False
    priority: str = "medium"  # 'low', 'medium', 'high'
    status: str = "new"  # 'new', 'read', 'acted_upon', 'dismissed'
    generated_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


class HabitTracker(BaseDocument):
    """Daily habit tracking"""
    user_id: str
    habit_name: str
    description: Optional[str] = None
    target_frequency: str = "daily"  # 'daily', 'weekly', 'monthly'
    target_value: int = 1  # times per frequency period
    category: str = "productivity"
    difficulty: str = "medium"  # 'easy', 'medium', 'hard'
    streak: int = 0
    best_streak: int = 0
    completion_dates: List[date] = []
    status: str = "active"  # 'active', 'paused', 'completed'
    created_at: datetime = Field(default_factory=datetime.now)


class HabitCompletion(BaseDocument):
    """Individual habit completion records"""
    user_id: str
    habit_id: str
    completion_date: date
    value: int = 1  # number of times completed that day
    quality_rating: Optional[int] = None  # 1-10
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


class MoodEntry(BaseDocument):
    """Daily mood and energy tracking"""
    user_id: str
    date: date
    mood_score: int  # 1-10
    energy_level: int  # 1-10
    stress_level: int  # 1-10
    motivation: int  # 1-10
    focus_quality: int  # 1-10
    sleep_hours: Optional[float] = None
    exercise_minutes: Optional[int] = None
    notes: Optional[str] = None
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)


# Request/Response models for API

class CreateGoalRequest(BaseModel):
    title: str
    description: str
    target_value: float
    unit: str
    deadline: datetime
    category: str = "productivity"
    daily_target: Optional[float] = None


class UpdateGoalProgressRequest(BaseModel):
    progress_value: float
    notes: Optional[str] = None


class CreateHabitRequest(BaseModel):
    habit_name: str
    description: Optional[str] = None
    target_frequency: str = "daily"
    target_value: int = 1
    category: str = "productivity"
    difficulty: str = "medium"


class LogHabitCompletionRequest(BaseModel):
    habit_id: str
    completion_date: date
    value: int = 1
    quality_rating: Optional[int] = None
    notes: Optional[str] = None


class TimeBlockRequest(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    category: str = "work"
    priority: str = "medium"


class ActivityLogRequest(BaseModel):
    activity_name: str
    category: str
    start_time: datetime
    end_time: Optional[datetime] = None
    productivity_rating: int = 5
    tags: List[str] = []
    notes: Optional[str] = None


class MoodEntryRequest(BaseModel):
    date: Optional[date] = None
    mood_score: int
    energy_level: int
    stress_level: int
    motivation: int
    focus_quality: int
    sleep_hours: Optional[float] = None
    exercise_minutes: Optional[int] = None
    notes: Optional[str] = None
    tags: List[str] = []