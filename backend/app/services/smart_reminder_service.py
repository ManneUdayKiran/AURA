"""
Smart Reminders service with AI-powered personalization and multi-channel delivery.
Provides intelligent reminder scheduling based on user behavior patterns.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from app.models.task import TaskInDB, TaskStatus
from app.services.task_service import TaskService
from app.services.email_service import EmailService
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

class ReminderChannel(Enum):
    """Available reminder channels"""
    EMAIL = "email"
    PUSH = "push"
    SMS = "sms"
    DESKTOP = "desktop"
    IN_APP = "in_app"

class ReminderType(Enum):
    """Types of reminders"""
    DUE_DATE = "due_date"
    OVERDUE = "overdue"
    PRIORITY_ESCALATION = "priority_escalation"
    PRODUCTIVITY_NUDGE = "productivity_nudge"
    HABIT_REMINDER = "habit_reminder"
    FOCUS_SESSION = "focus_session"
    BREAK_REMINDER = "break_reminder"

@dataclass
class SmartReminder:
    """Smart reminder configuration"""
    id: str
    user_id: str
    task_id: Optional[str]
    reminder_type: ReminderType
    channels: List[ReminderChannel]
    scheduled_time: datetime
    title: str
    message: str
    priority_level: int  # 1-5, 5 being highest
    personalization_score: float  # 0-1, how personalized this reminder is
    context_data: Dict[str, Any]
    is_sent: bool = False
    created_at: datetime = None
    sent_at: Optional[datetime] = None

@dataclass
class ReminderPreferences:
    """User reminder preferences"""
    user_id: str
    preferred_channels: List[ReminderChannel]
    quiet_hours_start: int  # Hour of day (0-23)
    quiet_hours_end: int
    frequency_cap: int  # Max reminders per day
    priority_threshold: int  # Minimum priority to send reminder
    smart_timing: bool  # Use AI to optimize timing
    location_aware: bool  # Consider location for reminders
    productivity_nudges: bool
    break_reminders: bool

class SmartReminderService:
    """Advanced reminder service with AI-powered personalization"""
    
    def __init__(self, task_service: TaskService, email_service: EmailService):
        self.task_service = task_service
        self.email_service = email_service
        self.default_preferences = ReminderPreferences(
            user_id="",
            preferred_channels=[ReminderChannel.EMAIL, ReminderChannel.IN_APP],
            quiet_hours_start=22,
            quiet_hours_end=8,
            frequency_cap=5,
            priority_threshold=2,
            smart_timing=True,
            location_aware=False,
            productivity_nudges=True,
            break_reminders=True
        )

    async def create_smart_reminders(self, user_id: str) -> List[SmartReminder]:
        """Create intelligent reminders based on user's tasks and behavior"""
        try:
            # Get user tasks and preferences
            tasks = await self.task_service.get_user_tasks(user_id, limit=100)
            preferences = await self._get_user_preferences(user_id)
            
            # Generate different types of reminders
            reminders = []
            
            # Due date reminders
            due_reminders = await self._create_due_date_reminders(user_id, tasks, preferences)
            reminders.extend(due_reminders)
            
            # Overdue reminders
            overdue_reminders = await self._create_overdue_reminders(user_id, tasks, preferences)
            reminders.extend(overdue_reminders)
            
            # Priority escalation reminders
            priority_reminders = await self._create_priority_escalation_reminders(user_id, tasks, preferences)
            reminders.extend(priority_reminders)
            
            # Productivity nudges
            if preferences.productivity_nudges:
                nudge_reminders = await self._create_productivity_nudges(user_id, tasks, preferences)
                reminders.extend(nudge_reminders)
            
            # Focus session reminders
            focus_reminders = await self._create_focus_session_reminders(user_id, tasks, preferences)
            reminders.extend(focus_reminders)
            
            # Filter and prioritize reminders
            filtered_reminders = self._filter_and_prioritize_reminders(reminders, preferences)
            
            logger.info(f"Created {len(filtered_reminders)} smart reminders for user {user_id}")
            return filtered_reminders
            
        except Exception as e:
            logger.error(f"Error creating smart reminders for user {user_id}: {e}")
            return []

    async def _create_due_date_reminders(self, user_id: str, tasks: List[TaskInDB], preferences: ReminderPreferences) -> List[SmartReminder]:
        """Create reminders for upcoming due dates"""
        reminders = []
        now = datetime.utcnow()
        
        for task in tasks:
            if not task.due_date or task.status == TaskStatus.COMPLETED:
                continue
            
            # Create reminders at different intervals based on task priority
            reminder_intervals = self._get_reminder_intervals(task.priority)
            
            for interval_hours in reminder_intervals:
                reminder_time = task.due_date - timedelta(hours=interval_hours)
                
                # Skip past reminders
                if reminder_time <= now:
                    continue
                
                # Optimize timing based on user patterns
                optimized_time = await self._optimize_reminder_time(user_id, reminder_time, preferences)
                
                # Generate personalized message
                message = await self._generate_personalized_message(
                    user_id, task, ReminderType.DUE_DATE, {"hours_until_due": interval_hours}
                )
                
                reminder = SmartReminder(
                    id=f"due_{task.id}_{interval_hours}h",
                    user_id=user_id,
                    task_id=task.id,
                    reminder_type=ReminderType.DUE_DATE,
                    channels=self._select_optimal_channels(task, preferences),
                    scheduled_time=optimized_time,
                    title=f"Task due in {interval_hours} hours",
                    message=message,
                    priority_level=self._calculate_priority_level(task, interval_hours),
                    personalization_score=0.8,
                    context_data={
                        "task_priority": task.priority,
                        "hours_until_due": interval_hours,
                        "task_tags": task.tags
                    }
                )
                reminders.append(reminder)
        
        return reminders

    async def _create_overdue_reminders(self, user_id: str, tasks: List[TaskInDB], preferences: ReminderPreferences) -> List[SmartReminder]:
        """Create escalating reminders for overdue tasks"""
        reminders = []
        now = datetime.utcnow()
        
        overdue_tasks = [
            task for task in tasks
            if task.due_date and task.due_date < now and task.status != TaskStatus.COMPLETED
        ]
        
        for task in overdue_tasks:
            days_overdue = (now - task.due_date).days
            
            # Create escalating reminders
            if days_overdue == 1:
                urgency = "1 day"
                priority = 4
            elif days_overdue <= 3:
                urgency = f"{days_overdue} days"
                priority = 5
            elif days_overdue <= 7:
                urgency = "over a week"
                priority = 5
            else:
                urgency = f"{days_overdue} days"
                priority = 5
            
            message = await self._generate_personalized_message(
                user_id, task, ReminderType.OVERDUE, {"days_overdue": days_overdue}
            )
            
            # Schedule next reminder (more frequent for high priority)
            next_reminder = now + timedelta(hours=6 if task.priority == "urgent" else 12)
            next_reminder = await self._optimize_reminder_time(user_id, next_reminder, preferences)
            
            reminder = SmartReminder(
                id=f"overdue_{task.id}_{days_overdue}d",
                user_id=user_id,
                task_id=task.id,
                reminder_type=ReminderType.OVERDUE,
                channels=[ReminderChannel.EMAIL, ReminderChannel.IN_APP],  # Always use multiple channels for overdue
                scheduled_time=next_reminder,
                title=f"Task overdue by {urgency}",
                message=message,
                priority_level=priority,
                personalization_score=0.9,
                context_data={
                    "days_overdue": days_overdue,
                    "original_due_date": task.due_date.isoformat(),
                    "task_priority": task.priority
                }
            )
            reminders.append(reminder)
        
        return reminders

    async def _create_priority_escalation_reminders(self, user_id: str, tasks: List[TaskInDB], preferences: ReminderPreferences) -> List[SmartReminder]:
        """Create reminders when task priority should be escalated"""
        reminders = []
        now = datetime.utcnow()
        
        # Find tasks that should be escalated
        for task in tasks:
            if task.status == TaskStatus.COMPLETED or not task.due_date:
                continue
            
            should_escalate, reason = self._should_escalate_priority(task, now)
            
            if should_escalate:
                message = await self._generate_personalized_message(
                    user_id, task, ReminderType.PRIORITY_ESCALATION, {"reason": reason}
                )
                
                reminder = SmartReminder(
                    id=f"escalate_{task.id}",
                    user_id=user_id,
                    task_id=task.id,
                    reminder_type=ReminderType.PRIORITY_ESCALATION,
                    channels=preferences.preferred_channels,
                    scheduled_time=now + timedelta(minutes=5),  # Immediate
                    title="Task priority escalation suggested",
                    message=message,
                    priority_level=4,
                    personalization_score=0.7,
                    context_data={
                        "escalation_reason": reason,
                        "current_priority": task.priority,
                        "suggested_priority": self._suggest_new_priority(task)
                    }
                )
                reminders.append(reminder)
        
        return reminders

    async def _create_productivity_nudges(self, user_id: str, tasks: List[TaskInDB], preferences: ReminderPreferences) -> List[SmartReminder]:
        """Create motivational productivity nudges"""
        reminders = []
        
        # Analyze user's productivity patterns
        productivity_insights = await self._analyze_productivity_patterns(user_id, tasks)
        
        # Create nudges based on patterns
        if productivity_insights.get("has_pending_tasks", False):
            nudge_time = await self._find_optimal_productivity_time(user_id, preferences)
            
            message = await self._generate_productivity_nudge(user_id, productivity_insights)
            
            reminder = SmartReminder(
                id=f"nudge_{user_id}_{datetime.utcnow().strftime('%Y%m%d')}",
                user_id=user_id,
                task_id=None,
                reminder_type=ReminderType.PRODUCTIVITY_NUDGE,
                channels=[ReminderChannel.IN_APP],
                scheduled_time=nudge_time,
                title="Time to be productive! 🚀",
                message=message,
                priority_level=2,
                personalization_score=0.9,
                context_data=productivity_insights
            )
            reminders.append(reminder)
        
        return reminders

    async def _create_focus_session_reminders(self, user_id: str, tasks: List[TaskInDB], preferences: ReminderPreferences) -> List[SmartReminder]:
        """Create reminders to start focus sessions"""
        reminders = []
        
        # Find high-priority tasks that need focus time
        focus_tasks = [
            task for task in tasks
            if task.priority in ["high", "urgent"] and task.status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]
        ]
        
        if focus_tasks:
            # Suggest focus session times
            focus_times = await self._suggest_focus_session_times(user_id, preferences)
            
            for focus_time in focus_times[:2]:  # Max 2 focus sessions per day
                message = f"Ready for a focused work session? You have {len(focus_tasks)} high-priority tasks waiting."
                
                reminder = SmartReminder(
                    id=f"focus_{user_id}_{focus_time.strftime('%H%M')}",
                    user_id=user_id,
                    task_id=None,
                    reminder_type=ReminderType.FOCUS_SESSION,
                    channels=[ReminderChannel.IN_APP, ReminderChannel.DESKTOP],
                    scheduled_time=focus_time,
                    title="Focus Session Time 🎯",
                    message=message,
                    priority_level=3,
                    personalization_score=0.8,
                    context_data={
                        "suggested_tasks": [t.id for t in focus_tasks[:3]],
                        "session_duration": 90  # 90 minutes
                    }
                )
                reminders.append(reminder)
        
        return reminders

    # Helper methods
    
    async def _get_user_preferences(self, user_id: str) -> ReminderPreferences:
        """Get user reminder preferences with fallback to defaults"""
        try:
            # This would typically load from database
            # For now, return defaults with user_id
            prefs = self.default_preferences
            prefs.user_id = user_id
            return prefs
        except Exception as e:
            logger.warning(f"Could not load preferences for user {user_id}: {e}")
            prefs = self.default_preferences
            prefs.user_id = user_id
            return prefs

    def _get_reminder_intervals(self, priority: str) -> List[int]:
        """Get reminder intervals in hours based on task priority"""
        intervals = {
            "urgent": [1, 4, 12, 24],      # 1h, 4h, 12h, 1d before
            "high": [4, 12, 24, 72],       # 4h, 12h, 1d, 3d before
            "medium": [12, 24, 72],        # 12h, 1d, 3d before
            "low": [24, 72, 168]           # 1d, 3d, 1w before
        }
        return intervals.get(priority, intervals["medium"])

    async def _optimize_reminder_time(self, user_id: str, scheduled_time: datetime, preferences: ReminderPreferences) -> datetime:
        """Optimize reminder timing based on user preferences and behavior"""
        if not preferences.smart_timing:
            return scheduled_time
        
        # Respect quiet hours
        hour = scheduled_time.hour
        if preferences.quiet_hours_start <= preferences.quiet_hours_end:
            # Normal quiet hours (e.g., 22:00 to 8:00)
            if preferences.quiet_hours_start <= hour or hour <= preferences.quiet_hours_end:
                # Move to after quiet hours
                scheduled_time = scheduled_time.replace(hour=preferences.quiet_hours_end + 1, minute=0)
        else:
            # Quiet hours span midnight (e.g., 22:00 to 8:00)
            if hour >= preferences.quiet_hours_start or hour <= preferences.quiet_hours_end:
                scheduled_time = scheduled_time.replace(hour=preferences.quiet_hours_end + 1, minute=0)
        
        # TODO: Add AI-based optimization based on user activity patterns
        
        return scheduled_time

    def _select_optimal_channels(self, task: TaskInDB, preferences: ReminderPreferences) -> List[ReminderChannel]:
        """Select optimal notification channels based on task priority and preferences"""
        if task.priority == "urgent":
            return [ReminderChannel.EMAIL, ReminderChannel.IN_APP, ReminderChannel.PUSH]
        elif task.priority == "high":
            return [ReminderChannel.EMAIL, ReminderChannel.IN_APP]
        else:
            return preferences.preferred_channels[:2]  # Limit to 2 channels for normal priority

    async def _generate_personalized_message(self, user_id: str, task: TaskInDB, reminder_type: ReminderType, context: Dict[str, Any]) -> str:
        """Generate personalized reminder message using AI"""
        try:
            if not ai_service:
                return self._generate_fallback_message(task, reminder_type, context)
            
            prompt = f"""
            Generate a personalized, motivating reminder message for a task.
            
            Task: {task.title}
            Description: {task.description or 'No description'}
            Priority: {task.priority}
            Status: {task.status}
            Reminder Type: {reminder_type.value}
            Context: {context}
            
            The message should be:
            - Personal and encouraging
            - Actionable and specific
            - Brief (max 100 characters)
            - Use appropriate emojis
            
            Return only the message text.
            """
            
            response = await ai_service.generate_response(prompt)
            
            # Clean up the response
            message = response.strip().replace('"', '').replace("'", '')
            if len(message) > 100:
                message = message[:97] + "..."
            
            return message
            
        except Exception as e:
            logger.warning(f"AI message generation failed: {e}")
            return self._generate_fallback_message(task, reminder_type, context)

    def _generate_fallback_message(self, task: TaskInDB, reminder_type: ReminderType, context: Dict[str, Any]) -> str:
        """Generate fallback reminder message without AI"""
        if reminder_type == ReminderType.DUE_DATE:
            hours = context.get("hours_until_due", 0)
            return f"⏰ '{task.title}' is due in {hours} hours. Time to take action!"
        elif reminder_type == ReminderType.OVERDUE:
            days = context.get("days_overdue", 0)
            return f"🚨 '{task.title}' is {days} days overdue. Let's get this done!"
        elif reminder_type == ReminderType.PRIORITY_ESCALATION:
            return f"⚡ Consider increasing priority for '{task.title}' - deadline approaching!"
        else:
            return f"📝 Don't forget about '{task.title}'"

    def _calculate_priority_level(self, task: TaskInDB, hours_until_due: int) -> int:
        """Calculate reminder priority level (1-5)"""
        base_priority = {
            "urgent": 4,
            "high": 3,
            "medium": 2,
            "low": 1
        }.get(task.priority, 2)
        
        # Increase priority as due date approaches
        if hours_until_due <= 1:
            urgency_boost = 2
        elif hours_until_due <= 4:
            urgency_boost = 1
        else:
            urgency_boost = 0
        
        return min(5, base_priority + urgency_boost)

    def _should_escalate_priority(self, task: TaskInDB, now: datetime) -> tuple[bool, str]:
        """Determine if task priority should be escalated"""
        if not task.due_date:
            return False, ""
        
        time_until_due = task.due_date - now
        hours_until_due = time_until_due.total_seconds() / 3600
        
        # Escalation rules
        if task.priority == "low" and hours_until_due <= 24:
            return True, "Due within 24 hours"
        elif task.priority == "medium" and hours_until_due <= 4:
            return True, "Due within 4 hours"
        elif hours_until_due <= 0:
            return True, "Task is overdue"
        
        return False, ""

    def _suggest_new_priority(self, task: TaskInDB) -> str:
        """Suggest new priority level for escalation"""
        current_priority = task.priority
        if current_priority == "low":
            return "medium"
        elif current_priority == "medium":
            return "high"
        else:
            return "urgent"

    async def _analyze_productivity_patterns(self, user_id: str, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """Analyze user's productivity patterns"""
        now = datetime.utcnow()
        
        # Simple analysis
        pending_count = len([t for t in tasks if t.status == TaskStatus.PENDING])
        overdue_count = len([t for t in tasks if t.due_date and t.due_date < now and t.status != TaskStatus.COMPLETED])
        completed_today = len([
            t for t in tasks 
            if t.completed_at and t.completed_at.date() == now.date()
        ])
        
        return {
            "has_pending_tasks": pending_count > 0,
            "pending_count": pending_count,
            "overdue_count": overdue_count,
            "completed_today": completed_today,
            "productivity_score": max(0, completed_today - overdue_count * 2)
        }

    async def _generate_productivity_nudge(self, user_id: str, insights: Dict[str, Any]) -> str:
        """Generate a motivating productivity nudge"""
        pending = insights.get("pending_count", 0)
        completed = insights.get("completed_today", 0)
        
        if completed > 0:
            return f"🎉 Great job! You've completed {completed} tasks today. Keep the momentum going with {pending} more to tackle!"
        elif pending > 5:
            return f"You have {pending} tasks waiting. Pick one and start - every small step counts! 💪"
        elif pending > 0:
            return f"Ready to tackle your {pending} remaining tasks? You've got this! 🚀"
        else:
            return "All caught up! Perfect time to plan ahead or take a well-deserved break. ✨"

    async def _find_optimal_productivity_time(self, user_id: str, preferences: ReminderPreferences) -> datetime:
        """Find the optimal time for productivity nudges"""
        now = datetime.utcnow()
        
        # Default productive hours: 9 AM, 2 PM, 4 PM
        productive_hours = [9, 14, 16]
        
        for hour in productive_hours:
            candidate_time = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if candidate_time > now:
                return await self._optimize_reminder_time(user_id, candidate_time, preferences)
        
        # If all times have passed, schedule for tomorrow
        tomorrow = now + timedelta(days=1)
        return await self._optimize_reminder_time(
            user_id, 
            tomorrow.replace(hour=9, minute=0, second=0, microsecond=0), 
            preferences
        )

    async def _suggest_focus_session_times(self, user_id: str, preferences: ReminderPreferences) -> List[datetime]:
        """Suggest optimal times for focus sessions"""
        now = datetime.utcnow()
        suggestions = []
        
        # Peak focus hours: 10 AM, 2 PM
        focus_hours = [10, 14]
        
        for hour in focus_hours:
            candidate_time = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if candidate_time > now:
                optimized_time = await self._optimize_reminder_time(user_id, candidate_time, preferences)
                suggestions.append(optimized_time)
        
        return suggestions

    def _filter_and_prioritize_reminders(self, reminders: List[SmartReminder], preferences: ReminderPreferences) -> List[SmartReminder]:
        """Filter and prioritize reminders based on preferences and limits"""
        # Filter by priority threshold
        filtered = [r for r in reminders if r.priority_level >= preferences.priority_threshold]
        
        # Sort by priority and personalization score
        filtered.sort(key=lambda r: (r.priority_level, r.personalization_score), reverse=True)
        
        # Apply frequency cap
        return filtered[:preferences.frequency_cap]

    async def send_reminder(self, reminder: SmartReminder) -> bool:
        """Send a reminder through specified channels"""
        try:
            success = False
            
            for channel in reminder.channels:
                if channel == ReminderChannel.EMAIL:
                    success |= await self._send_email_reminder(reminder)
                elif channel == ReminderChannel.IN_APP:
                    success |= await self._send_in_app_reminder(reminder)
                # Add other channels as needed
            
            if success:
                reminder.is_sent = True
                reminder.sent_at = datetime.utcnow()
            
            return success
        except Exception as e:
            logger.error(f"Failed to send reminder {reminder.id}: {e}")
            return False

    async def _send_email_reminder(self, reminder: SmartReminder) -> bool:
        """Send email reminder"""
        try:
            # This would integrate with your email service
            # For now, just log
            logger.info(f"Email reminder sent: {reminder.title} - {reminder.message}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email reminder: {e}")
            return False

    async def _send_in_app_reminder(self, reminder: SmartReminder) -> bool:
        """Send in-app reminder"""
        try:
            # This would integrate with your notification system
            # For now, just log
            logger.info(f"In-app reminder: {reminder.title} - {reminder.message}")
            return True
        except Exception as e:
            logger.error(f"Failed to send in-app reminder: {e}")
            return False


# Global smart reminder service instance
smart_reminder_service = None

def get_smart_reminder_service(task_service: TaskService, email_service: EmailService) -> SmartReminderService:
    """Get smart reminder service instance"""
    global smart_reminder_service
    if smart_reminder_service is None:
        smart_reminder_service = SmartReminderService(task_service, email_service)
    return smart_reminder_service