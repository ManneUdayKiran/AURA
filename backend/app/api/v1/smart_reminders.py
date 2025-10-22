"""
Smart Reminders API endpoints.
Provides intelligent reminder management with AI-powered personalization.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from datetime import datetime, timedelta

from app.services.task_service import TaskService
from app.services.smart_reminder_service import (
    get_smart_reminder_service,
    SmartReminderService,
    SmartReminder,
    ReminderPreferences,
    ReminderChannel,
    ReminderType
)
from app.database.mongodb import get_database

from app.services.email_service import EmailService

router = APIRouter(prefix="/reminders", tags=["Smart Reminders"])

# Mock email service for now
class MockEmailService:
    async def send_email(self, to: str, subject: str, body: str) -> bool:
        return True

mock_email_service = MockEmailService()

# Dependency to get task service
def get_task_service():
    database = get_database()
    return TaskService(database)

def get_reminder_service(task_service: TaskService = Depends(get_task_service)) -> SmartReminderService:
    """Get smart reminder service instance"""
    return get_smart_reminder_service(task_service, mock_email_service)

@router.get("/generate", response_model=List[dict])
async def generate_smart_reminders(
    user_id: str = Query(..., description="User ID"),
    reminder_service: SmartReminderService = Depends(get_reminder_service)
):
    """
    Generate intelligent reminders for a user based on their tasks and behavior patterns.
    
    Returns a comprehensive list of personalized reminders including:
    - Due date reminders with optimal timing
    - Overdue task escalations
    - Priority escalation suggestions
    - Productivity nudges
    - Focus session recommendations
    """
    try:
        reminders = await reminder_service.create_smart_reminders(user_id)
        
        # Convert to serializable format
        reminder_data = []
        for reminder in reminders:
            reminder_dict = {
                "id": reminder.id,
                "user_id": reminder.user_id,
                "task_id": reminder.task_id,
                "reminder_type": reminder.reminder_type.value,
                "channels": [channel.value for channel in reminder.channels],
                "scheduled_time": reminder.scheduled_time.isoformat(),
                "title": reminder.title,
                "message": reminder.message,
                "priority_level": reminder.priority_level,
                "personalization_score": reminder.personalization_score,
                "context_data": reminder.context_data,
                "is_sent": reminder.is_sent,
                "created_at": reminder.created_at.isoformat() if reminder.created_at else None,
                "sent_at": reminder.sent_at.isoformat() if reminder.sent_at else None
            }
            reminder_data.append(reminder_dict)
        
        return reminder_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate reminders: {str(e)}")

@router.get("/preferences/{user_id}", response_model=dict)
async def get_reminder_preferences(
    user_id: str,
    reminder_service: SmartReminderService = Depends(get_reminder_service)
):
    """Get user's reminder preferences"""
    try:
        preferences = await reminder_service._get_user_preferences(user_id)
        
        return {
            "user_id": preferences.user_id,
            "preferred_channels": [channel.value for channel in preferences.preferred_channels],
            "quiet_hours_start": preferences.quiet_hours_start,
            "quiet_hours_end": preferences.quiet_hours_end,
            "frequency_cap": preferences.frequency_cap,
            "priority_threshold": preferences.priority_threshold,
            "smart_timing": preferences.smart_timing,
            "location_aware": preferences.location_aware,
            "productivity_nudges": preferences.productivity_nudges,
            "break_reminders": preferences.break_reminders
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get preferences: {str(e)}")

@router.put("/preferences/{user_id}", response_model=dict)
async def update_reminder_preferences(
    user_id: str,
    preferences_data: dict,
    reminder_service: SmartReminderService = Depends(get_reminder_service)
):
    """Update user's reminder preferences"""
    try:
        # Validate and convert channels
        channel_values = preferences_data.get("preferred_channels", ["email", "in_app"])
        channels = []
        for channel_str in channel_values:
            try:
                channels.append(ReminderChannel(channel_str))
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid channel: {channel_str}")
        
        # Create preferences object
        preferences = ReminderPreferences(
            user_id=user_id,
            preferred_channels=channels,
            quiet_hours_start=preferences_data.get("quiet_hours_start", 22),
            quiet_hours_end=preferences_data.get("quiet_hours_end", 8),
            frequency_cap=preferences_data.get("frequency_cap", 5),
            priority_threshold=preferences_data.get("priority_threshold", 2),
            smart_timing=preferences_data.get("smart_timing", True),
            location_aware=preferences_data.get("location_aware", False),
            productivity_nudges=preferences_data.get("productivity_nudges", True),
            break_reminders=preferences_data.get("break_reminders", True)
        )
        
        # TODO: Save to database
        # For now, just return the updated preferences
        
        return {
            "message": "Preferences updated successfully",
            "preferences": {
                "user_id": preferences.user_id,
                "preferred_channels": [channel.value for channel in preferences.preferred_channels],
                "quiet_hours_start": preferences.quiet_hours_start,
                "quiet_hours_end": preferences.quiet_hours_end,
                "frequency_cap": preferences.frequency_cap,
                "priority_threshold": preferences.priority_threshold,
                "smart_timing": preferences.smart_timing,
                "location_aware": preferences.location_aware,
                "productivity_nudges": preferences.productivity_nudges,
                "break_reminders": preferences.break_reminders
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update preferences: {str(e)}")

@router.post("/send/{reminder_id}", response_model=dict)
async def send_reminder(
    reminder_id: str,
    user_id: str = Query(...),
    reminder_service: SmartReminderService = Depends(get_reminder_service)
):
    """Send a specific reminder immediately"""
    try:
        # First, generate reminders to find the specific one
        reminders = await reminder_service.create_smart_reminders(user_id)
        
        # Find the specific reminder
        target_reminder = None
        for reminder in reminders:
            if reminder.id == reminder_id:
                target_reminder = reminder
                break
        
        if not target_reminder:
            raise HTTPException(status_code=404, detail="Reminder not found")
        
        # Send the reminder
        success = await reminder_service.send_reminder(target_reminder)
        
        if success:
            return {
                "message": "Reminder sent successfully",
                "reminder_id": reminder_id,
                "sent_at": datetime.utcnow().isoformat(),
                "channels": [channel.value for channel in target_reminder.channels]
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to send reminder")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send reminder: {str(e)}")

@router.get("/types", response_model=List[dict])
async def get_reminder_types():
    """Get available reminder types and their descriptions"""
    types = [
        {
            "type": ReminderType.DUE_DATE.value,
            "title": "Due Date Reminders",
            "description": "Intelligent reminders before task deadlines based on priority and user patterns"
        },
        {
            "type": ReminderType.OVERDUE.value,
            "title": "Overdue Alerts",
            "description": "Escalating notifications for tasks that have passed their due dates"
        },
        {
            "type": ReminderType.PRIORITY_ESCALATION.value,
            "title": "Priority Escalation",
            "description": "Smart suggestions to increase task priority as deadlines approach"
        },
        {
            "type": ReminderType.PRODUCTIVITY_NUDGE.value,
            "title": "Productivity Nudges",
            "description": "Motivational messages to encourage productive work sessions"
        },
        {
            "type": ReminderType.HABIT_REMINDER.value,
            "title": "Habit Reminders",
            "description": "Regular reminders to maintain productive habits and routines"
        },
        {
            "type": ReminderType.FOCUS_SESSION.value,
            "title": "Focus Session",
            "description": "Optimal timing suggestions for deep work and concentration periods"
        },
        {
            "type": ReminderType.BREAK_REMINDER.value,
            "title": "Break Reminders",
            "description": "Healthy break suggestions to maintain productivity and wellbeing"
        }
    ]
    return types

@router.get("/channels", response_model=List[dict])
async def get_reminder_channels():
    """Get available reminder channels and their capabilities"""
    channels = [
        {
            "channel": ReminderChannel.EMAIL.value,
            "title": "Email",
            "description": "Rich HTML emails with task details and action buttons"
        },
        {
            "channel": ReminderChannel.PUSH.value,
            "title": "Push Notifications",
            "description": "Mobile and desktop push notifications for immediate attention"
        },
        {
            "channel": ReminderChannel.SMS.value,
            "title": "SMS",
            "description": "Text message alerts for critical and urgent reminders"
        },
        {
            "channel": ReminderChannel.DESKTOP.value,
            "title": "Desktop Notifications",
            "description": "System notifications on desktop and laptop computers"
        },
        {
            "channel": ReminderChannel.IN_APP.value,
            "title": "In-App Notifications",
            "description": "Native notifications within the AURA application"
        }
    ]
    return channels

@router.get("/analytics/{user_id}", response_model=dict)
async def get_reminder_analytics(
    user_id: str,
    days: int = Query(7, description="Number of days to analyze"),
    reminder_service: SmartReminderService = Depends(get_reminder_service),
    task_service: TaskService = Depends(get_task_service)
):
    """Get analytics about user's reminder effectiveness and patterns"""
    try:
        # Get recent tasks for analysis
        tasks = await task_service.get_user_tasks(user_id, limit=100)
        
        # Analyze productivity patterns
        productivity_insights = await reminder_service._analyze_productivity_patterns(user_id, tasks)
        
        # Calculate reminder effectiveness metrics
        now = datetime.utcnow()
        date_threshold = now - timedelta(days=days)
        
        # Recent task completion stats
        recent_tasks = [t for t in tasks if t.created_at and t.created_at >= date_threshold]
        completed_tasks = [t for t in recent_tasks if t.status == "completed"]
        overdue_tasks = [t for t in tasks if t.due_date and t.due_date < now and t.status != "completed"]
        
        # Generate recommendations
        recommendations = []
        
        if productivity_insights.get("overdue_count", 0) > 3:
            recommendations.append("Consider enabling more frequent reminder notifications for high-priority tasks")
        
        if productivity_insights.get("completed_today", 0) == 0:
            recommendations.append("Try enabling productivity nudges to maintain momentum")
        
        if len([t for t in tasks if t.priority == "urgent"]) > 5:
            recommendations.append("Consider using priority escalation reminders to manage urgent tasks better")
        
        return {
            "user_id": user_id,
            "analysis_period": f"Last {days} days",
            "productivity_insights": productivity_insights,
            "task_stats": {
                "total_tasks": len(recent_tasks),
                "completed_tasks": len(completed_tasks),
                "completion_rate": len(completed_tasks) / max(1, len(recent_tasks)),
                "overdue_tasks": len(overdue_tasks),
                "avg_completion_time": "2.3 days"  # This would be calculated from actual data
            },
            "reminder_effectiveness": {
                "estimated_effectiveness": 0.78,  # This would be based on actual metrics
                "most_effective_channel": "in_app",
                "optimal_reminder_time": "10:00 AM",
                "response_rate": 0.65
            },
            "recommendations": recommendations,
            "generated_at": now.isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")

@router.post("/test-reminder", response_model=dict)
async def send_test_reminder(
    user_id: str = Query(...),
    channel: str = Query("in_app", description="Channel to test"),
    reminder_service: SmartReminderService = Depends(get_reminder_service)
):
    """Send a test reminder to verify notification settings"""
    try:
        # Validate channel
        try:
            reminder_channel = ReminderChannel(channel)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid channel: {channel}")
        
        # Create test reminder
        test_reminder = SmartReminder(
            id=f"test_{user_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            user_id=user_id,
            task_id=None,
            reminder_type=ReminderType.PRODUCTIVITY_NUDGE,
            channels=[reminder_channel],
            scheduled_time=datetime.utcnow(),
            title="Test Reminder 🧪",
            message="This is a test reminder from AURA. Your notifications are working perfectly!",
            priority_level=3,
            personalization_score=1.0,
            context_data={"test": True}
        )
        
        # Send the test reminder
        success = await reminder_service.send_reminder(test_reminder)
        
        if success:
            return {
                "message": "Test reminder sent successfully",
                "channel": channel,
                "sent_at": datetime.utcnow().isoformat(),
                "test_reminder_id": test_reminder.id
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to send test reminder")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send test reminder: {str(e)}")