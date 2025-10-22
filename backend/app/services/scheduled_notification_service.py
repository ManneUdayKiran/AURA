"""Scheduled job service for automatic task notifications."""
import logging
import asyncio
from datetime import datetime, time
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.mongodb import get_database
from app.services.task_notification_service import TaskNotificationService

logger = logging.getLogger(__name__)

class ScheduledNotificationService:
    """Service for handling scheduled SMS notifications for tasks."""
    
    def __init__(self, database: AsyncIOMotorDatabase = None):
        self.database = database or get_database()
        self.notification_service = TaskNotificationService(self.database)
        self.is_running = False
    
    async def start_scheduler(self):
        """Start the background scheduler for notifications."""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        self.is_running = True
        logger.info("Starting scheduled notification service")
        
        # Run in background
        asyncio.create_task(self._run_scheduler())
    
    async def stop_scheduler(self):
        """Stop the background scheduler."""
        self.is_running = False
        logger.info("Stopping scheduled notification service")
    
    async def _run_scheduler(self):
        """Main scheduler loop."""
        while self.is_running:
            try:
                # Check if it's time to send daily notifications (e.g., 9 AM)
                current_time = datetime.now().time()
                target_time = time(9, 0)  # 9:00 AM
                
                # Check every hour and send notifications at 9 AM
                if (current_time.hour == target_time.hour and 
                    current_time.minute < 10):  # 10-minute window
                    
                    await self.send_daily_notifications_to_all_users()
                
                # Also check every 4 hours for overdue tasks
                if current_time.hour % 4 == 0 and current_time.minute < 10:
                    await self.send_overdue_notifications_to_all_users()
                
                # Sleep for 10 minutes before next check
                await asyncio.sleep(600)  # 10 minutes
                
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                await asyncio.sleep(600)  # Continue after error
    
    async def send_daily_notifications_to_all_users(self):
        """Send daily notifications to all users with phone numbers."""
        try:
            logger.info("Starting daily notifications for all users")
            
            # Get all users who have phone numbers in their profiles
            users_with_phones = await self.database.user_profiles.find({
                "phone_number": {"$exists": True, "$ne": None, "$not": {"$eq": ""}}
            }).to_list(length=None)
            
            total_users = len(users_with_phones)
            successful_notifications = 0
            
            for user_profile in users_with_phones:
                try:
                    user_id = user_profile.get("user_id")
                    if not user_id:
                        continue
                    
                    # Send daily notifications for this user
                    result = await self.notification_service.check_and_send_daily_notifications(user_id)
                    
                    if result.get("success"):
                        successful_notifications += 1
                        notifications_sent = result.get("total_notifications_sent", 0)
                        if notifications_sent > 0:
                            logger.info(f"Sent {notifications_sent} daily notifications to user {user_id}")
                    
                except Exception as e:
                    logger.error(f"Error sending daily notifications to user {user_profile.get('user_id')}: {e}")
            
            logger.info(f"Daily notifications completed: {successful_notifications}/{total_users} users processed")
            
        except Exception as e:
            logger.error(f"Error in daily notifications batch job: {e}")
    
    async def send_overdue_notifications_to_all_users(self):
        """Send overdue task notifications to all users."""
        try:
            logger.info("Starting overdue notifications check for all users")
            
            # Get all users who have overdue tasks
            overdue_pipeline = [
                {
                    "$match": {
                        "status": {"$nin": ["completed", "cancelled"]},
                        "due_date": {"$lt": datetime.utcnow()}
                    }
                },
                {
                    "$group": {
                        "_id": "$user_id",
                        "overdue_count": {"$sum": 1}
                    }
                }
            ]
            
            users_with_overdue = await self.database.tasks.aggregate(overdue_pipeline).to_list(length=None)
            
            successful_notifications = 0
            
            for user_data in users_with_overdue:
                try:
                    user_id = user_data.get("_id")
                    overdue_count = user_data.get("overdue_count", 0)
                    
                    if overdue_count > 0:
                        # Check if user has phone number
                        user_profile = await self.database.user_profiles.find_one({"user_id": user_id})
                        
                        if user_profile and user_profile.get("phone_number"):
                            result = await self.notification_service.send_overdue_notifications(user_id)
                            
                            if result.get("success"):
                                successful_notifications += 1
                                notifications_sent = result.get("notifications_sent", 0)
                                if notifications_sent > 0:
                                    logger.info(f"Sent {notifications_sent} overdue notifications to user {user_id}")
                    
                except Exception as e:
                    logger.error(f"Error sending overdue notifications to user {user_data.get('_id')}: {e}")
            
            logger.info(f"Overdue notifications completed: {successful_notifications} users processed")
            
        except Exception as e:
            logger.error(f"Error in overdue notifications batch job: {e}")
    
    async def send_urgent_high_priority_notifications(self):
        """Send urgent notifications for high-priority tasks due soon."""
        try:
            logger.info("Starting urgent high-priority notifications")
            
            # Get high-priority tasks due within next 2 hours
            urgent_deadline = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
            urgent_deadline = urgent_deadline.replace(hour=urgent_deadline.hour + 2)
            
            urgent_pipeline = [
                {
                    "$match": {
                        "priority": "high",
                        "status": {"$nin": ["completed", "cancelled"]},
                        "due_date": {
                            "$gte": datetime.utcnow(),
                            "$lte": urgent_deadline
                        }
                    }
                },
                {
                    "$group": {
                        "_id": "$user_id",
                        "urgent_count": {"$sum": 1}
                    }
                }
            ]
            
            users_with_urgent = await self.database.tasks.aggregate(urgent_pipeline).to_list(length=None)
            
            successful_notifications = 0
            
            for user_data in users_with_urgent:
                try:
                    user_id = user_data.get("_id")
                    urgent_count = user_data.get("urgent_count", 0)
                    
                    if urgent_count > 0:
                        # Check if user has phone number
                        user_profile = await self.database.user_profiles.find_one({"user_id": user_id})
                        
                        if user_profile and user_profile.get("phone_number"):
                            result = await self.notification_service.send_high_priority_notifications(user_id)
                            
                            if result.get("success"):
                                successful_notifications += 1
                                notifications_sent = result.get("notifications_sent", 0)
                                if notifications_sent > 0:
                                    logger.info(f"Sent {notifications_sent} urgent notifications to user {user_id}")
                    
                except Exception as e:
                    logger.error(f"Error sending urgent notifications to user {user_data.get('_id')}: {e}")
            
            logger.info(f"Urgent notifications completed: {successful_notifications} users processed")
            
        except Exception as e:
            logger.error(f"Error in urgent notifications batch job: {e}")


# Global instance
scheduled_notification_service = ScheduledNotificationService()

def get_scheduled_notification_service() -> ScheduledNotificationService:
    """Get the scheduled notification service instance."""
    return scheduled_notification_service