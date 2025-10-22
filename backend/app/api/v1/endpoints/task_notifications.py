"""API endpoints for task SMS notifications."""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime
import logging

from app.models.user import UserInDB
from app.api.auth import get_current_user
from app.services.task_notification_service import get_task_notification_service, TaskNotificationService

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/send-high-priority-notifications")
async def send_high_priority_notifications(
    current_user: UserInDB = Depends(get_current_user),
    notification_service: TaskNotificationService = Depends(get_task_notification_service)
):
    """Send SMS notifications for all high-priority tasks."""
    try:
        result = await notification_service.send_high_priority_notifications(current_user.id)
        
        if result["success"]:
            return {
                "message": "High-priority notifications processed",
                "notifications_sent": result["notifications_sent"],
                "total_tasks": result["total_high_priority_tasks"],
                "failed_notifications": result.get("failed_notifications", [])
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send notifications: {result.get('error', 'Unknown error')}"
            )
            
    except Exception as e:
        logger.error(f"Error in high-priority notifications endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-overdue-notifications")
async def send_overdue_notifications(
    current_user: UserInDB = Depends(get_current_user),
    notification_service: TaskNotificationService = Depends(get_task_notification_service)
):
    """Send SMS notifications for all overdue tasks."""
    try:
        result = await notification_service.send_overdue_notifications(current_user.id)
        
        if result["success"]:
            return {
                "message": "Overdue notifications processed",
                "notifications_sent": result["notifications_sent"],
                "total_tasks": result["total_overdue_tasks"],
                "failed_notifications": result.get("failed_notifications", [])
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send notifications: {result.get('error', 'Unknown error')}"
            )
            
    except Exception as e:
        logger.error(f"Error in overdue notifications endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-daily-notifications")
async def send_daily_notifications(
    background_tasks: BackgroundTasks,
    current_user: UserInDB = Depends(get_current_user),
    notification_service: TaskNotificationService = Depends(get_task_notification_service)
):
    """Send daily SMS notifications for both high-priority and overdue tasks."""
    try:
        result = await notification_service.check_and_send_daily_notifications(current_user.id)
        
        if result["success"]:
            return {
                "message": "Daily notifications processed",
                "total_notifications_sent": result["total_notifications_sent"],
                "high_priority_results": result["high_priority_results"],
                "overdue_results": result["overdue_results"]
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send daily notifications: {result.get('error', 'Unknown error')}"
            )
            
    except Exception as e:
        logger.error(f"Error in daily notifications endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-task-progress/{task_id}")
async def send_task_progress_notification(
    task_id: str,
    progress_message: str,
    current_user: UserInDB = Depends(get_current_user),
    notification_service: TaskNotificationService = Depends(get_task_notification_service)
):
    """Send SMS notification for task progress update."""
    try:
        result = await notification_service.send_task_progress_update(
            current_user.id, 
            task_id, 
            progress_message
        )
        
        if result.get("success"):
            return {
                "message": "Progress notification sent",
                "message_sid": result.get("message_sid"),
                "status": result.get("status")
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to send progress notification: {result.get('error', 'Unknown error')}"
            )
            
    except Exception as e:
        logger.error(f"Error sending progress notification for task {task_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/notification-status")
async def get_notification_status(
    current_user: UserInDB = Depends(get_current_user),
    notification_service: TaskNotificationService = Depends(get_task_notification_service)
):
    """Get the status of SMS notifications for the current user."""
    try:
        logger.debug(f"Getting notification status for user: {current_user.id}")
        
        # Get user profile to check if phone number is available
        profile = await notification_service.profile_service.get_profile_by_user_id(current_user.id)
        
        # Get count of high-priority and overdue tasks (including both "high" and "urgent")
        high_priority_query = {
            "user_id": current_user.id,
            "priority": {"$in": ["high", "urgent"]},  # Include both high and urgent priorities
            "status": {"$nin": ["completed", "cancelled"]}
        }
        logger.debug(f"High priority query: {high_priority_query}")
        
        high_priority_tasks = await notification_service.database.tasks.count_documents(high_priority_query)
        logger.debug(f"High priority tasks count: {high_priority_tasks}")
        
        # Also get sample tasks to debug
        sample_tasks = []
        async for task in notification_service.database.tasks.find({"user_id": current_user.id}).limit(5):
            sample_tasks.append({
                "title": task.get("title", "No title"),
                "priority": task.get("priority", "No priority"),
                "status": task.get("status", "No status")
            })
        logger.debug(f"Sample tasks for user {current_user.id}: {sample_tasks}")
        
        overdue_tasks_cursor = notification_service.database.tasks.find({
            "user_id": current_user.id,
            "status": {"$ne": "completed"},
            "due_date": {"$exists": True, "$ne": "", "$lt": datetime.utcnow().strftime('%Y-%m-%d')}  # Use snake_case to match frontend
        })
        overdue_tasks = await overdue_tasks_cursor.to_list(length=None)
        
        logger.debug(f"Found {high_priority_tasks} high-priority tasks and {len(overdue_tasks)} overdue tasks for user {current_user.id}")
        
        return {
            "phone_number_configured": bool(profile and profile.phone_number),
            "phone_number": profile.phone_number if profile else None,
            "sms_service_configured": notification_service.sms_service.is_configured(),
            "high_priority_tasks_count": high_priority_tasks,
            "overdue_tasks_count": len(overdue_tasks),
            "notifications_enabled": bool(profile and profile.phone_number and notification_service.sms_service.is_configured())
        }
        
    except Exception as e:
        logger.error(f"Error getting notification status: {e}")
        raise HTTPException(status_code=500, detail=str(e))