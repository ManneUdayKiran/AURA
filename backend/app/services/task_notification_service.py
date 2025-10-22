"""Task notification service for SMS alerts about high-priority and overdue tasks."""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.task import TaskInDB
from app.services.task_service import TaskService
from app.services.user_profile_service import UserProfileService
from app.services.sms_service import SMSService
from app.database.mongodb import get_database

logger = logging.getLogger(__name__)

class TaskNotificationService:
    """Service for sending SMS notifications about tasks."""
    
    def __init__(self, database: AsyncIOMotorDatabase = None):
        self.database = database or get_database()
        self.task_service = TaskService(self.database)
        self.profile_service = UserProfileService(self.database)
        self.sms_service = SMSService()
        
    async def send_high_priority_notifications(self, user_id: str) -> Dict[str, Any]:
        """Send SMS notifications for high-priority tasks."""
        try:
            # Get user profile to check phone number
            profile = await self.profile_service.get_profile_by_user_id(user_id)
            if not profile or not profile.phone_number:
                logger.warning(f"No phone number found for user {user_id}")
                return {
                    "success": False,
                    "error": "No phone number available",
                    "notifications_sent": 0
                }
            
            # Get high-priority tasks (both "high" and "urgent") that are not completed
            high_priority_query = {
                "user_id": user_id,
                "priority": {"$in": ["high", "urgent"]},  # Include both high and urgent priorities
                "status": {"$nin": ["completed", "cancelled"]}  # Use strings instead of enums
            }
            
            logger.debug(f"Query for high-priority tasks: {high_priority_query}")
            
            cursor = self.database.tasks.find(high_priority_query).sort("due_date", 1)
            high_priority_tasks = []
            async for task_doc in cursor:
                try:
                    # Convert ObjectId to string
                    if task_doc.get("_id"):
                        task_doc["_id"] = str(task_doc["_id"])
                        task_doc["id"] = task_doc["_id"]
                    
                    # Ensure required fields exist
                    task_doc.setdefault("created_at", datetime.utcnow())
                    task_doc.setdefault("updated_at", datetime.utcnow())
                    
                    # Convert date strings to datetime if needed for the model
                    if task_doc.get("due_date") and isinstance(task_doc["due_date"], str):
                        try:
                            task_doc["due_date"] = datetime.strptime(task_doc["due_date"], "%Y-%m-%d")
                        except ValueError:
                            # Keep as string if parsing fails
                            pass
                    
                    logger.debug(f"Processing task: {task_doc.get('title', 'Unknown')} with priority: {task_doc.get('priority')}")
                    high_priority_tasks.append(TaskInDB(**task_doc))
                except Exception as e:
                    logger.error(f"Error processing task document: {e}, doc: {task_doc}")
                    continue
            
            logger.info(f"Found {len(high_priority_tasks)} high-priority tasks for user {user_id}")
            
            notifications_sent = 0
            failed_notifications = []
            
            for task in high_priority_tasks:
                # Create progress tracking message
                message = await self._create_high_priority_message(task)
                
                # Send SMS
                result = await self.sms_service.send_sms(profile.phone_number, message)
                
                if result.get("success"):
                    notifications_sent += 1
                    logger.info(f"Sent high-priority notification for task '{task.title}' to {profile.phone_number}")
                else:
                    failed_notifications.append({
                        "task_id": task.id,
                        "task_title": task.title,
                        "error": result.get("error")
                    })
                    logger.error(f"Failed to send notification for task '{task.title}': {result.get('error')}")
            
            return {
                "success": True,
                "notifications_sent": notifications_sent,
                "total_high_priority_tasks": len(high_priority_tasks),
                "failed_notifications": failed_notifications
            }
            
        except Exception as e:
            logger.error(f"Error sending high-priority notifications for user {user_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "notifications_sent": 0
            }
    
    async def send_overdue_notifications(self, user_id: str) -> Dict[str, Any]:
        """Send SMS notifications for overdue tasks."""
        try:
            # Get user profile to check phone number
            profile = await self.profile_service.get_profile_by_user_id(user_id)
            if not profile or not profile.phone_number:
                logger.warning(f"No phone number found for user {user_id}")
                return {
                    "success": False,
                    "error": "No phone number available",
                    "notifications_sent": 0
                }
            
            # Get overdue tasks
            overdue_tasks = await self.task_service.get_overdue_tasks(user_id)
            
            notifications_sent = 0
            failed_notifications = []
            
            for task in overdue_tasks:
                # Create overdue message
                message = await self._create_overdue_message(task)
                
                # Send SMS
                result = await self.sms_service.send_sms(profile.phone_number, message)
                
                if result.get("success"):
                    notifications_sent += 1
                    logger.info(f"Sent overdue notification for task '{task.title}' to {profile.phone_number}")
                else:
                    failed_notifications.append({
                        "task_id": task.id,
                        "task_title": task.title,
                        "error": result.get("error")
                    })
                    logger.error(f"Failed to send overdue notification for task '{task.title}': {result.get('error')}")
            
            return {
                "success": True,
                "notifications_sent": notifications_sent,
                "total_overdue_tasks": len(overdue_tasks),
                "failed_notifications": failed_notifications
            }
            
        except Exception as e:
            logger.error(f"Error sending overdue notifications for user {user_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "notifications_sent": 0
            }
    
    async def send_task_progress_update(self, user_id: str, task_id: str, progress_message: str) -> Dict[str, Any]:
        """Send SMS notification for task progress update."""
        try:
            # Get user profile to check phone number
            profile = await self.profile_service.get_profile_by_user_id(user_id)
            if not profile or not profile.phone_number:
                return {
                    "success": False,
                    "error": "No phone number available"
                }
            
            # Get task details
            task = await self.task_service.get_task(task_id, user_id)
            if not task:
                return {
                    "success": False,
                    "error": "Task not found"
                }
            
            # Create progress message
            message = f"🎯 AURA Progress Update\\n📝 Task: '{task.title}'\\n{progress_message}"
            
            # Send SMS
            result = await self.sms_service.send_sms(profile.phone_number, message)
            
            return result
            
        except Exception as e:
            logger.error(f"Error sending progress update for task {task_id}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_high_priority_message(self, task: TaskInDB) -> str:
        """Create SMS message for high-priority task."""
        priority_icon = "🚨" if task.priority == "urgent" else "⚡"
        priority_text = task.priority.upper()
        message = f"{priority_icon} {priority_text} PRIORITY TASK\\n"
        message += f"📝 '{task.title}'\\n"
        
        if task.due_date:
            # Handle both string and datetime formats
            if isinstance(task.due_date, str):
                due_str = task.due_date
                message += f"⏰ Due: {due_str}\\n"
            else:
                due_str = task.due_date.strftime("%Y-%m-%d %H:%M")
                time_left = task.due_date - datetime.utcnow()
                
                if time_left.days > 0:
                    message += f"⏰ Due: {due_str} ({time_left.days} days left)\\n"
                elif time_left.seconds > 3600:
                    hours_left = time_left.seconds // 3600
                    message += f"⏰ Due: {due_str} ({hours_left} hours left)\\n"
                else:
                    message += f"⏰ Due: {due_str} (URGENT!)\\n"
        else:
            message += "⏰ No due date set\\n"
        
        # Handle both string and enum status formats
        status_text = task.status
        if hasattr(task.status, 'value'):
            status_text = task.status.value.title()
        else:
            status_text = str(task.status).replace('_', ' ').title()
        
        message += f"📊 Status: {status_text}\\n"
        message += "🎯 This is a high-priority task. Stay focused and get it done!"
        
        return message
    
    async def _create_overdue_message(self, task: TaskInDB) -> str:
        """Create SMS message for overdue task."""
        message = "⚠️ OVERDUE TASK ALERT\\n"
        message += f"📝 '{task.title}'\\n"
        
        if task.due_date:
            # Handle both string and datetime formats
            if isinstance(task.due_date, str):
                due_str = task.due_date
                message += f"⏰ Was due: {due_str}\\n"
            else:
                due_str = task.due_date.strftime("%Y-%m-%d %H:%M")
                overdue_time = datetime.utcnow() - task.due_date
                
                if overdue_time.days > 0:
                    message += f"⏰ Was due: {due_str} ({overdue_time.days} days ago)\\n"
                else:
                    hours_overdue = overdue_time.seconds // 3600
                    message += f"⏰ Was due: {due_str} ({hours_overdue} hours ago)\\n"
        
        # Handle both string and enum status formats
        status_text = task.status
        if hasattr(task.status, 'value'):
            status_text = task.status.value.title()
        else:
            status_text = str(task.status).replace('_', ' ').title()
            
        message += f"📊 Status: {status_text}\\n"
        message += "🔥 Don't let this slip further! Complete it now to stay on track."
        
        return message
    
    async def check_and_send_daily_notifications(self, user_id: str) -> Dict[str, Any]:
        """Check and send daily notifications for high-priority and overdue tasks."""
        try:
            results = {
                "high_priority": await self.send_high_priority_notifications(user_id),
                "overdue": await self.send_overdue_notifications(user_id)
            }
            
            total_sent = results["high_priority"].get("notifications_sent", 0) + results["overdue"].get("notifications_sent", 0)
            
            return {
                "success": True,
                "total_notifications_sent": total_sent,
                "high_priority_results": results["high_priority"],
                "overdue_results": results["overdue"]
            }
            
        except Exception as e:
            logger.error(f"Error in daily notifications check for user {user_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "total_notifications_sent": 0
            }


# Dependency function
def get_task_notification_service() -> TaskNotificationService:
    """Get task notification service instance."""
    return TaskNotificationService()