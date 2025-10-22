"""
Productivity Analytics API - Tracks user activity and generates insights
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
import uuid
import json
from datetime import datetime, timedelta
from app.core.config import settings
from app.models.base import BaseDocument
from app.services.ai_service import AIService

router = APIRouter()

# Analytics models
class ProductivityMetrics(BaseDocument):
    date: str
    tasks_completed: int
    tasks_planned: int
    completion_rate: float
    total_focus_time: int  # in minutes
    distraction_events: int
    productivity_score: int  # 0-100
    top_time_wasters: List[Dict[str, Any]]
    achievements: List[str]
    focus_sessions: List[Dict[str, Any]]

class WeeklyReport(BaseDocument):
    week_start: str
    week_end: str
    total_productive_hours: float
    avg_daily_completion_rate: float
    best_day: Dict[str, Any]
    worst_day: Dict[str, Any]
    trends: Dict[str, str]
    recommendations: List[str]

class FocusSessionRequest(BaseDocument):
    task_id: Optional[str] = None
    activity_type: str = "work"

class FocusSessionResponse(BaseDocument):
    id: str
    task_id: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: int  # in minutes
    interruptions: int
    focus_score: int  # 0-100
    activity_type: str
    notes: Optional[str] = None

class DistractionEvent(BaseDocument):
    type: str  # 'social_media', 'notification', 'website', 'phone', 'other'
    source: str
    duration: int
    impact: str  # 'low', 'medium', 'high'
    timestamp: datetime

class GoalProgress(BaseDocument):
    id: str
    title: str
    description: str
    target_value: float
    current_value: float
    unit: str
    deadline: datetime
    category: str  # 'productivity', 'learning', 'health', 'career'
    progress: float  # 0-100
    on_track: bool
    daily_target: float

class ProductivityInsight(BaseDocument):
    type: str  # 'achievement', 'improvement', 'warning', 'suggestion'
    title: str
    description: str
    data: Optional[Dict[str, Any]] = None
    actionable: bool
    priority: str  # 'low', 'medium', 'high'

class GoalUpdateRequest(BaseDocument):
    value: float
    notes: Optional[str] = None
    timestamp: datetime

class TimeTrackingData(BaseDocument):
    total_time: int
    category_breakdown: List[Dict[str, Any]]
    daily_breakdown: List[Dict[str, Any]]
    top_activities: List[Dict[str, Any]]

class ProductivityTip(BaseDocument):
    tip: str
    category: str
    difficulty: str  # 'easy', 'medium', 'hard'
    estimated_impact: str  # 'low', 'medium', 'high'
    personalized: bool
    source: str

# In-memory storage (in production, use database)
focus_sessions = {}
user_metrics = {}
user_goals = {}
distraction_logs = {}

def calculate_productivity_score(completion_rate: float, focus_time: int, distractions: int) -> int:
    """Calculate productivity score based on various factors"""
    # Base score from completion rate
    score = completion_rate * 60  # 0-60 points
    
    # Add points for focus time (up to 30 points)
    focus_points = min(30, (focus_time / 480) * 30)  # 8 hours = max points
    score += focus_points
    
    # Deduct points for distractions (up to 10 points)
    distraction_penalty = min(10, distractions * 2)
    score -= distraction_penalty
    
    return max(0, min(100, int(score)))

def generate_achievements(metrics: ProductivityMetrics) -> List[str]:
    """Generate achievement messages based on metrics"""
    achievements = []
    
    if metrics.completion_rate >= 1.0:
        achievements.append("🎯 Perfect Day - Completed all planned tasks!")
    elif metrics.completion_rate >= 0.8:
        achievements.append("⭐ Highly Productive - Completed 80%+ of tasks!")
    
    if metrics.total_focus_time >= 240:  # 4+ hours
        achievements.append("🔥 Deep Work Champion - 4+ hours of focused work!")
    
    if metrics.distraction_events <= 3:
        achievements.append("🎯 Focus Master - Minimal distractions today!")
    
    if metrics.productivity_score >= 90:
        achievements.append("🏆 Productivity Superstar - 90+ score!")
    
    return achievements

@router.get("/daily", response_model=ProductivityMetrics)
async def get_daily_metrics(
    date: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user)
):
    """Get daily productivity metrics"""
    target_date = date or datetime.now().strftime('%Y-%m-%d')
    
    # TODO: Get actual data from database
    # For now, generate sample data
    
    # Sample calculations
    tasks_completed = 8
    tasks_planned = 10
    completion_rate = tasks_completed / tasks_planned
    focus_time = 180  # minutes
    distractions = 5
    
    productivity_score = calculate_productivity_score(completion_rate, focus_time, distractions)
    
    sample_metrics = ProductivityMetrics(
        date=target_date,
        tasks_completed=tasks_completed,
        tasks_planned=tasks_planned,
        completion_rate=completion_rate,
        total_focus_time=focus_time,
        distraction_events=distractions,
        productivity_score=productivity_score,
        top_time_wasters=[
            {"activity": "Social Media", "time_spent": 45, "category": "distraction"},
            {"activity": "Unnecessary Meetings", "time_spent": 30, "category": "work"},
            {"activity": "Email Check", "time_spent": 25, "category": "communication"}
        ],
        achievements=generate_achievements(ProductivityMetrics(
            date=target_date,
            tasks_completed=tasks_completed,
            tasks_planned=tasks_planned,
            completion_rate=completion_rate,
            total_focus_time=focus_time,
            distraction_events=distractions,
            productivity_score=productivity_score,
            top_time_wasters=[],
            achievements=[],
            focus_sessions=[]
        )),
        focus_sessions=[
            {
                "start_time": "2025-10-05T09:00:00Z",
                "duration": 90,
                "task": "Project Planning",
                "efficiency": 85
            },
            {
                "start_time": "2025-10-05T14:00:00Z",
                "duration": 60,
                "task": "Code Review",
                "efficiency": 78
            }
        ]
    )
    
    return sample_metrics

@router.get("/weekly", response_model=WeeklyReport)
async def get_weekly_report(
    week_start: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user)
):
    """Get weekly productivity report"""
    if week_start:
        start_date = datetime.strptime(week_start, '%Y-%m-%d')
    else:
        # Get current week start (Monday)
        today = datetime.now()
        start_date = today - timedelta(days=today.weekday())
    
    end_date = start_date + timedelta(days=6)
    
    # TODO: Calculate actual weekly metrics from database
    
    sample_report = WeeklyReport(
        week_start=start_date.strftime('%Y-%m-%d'),
        week_end=end_date.strftime('%Y-%m-%d'),
        total_productive_hours=28.5,
        avg_daily_completion_rate=0.82,
        best_day={
            "date": (start_date + timedelta(days=2)).strftime('%Y-%m-%d'),
            "score": 95,
            "reason": "Perfect task completion and high focus time"
        },
        worst_day={
            "date": (start_date + timedelta(days=4)).strftime('%Y-%m-%d'),
            "score": 65,
            "reason": "Many distractions and incomplete tasks"
        },
        trends={
            "productivity": "improving",
            "focus_time": "increasing",
            "efficiency": "up"
        },
        recommendations=[
            "Schedule focused work blocks in the morning",
            "Reduce meeting frequency on Fridays",
            "Use productivity techniques during low-energy periods"
        ]
    )
    
    return sample_report

@router.post("/focus/start", response_model=FocusSessionResponse)
async def start_focus_session(
    request: FocusSessionRequest,
    current_user: User = Depends(get_current_user)
):
    """Start a new focus session"""
    session_id = str(uuid.uuid4())
    
    session_data = {
        "id": session_id,
        "user_id": current_user.id,
        "task_id": request.task_id,
        "start_time": datetime.now(),
        "end_time": None,
        "duration": 0,
        "interruptions": 0,
        "focus_score": 0,
        "activity_type": request.activity_type,
        "notes": None
    }
    
    focus_sessions[session_id] = session_data
    
    return FocusSessionResponse(**session_data)

@router.post("/focus/{session_id}/end", response_model=FocusSessionResponse)
async def end_focus_session(
    session_id: str,
    notes: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """End a focus session"""
    if session_id not in focus_sessions:
        raise HTTPException(status_code=404, detail="Focus session not found")
    
    session = focus_sessions[session_id]
    
    if session["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Calculate session metrics
    end_time = datetime.now()
    duration = int((end_time - session["start_time"]).total_seconds() / 60)
    
    # Simple focus score calculation (in real app, use more sophisticated metrics)
    base_score = 80
    interruption_penalty = session["interruptions"] * 5
    focus_score = max(0, min(100, base_score - interruption_penalty))
    
    # Update session
    session.update({
        "end_time": end_time,
        "duration": duration,
        "focus_score": focus_score,
        "notes": notes
    })
    
    return FocusSessionResponse(**session)

@router.post("/distraction")
async def log_distraction(
    distraction: DistractionEvent,
    current_user: User = Depends(get_current_user)
):
    """Log a distraction event"""
    distraction_id = str(uuid.uuid4())
    
    if current_user.id not in distraction_logs:
        distraction_logs[current_user.id] = []
    
    distraction_logs[current_user.id].append({
        "id": distraction_id,
        "timestamp": distraction.timestamp,
        "type": distraction.type,
        "source": distraction.source,
        "duration": distraction.duration,
        "impact": distraction.impact
    })
    
    return {"message": "Distraction logged successfully"}

@router.get("/focus/history", response_model=List[FocusSessionResponse])
async def get_focus_history(
    days: int = Query(7, ge=1, le=30),
    current_user: User = Depends(get_current_user)
):
    """Get focus session history"""
    user_sessions = [
        session for session in focus_sessions.values()
        if session.get("user_id") == current_user.id and session.get("end_time")
    ]
    
    # Filter by date range
    cutoff_date = datetime.now() - timedelta(days=days)
    recent_sessions = [
        session for session in user_sessions
        if session["start_time"] >= cutoff_date
    ]
    
    return [FocusSessionResponse(**session) for session in recent_sessions]

@router.get("/insights")
async def generate_insights(
    timeframe: str = Query("week", regex="^(day|week|month)$"),
    current_user: User = Depends(get_current_user)
):
    """Generate productivity insights and recommendations"""
    ai_service = AIService()
    
    # TODO: Get actual user data for insights
    # For now, generate sample insights
    
    sample_insights = {
        "insights": [
            {
                "type": "achievement",
                "title": "Productivity Streak",
                "description": "You've maintained high productivity for 5 consecutive days!",
                "actionable": False,
                "priority": "low"
            },
            {
                "type": "improvement",
                "title": "Focus Time Increase",
                "description": "Your average focus session duration increased by 20% this week.",
                "actionable": False,
                "priority": "medium"
            },
            {
                "type": "warning",
                "title": "Distraction Pattern",
                "description": "Social media usage peaks between 2-4 PM. Consider using app blockers.",
                "actionable": True,
                "priority": "high"
            },
            {
                "type": "suggestion",
                "title": "Optimize Schedule",
                "description": "Your most productive hours are 9-11 AM. Schedule important tasks then.",
                "actionable": True,
                "priority": "medium"
            }
        ],
        "overall_score": 82,
        "trending": "up",
        "next_goals": [
            "Increase daily focus time to 4 hours",
            "Reduce distractions by 25%",
            "Complete all planned tasks for 3 consecutive days"
        ]
    }
    
    return sample_insights

@router.post("/goals/{goal_id}/progress", response_model=GoalProgress)
async def update_goal_progress(
    goal_id: str,
    update: GoalUpdateRequest,
    current_user: User = Depends(get_current_user)
):
    """Update progress on a goal"""
    # TODO: Implement actual goal tracking
    
    # Sample goal update
    sample_goal = GoalProgress(
        id=goal_id,
        title="Complete 50 Tasks This Month",
        description="Finish 50 tasks to improve productivity",
        target_value=50,
        current_value=update.value,
        unit="tasks",
        deadline=datetime.now() + timedelta(days=15),
        category="productivity",
        progress=update.value / 50 * 100,
        on_track=update.value >= (50 * 0.5),  # Simple calculation
        daily_target=50 / 30  # Assuming 30 days
    )
    
    return sample_goal

@router.get("/goals", response_model=List[GoalProgress])
async def get_active_goals(
    current_user: User = Depends(get_current_user)
):
    """Get all active goals for the user"""
    # TODO: Implement actual goal retrieval
    
    sample_goals = [
        GoalProgress(
            id=str(uuid.uuid4()),
            title="Complete 50 Tasks This Month",
            description="Finish 50 tasks to improve productivity",
            target_value=50,
            current_value=32,
            unit="tasks",
            deadline=datetime.now() + timedelta(days=15),
            category="productivity",
            progress=64,
            on_track=True,
            daily_target=1.67
        ),
        GoalProgress(
            id=str(uuid.uuid4()),
            title="Study 20 Hours This Week",
            description="Dedicate focused time to learning",
            target_value=20,
            current_value=12,
            unit="hours",
            deadline=datetime.now() + timedelta(days=3),
            category="learning",
            progress=60,
            on_track=True,
            daily_target=2.86
        )
    ]
    
    return sample_goals

@router.post("/goals", response_model=GoalProgress)
async def create_goal(
    goal_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Create a new productivity goal"""
    goal_id = str(uuid.uuid4())
    
    new_goal = GoalProgress(
        id=goal_id,
        title=goal_data["title"],
        description=goal_data["description"],
        target_value=goal_data["target_value"],
        current_value=0,
        unit=goal_data["unit"],
        deadline=datetime.fromisoformat(goal_data["deadline"]),
        category=goal_data["category"],
        progress=0,
        on_track=True,
        daily_target=goal_data["daily_target"]
    )
    
    # TODO: Save to database
    
    return new_goal

@router.get("/time-tracking", response_model=TimeTrackingData)
async def get_time_tracking(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user)
):
    """Get comprehensive time tracking data"""
    # TODO: Implement actual time tracking analytics
    
    sample_data = TimeTrackingData(
        total_time=2400,  # minutes (40 hours)
        category_breakdown=[
            {"category": "Development", "time": 1200, "percentage": 50},
            {"category": "Meetings", "time": 480, "percentage": 20},
            {"category": "Planning", "time": 360, "percentage": 15},
            {"category": "Learning", "time": 240, "percentage": 10},
            {"category": "Other", "time": 120, "percentage": 5}
        ],
        daily_breakdown=[
            {"date": "2025-10-01", "productive_time": 380, "distracted_time": 100, "efficiency": 79},
            {"date": "2025-10-02", "productive_time": 420, "distracted_time": 80, "efficiency": 84},
            {"date": "2025-10-03", "productive_time": 360, "distracted_time": 120, "efficiency": 75},
            {"date": "2025-10-04", "productive_time": 450, "distracted_time": 70, "efficiency": 87}
        ],
        top_activities=[
            {"activity": "Code Development", "time": 600, "frequency": 12},
            {"activity": "Code Review", "time": 300, "frequency": 8},
            {"activity": "Documentation", "time": 200, "frequency": 5},
            {"activity": "Testing", "time": 180, "frequency": 6}
        ]
    )
    
    return sample_data

@router.get("/tips", response_model=List[ProductivityTip])
async def get_productivity_tips(
    current_user: User = Depends(get_current_user)
):
    """Get personalized productivity tips"""
    ai_service = AIService()
    
    # TODO: Generate personalized tips based on user data
    
    sample_tips = [
        ProductivityTip(
            tip="Use the Pomodoro Technique: Work for 25 minutes, then take a 5-minute break",
            category="time_management",
            difficulty="easy",
            estimated_impact="high",
            personalized=False,
            source="productivity_research"
        ),
        ProductivityTip(
            tip="Based on your data, you're most productive in the morning. Schedule important tasks between 9-11 AM",
            category="scheduling",
            difficulty="easy",
            estimated_impact="medium",
            personalized=True,
            source="ai_analysis"
        ),
        ProductivityTip(
            tip="Try time-boxing: Allocate specific time slots for different types of work",
            category="planning",
            difficulty="medium",
            estimated_impact="high",
            personalized=False,
            source="productivity_research"
        )
    ]
    
    return sample_tips

@router.post("/export")
async def export_data(
    export_request: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Export productivity data in various formats"""
    format_type = export_request.get("format", "json")
    time_range = export_request.get("timeRange", {})
    
    # TODO: Implement actual data export
    
    # Generate download URL (in real implementation, create file and return signed URL)
    download_url = f"/downloads/{current_user.id}/{uuid.uuid4()}.{format_type}"
    expires_at = (datetime.now() + timedelta(hours=24)).isoformat()
    
    return {
        "download_url": download_url,
        "expires_at": expires_at
    }