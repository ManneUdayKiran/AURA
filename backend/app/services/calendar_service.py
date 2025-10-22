"""
Calendar integration service for syncing tasks with external calendar systems.
Supports Google Calendar, Outlook, and iCal formats.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from app.models.task import TaskInDB, TaskStatus
from app.services.task_service import TaskService

logger = logging.getLogger(__name__)

@dataclass
class CalendarEvent:
    """Represents a calendar event"""
    id: str
    title: str
    description: str
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    attendees: List[str] = None
    calendar_source: str = 'system'
    external_id: Optional[str] = None

@dataclass
class CalendarSync:
    """Calendar synchronization status"""
    last_sync: datetime
    events_synced: int
    tasks_created: int
    conflicts_resolved: int
    errors: List[str]

class CalendarService:
    """Service for calendar integration and management"""
    
    def __init__(self, task_service: TaskService):
        self.task_service = task_service
        self.sync_enabled = True
        self.default_task_duration = 60  # minutes
        
    async def sync_calendar_to_tasks(self, user_id: str, calendar_events: List[CalendarEvent]) -> CalendarSync:
        """
        Sync calendar events to tasks
        
        Args:
            user_id: User ID to sync for
            calendar_events: List of calendar events to sync
            
        Returns:
            CalendarSync: Sync status and statistics
        """
        sync_start = datetime.utcnow()
        sync_result = CalendarSync(
            last_sync=sync_start,
            events_synced=0,
            tasks_created=0,
            conflicts_resolved=0,
            errors=[]
        )
        
        try:
            for event in calendar_events:
                try:
                    # Check if task already exists for this calendar event
                    existing_task = await self._find_task_by_calendar_event(user_id, event)
                    
                    if existing_task:
                        # Update existing task if needed
                        updated = await self._update_task_from_event(existing_task, event)
                        if updated:
                            sync_result.conflicts_resolved += 1
                    else:
                        # Create new task from calendar event
                        task_created = await self._create_task_from_event(user_id, event)
                        if task_created:
                            sync_result.tasks_created += 1
                    
                    sync_result.events_synced += 1
                    
                except Exception as e:
                    error_msg = f"Failed to sync event '{event.title}': {str(e)}"
                    sync_result.errors.append(error_msg)
                    logger.error(error_msg)
            
            logger.info(f"Calendar sync completed for user {user_id}: {sync_result.events_synced} events processed")
            return sync_result
            
        except Exception as e:
            error_msg = f"Calendar sync failed for user {user_id}: {str(e)}"
            sync_result.errors.append(error_msg)
            logger.error(error_msg)
            return sync_result

    async def sync_tasks_to_calendar(self, user_id: str) -> List[CalendarEvent]:
        """
        Convert user tasks to calendar events
        
        Args:
            user_id: User ID to sync tasks for
            
        Returns:
            List[CalendarEvent]: Calendar events created from tasks
        """
        try:
            # Get all tasks with due dates
            tasks = await self.task_service.get_user_tasks(user_id, limit=100)
            calendar_events = []
            
            for task in tasks:
                if task.due_date and task.status != TaskStatus.COMPLETED:
                    event = await self._create_event_from_task(task)
                    if event:
                        calendar_events.append(event)
            
            logger.info(f"Created {len(calendar_events)} calendar events from tasks for user {user_id}")
            return calendar_events
            
        except Exception as e:
            logger.error(f"Failed to sync tasks to calendar for user {user_id}: {e}")
            return []

    async def create_time_blocks(self, user_id: str, date: datetime) -> List[CalendarEvent]:
        """
        Create optimal time blocks for task completion
        
        Args:
            user_id: User ID to create blocks for
            date: Date to create time blocks for
            
        Returns:
            List[CalendarEvent]: Suggested time blocks
        """
        try:
            # Get pending and in-progress tasks
            pending_tasks = await self.task_service.get_tasks_by_status(user_id, TaskStatus.PENDING)
            in_progress_tasks = await self.task_service.get_tasks_by_status(user_id, TaskStatus.IN_PROGRESS)
            
            all_tasks = pending_tasks + in_progress_tasks
            
            # Sort by priority and due date
            prioritized_tasks = self._prioritize_tasks_for_scheduling(all_tasks)
            
            # Create time blocks starting from 9 AM
            time_blocks = []
            current_time = date.replace(hour=9, minute=0, second=0, microsecond=0)
            end_of_day = date.replace(hour=18, minute=0, second=0, microsecond=0)
            
            for task in prioritized_tasks:
                if current_time >= end_of_day:
                    break
                
                # Estimate duration (use estimated_duration or default)
                duration = getattr(task, 'estimated_duration', self.default_task_duration)
                if not duration:
                    duration = self.default_task_duration
                
                # Create time block
                block_end = current_time + timedelta(minutes=duration)
                
                if block_end <= end_of_day:
                    event = CalendarEvent(
                        id=f"block_{task.id}_{current_time.isoformat()}",
                        title=f"Work on: {task.title}",
                        description=f"Scheduled time block for task: {task.description or task.title}",
                        start_time=current_time,
                        end_time=block_end,
                        calendar_source="time_blocking"
                    )
                    time_blocks.append(event)
                    
                    # Add 15-minute break between tasks
                    current_time = block_end + timedelta(minutes=15)
            
            logger.info(f"Created {len(time_blocks)} time blocks for user {user_id}")
            return time_blocks
            
        except Exception as e:
            logger.error(f"Failed to create time blocks for user {user_id}: {e}")
            return []

    async def get_availability(self, user_id: str, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """
        Get user availability within date range
        
        Args:
            user_id: User ID to check availability for
            start_date: Start of range
            end_date: End of range
            
        Returns:
            List of available time slots
        """
        try:
            # Get existing tasks/events in the date range
            tasks = await self.task_service.get_user_tasks(user_id, limit=100)
            
            # Filter tasks with due dates in range
            scheduled_tasks = [
                task for task in tasks 
                if task.due_date and start_date <= task.due_date <= end_date
            ]
            
            # Create availability slots (assuming 9 AM - 6 PM working hours)
            availability = []
            current_date = start_date.replace(hour=9, minute=0, second=0, microsecond=0)
            
            while current_date.date() <= end_date.date():
                day_start = current_date.replace(hour=9, minute=0)
                day_end = current_date.replace(hour=18, minute=0)
                
                # Check for conflicts with existing tasks
                day_tasks = [
                    task for task in scheduled_tasks
                    if task.due_date and task.due_date.date() == current_date.date()
                ]
                
                if not day_tasks:
                    # Full day available
                    availability.append({
                        "start": day_start,
                        "end": day_end,
                        "duration_minutes": 540,  # 9 hours
                        "type": "full_day"
                    })
                else:
                    # Calculate available slots around existing tasks
                    available_slots = self._calculate_free_slots(day_start, day_end, day_tasks)
                    availability.extend(available_slots)
                
                current_date += timedelta(days=1)
            
            return availability
            
        except Exception as e:
            logger.error(f"Failed to get availability for user {user_id}: {e}")
            return []

    async def suggest_optimal_schedule(self, user_id: str, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """
        Suggest optimal schedule for given tasks
        
        Args:
            user_id: User ID
            tasks: List of tasks to schedule
            
        Returns:
            Dictionary with scheduling suggestions
        """
        try:
            # Get user availability for next 7 days
            start_date = datetime.utcnow()
            end_date = start_date + timedelta(days=7)
            availability = await self.get_availability(user_id, start_date, end_date)
            
            # Prioritize and estimate tasks
            prioritized_tasks = self._prioritize_tasks_for_scheduling(tasks)
            
            # Create optimal schedule
            schedule = {
                "suggested_schedule": [],
                "overloaded_days": [],
                "recommendations": [],
                "total_workload": 0
            }
            
            total_minutes = 0
            for task in prioritized_tasks:
                duration = getattr(task, 'estimated_duration', self.default_task_duration)
                total_minutes += duration or self.default_task_duration
            
            schedule["total_workload"] = total_minutes
            
            # Find optimal slots
            for task in prioritized_tasks:
                optimal_slot = self._find_optimal_slot(task, availability)
                if optimal_slot:
                    schedule["suggested_schedule"].append({
                        "task": task,
                        "suggested_time": optimal_slot["start"],
                        "duration": optimal_slot["duration_minutes"],
                        "confidence": optimal_slot.get("confidence", 0.8)
                    })
            
            # Add recommendations
            if total_minutes > 2400:  # More than 40 hours
                schedule["recommendations"].append("Consider breaking down large tasks or extending deadline")
            
            if len([s for s in schedule["suggested_schedule"] if s["confidence"] < 0.6]) > 2:
                schedule["recommendations"].append("Some tasks have scheduling conflicts - consider adjusting priorities")
            
            return schedule
            
        except Exception as e:
            logger.error(f"Failed to suggest optimal schedule for user {user_id}: {e}")
            return {"error": str(e)}

    # Helper methods
    
    async def _find_task_by_calendar_event(self, user_id: str, event: CalendarEvent) -> Optional[TaskInDB]:
        """Find existing task that matches calendar event"""
        try:
            tasks = await self.task_service.get_user_tasks(user_id, limit=100)
            
            for task in tasks:
                # Match by title similarity or external ID
                if (event.external_id and hasattr(task, 'external_calendar_id') and 
                    task.external_calendar_id == event.external_id):
                    return task
                
                # Match by title similarity (simple approach)
                if event.title.lower() in task.title.lower() or task.title.lower() in event.title.lower():
                    return task
            
            return None
        except Exception as e:
            logger.error(f"Error finding task by calendar event: {e}")
            return None

    async def _update_task_from_event(self, task: TaskInDB, event: CalendarEvent) -> bool:
        """Update task from calendar event if needed"""
        try:
            updates = {}
            
            # Update due date if different
            if task.due_date != event.start_time:
                updates['due_date'] = event.start_time
            
            # Update description if event has more details
            if event.description and len(event.description) > len(task.description or ''):
                updates['description'] = event.description
            
            if updates:
                await self.task_service.update_task(task.id, task.user_id, updates)
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error updating task from event: {e}")
            return False

    async def _create_task_from_event(self, user_id: str, event: CalendarEvent) -> bool:
        """Create new task from calendar event"""
        try:
            from app.models.task import TaskCreate
            
            task_data = TaskCreate(
                title=event.title,
                description=event.description or f"Calendar event: {event.title}",
                priority="medium",
                due_date=event.start_time,
                tags=["calendar", "imported"],
                source="calendar_sync"
            )
            
            task = await self.task_service.create_task(task_data, user_id)
            return task is not None
        except Exception as e:
            logger.error(f"Error creating task from event: {e}")
            return False

    async def _create_event_from_task(self, task: TaskInDB) -> Optional[CalendarEvent]:
        """Create calendar event from task"""
        try:
            # Use due_date as start time, estimate end time based on duration
            start_time = task.due_date
            duration = getattr(task, 'estimated_duration', self.default_task_duration)
            end_time = start_time + timedelta(minutes=duration)
            
            event = CalendarEvent(
                id=f"task_{task.id}",
                title=task.title,
                description=task.description or task.title,
                start_time=start_time,
                end_time=end_time,
                calendar_source="aura_tasks",
                external_id=task.id
            )
            
            return event
        except Exception as e:
            logger.error(f"Error creating event from task: {e}")
            return None

    def _prioritize_tasks_for_scheduling(self, tasks: List[TaskInDB]) -> List[TaskInDB]:
        """Prioritize tasks for optimal scheduling"""
        priority_order = {'urgent': 4, 'high': 3, 'medium': 2, 'low': 1}
        
        def task_priority_score(task):
            priority_score = priority_order.get(task.priority, 2)
            
            # Add urgency based on due date
            if task.due_date:
                days_until_due = (task.due_date - datetime.utcnow()).days
                if days_until_due < 0:
                    urgency_score = 10  # Overdue
                elif days_until_due == 0:
                    urgency_score = 8   # Due today
                elif days_until_due == 1:
                    urgency_score = 6   # Due tomorrow
                elif days_until_due <= 3:
                    urgency_score = 4   # Due this week
                else:
                    urgency_score = 2   # Due later
            else:
                urgency_score = 1       # No due date
            
            return priority_score * 3 + urgency_score
        
        return sorted(tasks, key=task_priority_score, reverse=True)

    def _calculate_free_slots(self, day_start: datetime, day_end: datetime, day_tasks: List[TaskInDB]) -> List[Dict[str, Any]]:
        """Calculate free time slots in a day"""
        free_slots = []
        
        # Sort tasks by due date
        sorted_tasks = sorted([t for t in day_tasks if t.due_date], key=lambda x: x.due_date)
        
        current_time = day_start
        
        for task in sorted_tasks:
            # Add slot before this task if there's time
            task_start = task.due_date
            duration = getattr(task, 'estimated_duration', self.default_task_duration)
            
            if current_time < task_start:
                slot_duration = (task_start - current_time).total_seconds() / 60
                if slot_duration >= 30:  # Minimum 30-minute slots
                    free_slots.append({
                        "start": current_time,
                        "end": task_start,
                        "duration_minutes": int(slot_duration),
                        "type": "free_slot"
                    })
            
            # Update current time to end of this task
            current_time = max(current_time, task_start + timedelta(minutes=duration))
        
        # Add remaining time at end of day
        if current_time < day_end:
            remaining_duration = (day_end - current_time).total_seconds() / 60
            if remaining_duration >= 30:
                free_slots.append({
                    "start": current_time,
                    "end": day_end,
                    "duration_minutes": int(remaining_duration),
                    "type": "end_of_day"
                })
        
        return free_slots

    def _find_optimal_slot(self, task: TaskInDB, availability: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Find optimal time slot for a task"""
        task_duration = getattr(task, 'estimated_duration', self.default_task_duration)
        
        # Prefer slots that fit the task duration well
        best_slot = None
        best_score = 0
        
        for slot in availability:
            if slot["duration_minutes"] >= task_duration:
                # Score based on how well the slot fits
                fit_score = 1.0 - abs(slot["duration_minutes"] - task_duration) / max(slot["duration_minutes"], task_duration)
                
                # Prefer earlier slots for high priority tasks
                if task.priority in ['urgent', 'high']:
                    time_score = 1.0 - (slot["start"].hour - 9) / 9  # Prefer morning
                else:
                    time_score = 0.5  # Neutral time preference
                
                total_score = fit_score * 0.6 + time_score * 0.4
                
                if total_score > best_score:
                    best_score = total_score
                    best_slot = {**slot, "confidence": total_score}
        
        return best_slot


# Global calendar service instance (will be initialized with task service)
calendar_service = None

def get_calendar_service(task_service: TaskService) -> CalendarService:
    """Get calendar service instance"""
    global calendar_service
    if calendar_service is None:
        calendar_service = CalendarService(task_service)
    return calendar_service