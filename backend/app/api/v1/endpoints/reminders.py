"""
Reminders API endpoints with SMS functionality
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
import logging

from app.models.user import UserInDB
from app.api.auth import get_current_user
from app.services.sms_service import get_sms_service, SMSService
from app.services.email_service import get_email_service, EmailService

logger = logging.getLogger(__name__)
router = APIRouter()

class ReminderPreferences(BaseModel):
    user_id: str
    email_enabled: bool = True
    push_enabled: bool = True
    sms_enabled: bool = False
    phone_number: str = ""  # User's phone number for SMS
    default_lead_time: int = 15  # minutes
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "08:00"
    weekend_reminders: bool = True

class Reminder(BaseModel):
    id: str
    title: str
    description: str
    reminder_time: datetime
    type: str
    status: str
    channels: List[str]

class ReminderType(BaseModel):
    id: str
    name: str
    description: str
    default_lead_times: List[int]
    icon: str

class ReminderChannel(BaseModel):
    id: str
    name: str
    description: str
    enabled: bool

class SMSRequest(BaseModel):
    phone_number: Optional[str] = None
    message: str
    reminder_type: str = "custom"

class SMSTestRequest(BaseModel):
    phone_number: Optional[str] = None

# Mock data storage
user_preferences = {}
active_reminders = {}

@router.get("/preferences/{user_id}")
async def get_reminder_preferences(user_id: str):
    """Get user's reminder preferences"""
    try:
        if user_id not in user_preferences:
            # Return default preferences
            default_prefs = ReminderPreferences(
                user_id=user_id,
                email_enabled=True,
                push_enabled=True,
                sms_enabled=False,
                default_lead_time=15,
                quiet_hours_start="22:00",
                quiet_hours_end="08:00",
                weekend_reminders=True
            )
            user_preferences[user_id] = default_prefs
            return default_prefs
        
        return user_preferences[user_id]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting preferences: {str(e)}")

@router.put("/preferences/{user_id}")
async def update_reminder_preferences(user_id: str, preferences: ReminderPreferences):
    """Update user's reminder preferences"""
    try:
        preferences.user_id = user_id
        user_preferences[user_id] = preferences
        return {"message": "Preferences updated successfully", "preferences": preferences}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating preferences: {str(e)}")

@router.get("/generate")
async def generate_smart_reminders(user_id: str):
    """Generate AI-suggested reminders based on user patterns"""
    try:
        # Mock smart reminders based on common patterns
        smart_reminders = [
            {
                "id": str(uuid.uuid4()),
                "title": "Weekly Planning Session",
                "description": "Review and plan tasks for the upcoming week",
                "suggested_time": (datetime.now() + timedelta(days=1)).replace(hour=9, minute=0),
                "type": "planning",
                "confidence": 0.85,
                "reasoning": "Based on your productivity patterns, Monday mornings work best for planning"
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Lunch Break Reminder",
                "description": "Take a break and have lunch to maintain energy",
                "suggested_time": datetime.now().replace(hour=12, minute=30),
                "type": "wellness",
                "confidence": 0.92,
                "reasoning": "You tend to skip lunch when focused on work, affecting afternoon productivity"
            },
            {
                "id": str(uuid.uuid4()),
                "title": "End of Day Review",
                "description": "Review completed tasks and plan for tomorrow",
                "suggested_time": datetime.now().replace(hour=17, minute=0),
                "type": "reflection",
                "confidence": 0.78,
                "reasoning": "Daily reviews help maintain momentum and reduce next-day startup time"
            }
        ]
        
        return {
            "suggestions": smart_reminders,
            "total": len(smart_reminders),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating reminders: {str(e)}")

@router.get("/analytics/{user_id}")
async def get_reminder_analytics(
    user_id: str,
    days: int = Query(default=7, ge=1, le=90)
):
    """Get reminder effectiveness analytics"""
    try:
        # Mock analytics data matching frontend interface
        return {
            "user_id": user_id,
            "analysis_period": f"{days} days",
            "productivity_insights": {
                "total_reminders": 45,
                "acknowledged_reminders": 38,
                "missed_reminders": 7,
                "average_response_time": 3.2
            },
            "task_stats": {
                "total_tasks": 32,
                "completed_tasks": 28,
                "completion_rate": 0.875,
                "overdue_tasks": 4,
                "avg_completion_time": "2.5 hours"
            },
            "reminder_effectiveness": {
                "estimated_effectiveness": 0.844,  # 84.4%
                "most_effective_channel": "push",
                "optimal_reminder_time": "09:00",
                "response_rate": 0.844
            },
            "recommendations": [
                "Consider reducing weekend reminders based on low engagement",
                "Push notifications show highest effectiveness", 
                "Morning reminders (9 AM) have best response rates"
            ],
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting analytics: {str(e)}")

@router.get("/types")
async def get_reminder_types():
    """Get available reminder types"""
    try:
        reminder_types = [
            ReminderType(
                id="task",
                name="Task Reminder",
                description="Reminders for specific tasks and deadlines",
                default_lead_times=[5, 15, 30, 60],
                icon="📋"
            ),
            ReminderType(
                id="meeting",
                name="Meeting Reminder", 
                description="Reminders for meetings and appointments",
                default_lead_times=[5, 10, 15, 30],
                icon="📅"
            ),
            ReminderType(
                id="wellness",
                name="Wellness Reminder",
                description="Reminders for breaks, meals, and health",
                default_lead_times=[0, 5, 10],
                icon="🌱"
            ),
            ReminderType(
                id="deadline",
                name="Deadline Reminder",
                description="Important project and assignment deadlines",
                default_lead_times=[60, 180, 360, 1440],  # up to 24 hours
                icon="⚠️"
            ),
            ReminderType(
                id="habit",
                name="Habit Reminder",
                description="Daily habit and routine reminders",
                default_lead_times=[0, 5],
                icon="🔄"
            ),
            ReminderType(
                id="follow_up",
                name="Follow-up Reminder",
                description="Reminders to follow up on pending items",
                default_lead_times=[60, 240, 1440],
                icon="📞"
            )
        ]
        
        return {"types": reminder_types}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting reminder types: {str(e)}")

@router.get("/channels")
async def get_reminder_channels():
    """Get available reminder delivery channels"""
    try:
        channels = [
            ReminderChannel(
                id="push",
                name="Push Notification",
                description="Browser and mobile push notifications",
                enabled=True
            ),
            ReminderChannel(
                id="email",
                name="Email",
                description="Email notifications",
                enabled=True
            ),
            ReminderChannel(
                id="sms",
                name="SMS",
                description="Text message notifications",
                enabled=False
            ),
            ReminderChannel(
                id="in_app",
                name="In-App",
                description="Notifications within the application",
                enabled=True
            ),
            ReminderChannel(
                id="desktop",
                name="Desktop",
                description="Desktop notifications (when app is open)",
                enabled=True
            )
        ]
        
        return {"channels": channels}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting channels: {str(e)}")

@router.post("/")
async def create_reminder(reminder_data: Dict[str, Any]):
    """Create a new reminder"""
    try:
        reminder_id = str(uuid.uuid4())
        
        reminder = Reminder(
            id=reminder_id,
            title=reminder_data.get("title", "New Reminder"),
            description=reminder_data.get("description", ""),
            reminder_time=datetime.fromisoformat(reminder_data["reminder_time"]),
            type=reminder_data.get("type", "task"),
            status="active",
            channels=reminder_data.get("channels", ["push"])
        )
        
        active_reminders[reminder_id] = reminder
        
        return {
            "message": "Reminder created successfully",
            "reminder": reminder,
            "id": reminder_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating reminder: {str(e)}")

@router.get("/active/{user_id}")
async def get_active_reminders(user_id: str):
    """Get active reminders for user"""
    try:
        # Filter reminders for user (in real implementation, filter by user_id)
        user_reminders = list(active_reminders.values())
        
        return {
            "reminders": user_reminders,
            "total": len(user_reminders)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting reminders: {str(e)}")

@router.post("/{reminder_id}/acknowledge")
async def acknowledge_reminder(reminder_id: str):
    """Acknowledge a reminder"""
    try:
        if reminder_id not in active_reminders:
            raise HTTPException(status_code=404, detail="Reminder not found")
        
        active_reminders[reminder_id].status = "acknowledged"
        
        return {
            "message": "Reminder acknowledged",
            "acknowledged_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error acknowledging reminder: {str(e)}")

@router.delete("/{reminder_id}")
async def delete_reminder(reminder_id: str):
    """Delete a reminder"""
    try:
        if reminder_id not in active_reminders:
            raise HTTPException(status_code=404, detail="Reminder not found")
        
        del active_reminders[reminder_id]
        
        return {"message": "Reminder deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting reminder: {str(e)}")

# SMS Reminder Endpoints
@router.post("/sms/test")
async def test_sms(
    request: SMSTestRequest,
    current_user: UserInDB = Depends(get_current_user),
    sms_service: SMSService = Depends(get_sms_service)
):
    """Test SMS functionality by sending a test message"""
    try:
        if not sms_service.is_configured():
            raise HTTPException(
                status_code=503,
                detail="SMS service is not configured. Please check Twilio credentials."
            )
        
        # Use provided phone number or default test number from environment
        import os
        phone_number = request.phone_number or os.getenv("TEST_PHONE_NUMBER")
        
        if not phone_number:
            raise HTTPException(
                status_code=400,
                detail="No phone number provided and no test phone number configured in environment"
            )
        
        test_message = f"📱 Hello from AURA! This is a test SMS for {current_user.full_name or current_user.email}. SMS reminders are working! 🎉"
        
        result = await sms_service.send_sms(phone_number, test_message)
        
        if result["success"]:
            return {
                "success": True,
                "message": "Test SMS sent successfully!",
                "phone_number": result["to"],
                "message_sid": result["message_sid"]
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send SMS: {result['error']}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in test SMS: {e}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@router.post("/sms/send")
async def send_sms_reminder(
    request: SMSRequest,
    current_user: UserInDB = Depends(get_current_user),
    sms_service: SMSService = Depends(get_sms_service)
):
    """Send a custom SMS reminder"""
    try:
        if not sms_service.is_configured():
            raise HTTPException(
                status_code=503,
                detail="SMS service is not configured. Please check Twilio credentials."
            )
        
        # Use provided phone number or default test number from environment
        import os
        phone_number = request.phone_number or os.getenv("TEST_PHONE_NUMBER")
        
        if not phone_number:
            raise HTTPException(
                status_code=400,
                detail="No phone number provided and no test phone number configured in environment"
            )
        
        # Send SMS based on reminder type
        if request.reminder_type == "task":
            result = await sms_service.send_task_reminder(
                phone_number, 
                request.message, 
                "now"
            )
        elif request.reminder_type == "meeting":
            result = await sms_service.send_meeting_reminder(
                phone_number, 
                request.message, 
                "now"
            )
        elif request.reminder_type == "wellness":
            result = await sms_service.send_wellness_reminder(
                phone_number, 
                "break"
            )
        else:
            result = await sms_service.send_custom_reminder(
                phone_number,
                "Custom Reminder",
                request.message
            )
        
        if result["success"]:
            return {
                "success": True,
                "message": "SMS reminder sent successfully!",
                "phone_number": result["to"],
                "message_sid": result["message_sid"],
                "type": request.reminder_type
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send SMS: {result['error']}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending SMS reminder: {e}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@router.post("/sms/task-reminder")
async def send_task_sms_reminder(
    task_title: str,
    phone_number: str,
    due_time: str = "soon",
    current_user: UserInDB = Depends(get_current_user),
    sms_service: SMSService = Depends(get_sms_service)
):
    """Send SMS reminder for a specific task"""
    try:
        if not sms_service.is_configured():
            raise HTTPException(
                status_code=503,
                detail="SMS service is not configured"
            )
        
        result = await sms_service.send_task_reminder(phone_number, task_title, due_time)
        
        if result["success"]:
            return {
                "success": True,
                "message": f"Task reminder sent to {phone_number}",
                "message_sid": result["message_sid"]
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send task reminder: {result['error']}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending task SMS reminder: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sms/status/{message_sid}")
async def get_sms_status(
    message_sid: str,
    current_user: UserInDB = Depends(get_current_user),
    sms_service: SMSService = Depends(get_sms_service)
):
    """Get the delivery status of an SMS message"""
    try:
        if not sms_service.is_configured():
            raise HTTPException(
                status_code=503,
                detail="SMS service is not configured"
            )
        
        status = await sms_service.get_message_status(message_sid)
        
        if "error" in status:
            raise HTTPException(
                status_code=400,
                detail=f"Error getting message status: {status['error']}"
            )
        
        return {
            "message_sid": status["sid"],
            "status": status["status"],
            "to": status["to"],
            "date_sent": status["date_sent"],
            "error_message": status.get("error_message")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting SMS status: {e}")
        raise HTTPException(status_code=500, detail=str(e))