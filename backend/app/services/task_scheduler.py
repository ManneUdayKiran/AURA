"""Background task scheduler for automated notifications and task management."""
import asyncio
import logging
from datetime import datetime, timedelta

from app.models.task import TaskStatus

logger = logging.getLogger(__name__)

class TaskScheduler:
    """Background scheduler for task-related automation."""
    
    def __init__(self):
        self.database = None
        self.task_service = None
        self.email_service = None
        self.user_service = None
        self.running = False
        
    async def start(self):
        """Start the background scheduler."""
        if self.running:
            return
        
        # Initialize services when starting
        from app.database.mongodb import get_database
        from app.services.task_service import TaskService
        from app.services.email_service import EmailService
        from app.services.user_service import UserService
        
        self.database = get_database()
        if self.database is None:
            logger.error("Database not available, scheduler cannot start")
            return
            
        self.task_service = TaskService(self.database)
        self.email_service = EmailService()
        self.user_service = UserService(self.database)
        
        self.running = True
        logger.info("Task scheduler started")
        
        # Start background tasks
        asyncio.create_task(self._daily_summary_job())
        asyncio.create_task(self._overdue_reminder_job())
        asyncio.create_task(self._productivity_insights_job())
        
    async def stop(self):
        """Stop the background scheduler."""
        self.running = False
        logger.info("Task scheduler stopped")
    
    async def _daily_summary_job(self):
        """Send daily summary emails to users."""
        while self.running:
            try:
                # Calculate time until next 8:00 AM
                now = datetime.utcnow()
                target_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
                
                # If it's already past 8:00 AM today, schedule for tomorrow
                if now >= target_time:
                    target_time += timedelta(days=1)
                
                sleep_seconds = (target_time - now).total_seconds()
                await asyncio.sleep(sleep_seconds)
                
                logger.info("Running daily summaries")
                await self._send_daily_summaries()
                
            except Exception as e:
                logger.error(f"Error in daily summary job: {e}")
                # Sleep for an hour before retrying
                await asyncio.sleep(3600)
    
    async def _overdue_reminder_job(self):
        """Send reminders for overdue tasks."""
        while self.running:
            try:
                # Check for overdue tasks every 6 hours
                await asyncio.sleep(21600)  # 6 hours = 21600 seconds
                logger.info("Running overdue reminders")
                await self._send_overdue_reminders()
                
            except Exception as e:
                logger.error(f"Error in overdue reminder job: {e}")
                await asyncio.sleep(3600)  # Retry in 1 hour
    
    async def _productivity_insights_job(self):
        """Send weekly productivity insights."""
        while self.running:
            try:
                # Run weekly on Sundays at 6:00 PM
                now = datetime.utcnow()
                days_until_sunday = (6 - now.weekday()) % 7
                target_time = (now + timedelta(days=days_until_sunday)).replace(
                    hour=18, minute=0, second=0, microsecond=0
                )
                
                # If it's already past Sunday 6 PM, schedule for next Sunday
                if now > target_time:
                    target_time += timedelta(weeks=1)
                
                sleep_seconds = (target_time - now).total_seconds()
                await asyncio.sleep(sleep_seconds)
                
                # Send weekly insights
                await self._send_weekly_insights()
                
            except Exception as e:
                logger.error(f"Error in productivity insights job: {e}")
                await asyncio.sleep(3600)
    
    async def _send_daily_summaries(self):
        """Send daily summary emails to all users."""
        if not self.user_service or not self.task_service or not self.email_service:
            logger.warning("Services not initialized, skipping daily summaries")
            return
            
        try:
            # Get all active users (simplified - in real scenario, would filter by preferences)
            users = await self.user_service.get_users(limit=1000, is_active=True)
            
            for user in users:
                try:
                    # Get user's task statistics
                    stats = await self.task_service.get_task_statistics(user.id)
                    upcoming_tasks = await self.task_service.get_upcoming_tasks(user.id, days=1)
                    overdue_tasks = await self.task_service.get_overdue_tasks(user.id)
                    
                    # Calculate today's completed tasks
                    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
                    completed_today = await self.task_service.get_tasks_by_status(user.id, TaskStatus.COMPLETED)
                    
                    enhanced_stats = {
                        **stats,
                        "completed_today": len([t for t in completed_today if t.completed_at and t.completed_at >= today_start]),
                        "active_tasks": len(await self.task_service.get_active_tasks(user.id))
                    }
                    
                    # Only send if user has tasks or activity
                    if enhanced_stats["total_tasks"] > 0:
                        await self.email_service.send_daily_summary(
                            user=user,
                            stats=enhanced_stats,
                            upcoming_tasks=upcoming_tasks,
                            overdue_tasks=overdue_tasks
                        )
                        
                        logger.info(f"Daily summary sent to {user.email}")
                        
                except Exception as e:
                    logger.error(f"Error sending daily summary to {user.email}: {e}")
                    
        except Exception as e:
            logger.error(f"Error in _send_daily_summaries: {e}")
    
    async def _send_overdue_reminders(self):
        """Send reminders for overdue tasks."""
        if not self.user_service or not self.task_service or not self.email_service:
            logger.warning("Services not initialized, skipping overdue reminders")
            return
            
        try:
            # Get all active users
            users = await self.user_service.get_users(limit=1000, is_active=True)
            
            for user in users:
                try:
                    overdue_tasks = await self.task_service.get_overdue_tasks(user.id)
                    
                    if overdue_tasks:
                        await self.email_service.send_overdue_reminder(user, overdue_tasks)
                        logger.info(f"Overdue reminder sent to {user.email} for {len(overdue_tasks)} tasks")
                        
                except Exception as e:
                    logger.error(f"Error sending overdue reminder to {user.email}: {e}")
                    
        except Exception as e:
            logger.error(f"Error in _send_overdue_reminders: {e}")
    
    async def _send_weekly_insights(self):
        """Send weekly productivity insights."""
        if not self.user_service or not self.task_service or not self.email_service:
            logger.warning("Services not initialized, skipping weekly insights")
            return
            
        try:
            # Get all active users
            users = await self.user_service.get_users(limit=1000, is_active=True)
            
            for user in users:
                try:
                    # Get user's tasks for the week
                    week_start = datetime.utcnow() - timedelta(days=7)
                    all_tasks = await self.task_service.get_user_tasks(user.id, limit=100)
                    week_tasks = [t for t in all_tasks if t.created_at >= week_start]
                    
                    if len(week_tasks) >= 3:  # Only send if user has reasonable activity
                        # Generate productivity insights using AI
                        from app.services.ai_task_service import AITaskService
                        from app.services.ai_service import ai_service
                        
                        ai_task_service = AITaskService(ai_service, self.task_service)
                        insights = await ai_task_service.analyze_task_patterns(user.id)
                        
                        # Create weekly summary (simplified email template)
                        await self.email_service.send_task_reminder(
                            user=user,
                            tasks=week_tasks[:5],  # Top 5 tasks
                            message=f"📊 Weekly Productivity Insights\\n\\nProductivity Score: {insights.get('productivity_score', 'N/A')}\\n\\nRecommendations: {', '.join(insights.get('recommendations', [])[:3])}"
                        )
                        
                        logger.info(f"Weekly insights sent to {user.email}")
                        
                except Exception as e:
                    logger.error(f"Error sending weekly insights to {user.email}: {e}")
                    
        except Exception as e:
            logger.error(f"Error in _send_weekly_insights: {e}")
    
    async def send_task_completion_notification(self, user_id: str, task_id: str):
        """Send immediate notification when a task is completed."""
        if not self.user_service or not self.task_service or not self.email_service:
            logger.warning("Services not initialized, cannot send completion notification")
            return
            
        try:
            user = await self.user_service.get_user_by_id(user_id)
            task = await self.task_service.get_task_by_id(task_id, user_id)
            
            if user and task and task.status == TaskStatus.COMPLETED:
                await self.email_service.send_task_completion_notification(user, task)
                logger.info(f"Task completion notification sent to {user.email}")
                
        except Exception as e:
            logger.error(f"Error sending task completion notification: {e}")
    
    async def send_smart_reminder(self, user_id: str):
        """Send smart AI-generated reminder based on user's patterns."""
        if not self.user_service or not self.task_service or not self.email_service:
            logger.warning("Services not initialized, cannot send smart reminder")
            return
            
        try:
            user = await self.user_service.get_user_by_id(user_id)
            if not user:
                return
            
            # Get high priority and overdue tasks
            high_priority_tasks = await self.task_service.get_tasks_by_priority(user_id, "high")
            overdue_tasks = await self.task_service.get_overdue_tasks(user_id)
            pending_tasks = await self.task_service.get_tasks_by_status(user_id, TaskStatus.PENDING)
            
            # Combine and prioritize tasks for reminder
            reminder_tasks = []
            
            # Add overdue tasks (highest priority)
            reminder_tasks.extend(overdue_tasks[:3])
            
            # Add high priority tasks
            for task in high_priority_tasks:
                if task not in reminder_tasks and len(reminder_tasks) < 5:
                    reminder_tasks.append(task)
            
            # Add pending tasks if needed
            for task in pending_tasks:
                if task not in reminder_tasks and len(reminder_tasks) < 5:
                    reminder_tasks.append(task)
            
            if reminder_tasks:
                message = "🎯 Smart Reminder: Here are your most important tasks that need attention."
                if overdue_tasks:
                    message = f"⚠️ You have {len(overdue_tasks)} overdue task(s) that need immediate attention."
                
                await self.email_service.send_task_reminder(user, reminder_tasks, message)
                logger.info(f"Smart reminder sent to {user.email}")
                
        except Exception as e:
            logger.error(f"Error sending smart reminder: {e}")


# Global scheduler instance (lazy initialization)
task_scheduler = None


async def start_scheduler():
    """Start the task scheduler."""
    global task_scheduler
    if task_scheduler is None:
        task_scheduler = TaskScheduler()
    await task_scheduler.start()


async def stop_scheduler():
    """Stop the task scheduler."""
    global task_scheduler
    if task_scheduler is not None:
        await task_scheduler.stop()


async def get_task_scheduler() -> TaskScheduler:
    """Get the task scheduler instance."""
    global task_scheduler
    if task_scheduler is None:
        task_scheduler = TaskScheduler()
    return task_scheduler