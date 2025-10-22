from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
import logging

from app.models.task import (
    TaskCreate, TaskUpdate, TaskInDB, TaskStatus, TaskPriority,
    TaskSuggestionRequest, TaskSuggestionResponse, TaskSuggestion,
    TaskTrackingRequest, TaskTrackingResponse, TaskTrackingAction
)
from app.models.user import UserInDB
from app.services.task_service import TaskService
from app.services.ai_task_service import AITaskService
from app.services.ai_service import get_ai_service
from app.services.email_service import get_email_service
from app.services.nlp_service import nlp_service
from app.database.mongodb import get_database
from app.api.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

# Dependency to get task service
def get_task_service():
    database = get_database()
    return TaskService(database)

# Dependency to get AI task service
async def get_ai_task_service():
    database = get_database()
    task_service = TaskService(database)
    ai_service = await get_ai_service()
    return AITaskService(ai_service, task_service)

@router.post("/", response_model=TaskInDB)
async def create_task(
    task_data: TaskCreate,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Create a new task"""
    try:
        task = await task_service.create_task(task_data, current_user.id)
        return task
    except Exception as e:
        logger.error(f"Create task error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create task"
        )

@router.get("/", response_model=List[TaskInDB])
async def get_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status_filter: Optional[TaskStatus] = Query(None, alias="status"),
    priority_filter: Optional[TaskPriority] = Query(None, alias="priority"),
    due_date_from: Optional[datetime] = Query(None),
    due_date_to: Optional[datetime] = Query(None),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user's tasks with optional filters"""
    tasks = await task_service.get_user_tasks(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status_filter,
        priority=priority_filter,
        due_date_from=due_date_from,
        due_date_to=due_date_to
    )
    logger.info(f"Returning {len(tasks)} tasks for user {current_user.id}")
    if tasks:
        task_dict = tasks[0].model_dump(by_alias=True)
        logger.info(f"Sample task structure: {task_dict}")
        logger.info(f"Task ID field: id={getattr(tasks[0], 'id', 'NOT_SET')}")
    return tasks

@router.get("/search", response_model=List[TaskInDB])
async def search_tasks(
    q: str = Query(..., description="Search term"),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Search user's tasks"""
    tasks = await task_service.search_tasks(current_user.id, q, limit)
    return tasks

@router.get("/overdue", response_model=List[TaskInDB])
async def get_overdue_tasks(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user's overdue tasks"""
    tasks = await task_service.get_overdue_tasks(current_user.id)
    return tasks

@router.get("/upcoming", response_model=List[TaskInDB])
async def get_upcoming_tasks(
    days: int = Query(7, ge=1, le=30, description="Number of days to look ahead"),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user's upcoming tasks"""
    tasks = await task_service.get_upcoming_tasks(current_user.id, days)
    return tasks

@router.get("/status/{status}", response_model=List[TaskInDB])
async def get_tasks_by_status(
    status: TaskStatus,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user's tasks by status"""
    tasks = await task_service.get_tasks_by_status(current_user.id, status)
    return tasks

@router.get("/priority/{priority}", response_model=List[TaskInDB])
async def get_tasks_by_priority(
    priority: TaskPriority,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user's tasks by priority"""
    tasks = await task_service.get_tasks_by_priority(current_user.id, priority)
    return tasks

@router.get("/statistics")
async def get_task_statistics(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user's task statistics"""
    stats = await task_service.get_task_statistics(current_user.id)
    return stats

@router.get("/{task_id}", response_model=TaskInDB)
async def get_task(
    task_id: str,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get a specific task"""
    task = await task_service.get_task_by_id(task_id, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task

@router.put("/{task_id}", response_model=TaskInDB)
async def update_task(
    task_id: str,
    task_data: TaskUpdate,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Update a task"""
    task = await task_service.update_task(task_id, task_data, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task

@router.delete("/{task_id}")
async def delete_task(
    task_id: str,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Delete a task"""
    logger.info(f"Attempting to delete task {task_id} for user {current_user.id}")
    
    # Validate task_id format
    from bson import ObjectId
    if not ObjectId.is_valid(task_id):
        logger.error(f"Invalid task ID format: {task_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid task ID format"
        )
    
    success = await task_service.delete_task(task_id, current_user.id)
    if not success:
        logger.warning(f"Task {task_id} not found or not owned by user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or you don't have permission to delete it"
        )
    
    logger.info(f"Successfully deleted task {task_id}")
    return {"message": "Task deleted successfully"}

# AI-powered task endpoints
@router.post("/suggest", response_model=TaskSuggestionResponse)
async def get_task_suggestions(
    request: TaskSuggestionRequest,
    current_user: UserInDB = Depends(get_current_user),
    ai_task_service: AITaskService = Depends(get_ai_task_service)
):
    """Get AI-powered task suggestions"""
    try:
        logger.info(f"Received task suggestion request: {request}")
        logger.info(f"Request dict: {request.dict()}")
        
        # Build user context for better suggestions
        user_context = {
            'name': current_user.full_name or current_user.email.split('@')[0],
            'profession': getattr(current_user, 'profession', None),
            'goals': getattr(current_user, 'goals', None)
        }
        
        suggestions = await ai_task_service.generate_task_suggestions(
            request, current_user.id, user_context
        )
        logger.info(f"Successfully generated suggestions, returning to client: {len(suggestions.suggestions)} suggestions")
        logger.info(f"Response type: {type(suggestions)}")
        
        try:
            # Test serialization
            response_dict = suggestions.dict()
            logger.info(f"Response serialization successful")
            logger.info(f"Response dict keys: {list(response_dict.keys())}")
            logger.info(f"Suggestions count in dict: {len(response_dict.get('suggestions', []))}")
            
            # Test each suggestion individually
            for i, suggestion in enumerate(response_dict.get('suggestions', [])):
                logger.info(f"Suggestion {i} keys: {list(suggestion.keys())}")
                
        except Exception as serialize_error:
            logger.error(f"Response serialization failed: {serialize_error}")
            raise serialize_error
            
        return suggestions
    except Exception as e:
        logger.error(f"Error generating task suggestions: {e}")
        logger.error(f"Exception type: {type(e)}")
        logger.error(f"Exception details: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate task suggestions"
        )

@router.post("/create-from-suggestion", response_model=TaskInDB)
async def create_task_from_suggestion(
    suggestion: TaskSuggestion,
    current_user: UserInDB = Depends(get_current_user),
    ai_task_service: AITaskService = Depends(get_ai_task_service)
):
    """Create a task from an AI suggestion"""
    try:
        task = await ai_task_service.create_task_from_suggestion(
            suggestion, current_user.id, "User accepted AI suggestion"
        )
        return task
    except Exception as e:
        logger.error(f"Error creating task from suggestion: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create task from suggestion"
        )

# Natural Language Processing endpoints
@router.post("/parse-natural-language")
async def parse_natural_language_task(
    request: dict,
    current_user: UserInDB = Depends(get_current_user)
):
    """Parse natural language input into task structure"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text input is required"
            )
        
        # Get user context for better parsing
        user_context = {
            "user_id": current_user.id,
            "timezone": getattr(current_user, 'timezone', 'UTC'),
            "preferences": getattr(current_user, 'preferences', {})
        }
        
        parsed_task = await nlp_service.parse_natural_language_task(text, user_context)
        
        return {
            "original_text": text,
            "parsed_task": parsed_task,
            "confidence": 0.85  # Placeholder confidence score
        }
        
    except Exception as e:
        logger.error(f"Error parsing natural language: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to parse natural language input"
        )

@router.post("/create-from-natural-language", response_model=TaskInDB)
async def create_task_from_natural_language(
    request: dict,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Create a task directly from natural language input"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text input is required"
            )
        
        # Parse the natural language
        user_context = {
            "user_id": current_user.id,
            "timezone": getattr(current_user, 'timezone', 'UTC'),
            "preferences": getattr(current_user, 'preferences', {})
        }
        
        parsed_task = await nlp_service.parse_natural_language_task(text, user_context)
        
        # Create TaskCreate object from parsed data
        task_data = TaskCreate(
            title=parsed_task.get("title", "New Task"),
            description=parsed_task.get("description", text),
            priority=parsed_task.get("priority", "medium"),
            due_date=parsed_task.get("due_date"),
            tags=parsed_task.get("tags", []),
            estimated_duration=parsed_task.get("estimated_duration")
        )
        
        # Create the task
        task = await task_service.create_task(task_data, current_user.id)
        
        return task
        
    except Exception as e:
        logger.error(f"Error creating task from natural language: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create task from natural language"
        )

# Calendar Integration endpoints
@router.get("/calendar/events")
async def get_calendar_events(
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get calendar events (tasks with due dates)"""
    try:
        from datetime import datetime, timedelta
        
        # Default to current month if no dates provided
        if not start_date:
            now = datetime.utcnow()
            start = now.replace(day=1)
        else:
            start = datetime.fromisoformat(start_date)
        
        if not end_date:
            # End of current month
            next_month = start.replace(month=start.month + 1) if start.month < 12 else start.replace(year=start.year + 1, month=1)
            end = next_month - timedelta(days=1)
        else:
            end = datetime.fromisoformat(end_date)
        
        # Get tasks with due dates in range
        all_tasks = await task_service.get_user_tasks(current_user.id, limit=200)
        calendar_tasks = [
            task for task in all_tasks 
            if task.due_date and start <= task.due_date <= end
        ]
        
        # Convert to calendar events format
        events = []
        for task in calendar_tasks:
            event = {
                "id": task.id,
                "title": task.title,
                "description": task.description or "",
                "start_time": task.due_date.isoformat(),
                "end_time": task.due_date.isoformat(),
                "type": "deadline" if task.priority == "urgent" else "task",
                "priority": task.priority,
                "status": task.status,
                "tags": task.tags
            }
            events.append(event)
        
        return {
            "events": events,
            "period": {
                "start": start.isoformat(),
                "end": end.isoformat()
            },
            "total_events": len(events)
        }
        
    except Exception as e:
        logger.error(f"Error getting calendar events: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get calendar events"
        )

@router.post("/calendar/time-blocks")
async def create_time_blocks(
    request: dict,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Generate optimal time blocks for task completion"""
    try:
        from datetime import datetime
        from app.services.calendar_service import get_calendar_service
        
        target_date = request.get("date")
        if not target_date:
            target_date = datetime.utcnow()
        else:
            target_date = datetime.fromisoformat(target_date)
        
        calendar_service = get_calendar_service(task_service)
        time_blocks = await calendar_service.create_time_blocks(current_user.id, target_date)
        
        # Convert to JSON serializable format
        blocks_data = []
        for block in time_blocks:
            blocks_data.append({
                "id": block.id,
                "title": block.title,
                "description": block.description,
                "start_time": block.start_time.isoformat(),
                "end_time": block.end_time.isoformat(),
                "duration_minutes": (block.end_time - block.start_time).total_seconds() / 60,
                "calendar_source": block.calendar_source
            })
        
        return {
            "time_blocks": blocks_data,
            "date": target_date.date().isoformat(),
            "total_blocks": len(blocks_data)
        }
        
    except Exception as e:
        logger.error(f"Error creating time blocks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create time blocks"
        )

@router.get("/calendar/availability")
async def get_availability(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get user availability within date range"""
    try:
        from datetime import datetime
        from app.services.calendar_service import get_calendar_service
        
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        
        calendar_service = get_calendar_service(task_service)
        availability = await calendar_service.get_availability(current_user.id, start, end)
        
        return {
            "availability": availability,
            "period": {
                "start": start.isoformat(),
                "end": end.isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting availability: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get availability"
        )

@router.post("/calendar/suggest-schedule")
async def suggest_optimal_schedule(
    request: dict,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Suggest optimal schedule for given tasks"""
    try:
        from app.services.calendar_service import get_calendar_service
        
        task_ids = request.get("task_ids", [])
        if not task_ids:
            # Use all pending/in-progress tasks
            pending_tasks = await task_service.get_tasks_by_status(current_user.id, "pending")
            in_progress_tasks = await task_service.get_tasks_by_status(current_user.id, "in_progress")
            tasks = pending_tasks + in_progress_tasks
        else:
            # Get specific tasks
            tasks = []
            for task_id in task_ids:
                task = await task_service.get_task_by_id(task_id, current_user.id)
                if task:
                    tasks.append(task)
        
        calendar_service = get_calendar_service(task_service)
        schedule_suggestion = await calendar_service.suggest_optimal_schedule(current_user.id, tasks)
        
        return schedule_suggestion
        
    except Exception as e:
        logger.error(f"Error suggesting schedule: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to suggest schedule"
        )

# Task tracking endpoints
@router.post("/{task_id}/track", response_model=TaskTrackingResponse)
async def track_task(
    task_id: str,
    request: TaskTrackingRequest,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Start/pause/stop task tracking"""
    try:
        task = None
        
        if request.action == TaskTrackingAction.START:
            task = await task_service.start_task_tracking(task_id, current_user.id)
        elif request.action == TaskTrackingAction.PAUSE:
            task = await task_service.pause_task_tracking(task_id, current_user.id)
        elif request.action == TaskTrackingAction.STOP:
            task = await task_service.stop_task_tracking(task_id, current_user.id)
        elif request.action == TaskTrackingAction.RESUME:
            # Resume is same as start for now
            task = await task_service.start_task_tracking(task_id, current_user.id)
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found or tracking action failed"
            )
        
        return TaskTrackingResponse(
            task_id=task_id,
            action=request.action,
            timestamp=datetime.utcnow(),
            duration=task.time_tracked,
            is_active=task.is_active,
            total_time=task.time_tracked or 0
        )
        
    except Exception as e:
        logger.error(f"Error tracking task {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update task tracking"
        )

@router.get("/active", response_model=List[TaskInDB])
async def get_active_tasks(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):
    """Get currently active/tracked tasks"""
    tasks = await task_service.get_active_tasks(current_user.id)
    return tasks

# Analytics endpoints
@router.get("/analytics/patterns")
async def get_task_patterns(
    current_user: UserInDB = Depends(get_current_user),
    ai_task_service: AITaskService = Depends(get_ai_task_service)
):
    """Get AI analysis of user's task patterns"""
    try:
        analysis = await ai_task_service.analyze_task_patterns(current_user.id)
        return analysis
    except Exception as e:
        logger.error(f"Error analyzing task patterns: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to analyze task patterns"
        )

# Notification endpoints
@router.post("/{task_id}/send-reminder")
async def send_task_reminder(
    task_id: str,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    email_service = Depends(get_email_service)
):
    """Send email reminder for a specific task"""
    try:
        task = await task_service.get_task_by_id(task_id, current_user.id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        success = await email_service.send_task_reminder(
            user=current_user,
            tasks=[task],
            message=f"Reminder for your task: {task.title}"
        )
        
        return {"success": success, "message": "Reminder sent" if success else "Failed to send reminder"}
        
    except Exception as e:
        logger.error(f"Error sending task reminder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send task reminder"
        )

@router.post("/send-daily-summary")
async def send_daily_summary(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    email_service = Depends(get_email_service)
):
    """Send daily task summary email"""
    try:
        # Get statistics and tasks for summary
        stats = await task_service.get_task_statistics(current_user.id)
        upcoming_tasks = await task_service.get_upcoming_tasks(current_user.id, days=1)
        overdue_tasks = await task_service.get_overdue_tasks(current_user.id)
        
        # Add today's completed tasks count
        from datetime import datetime
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Get tasks completed today (simplified - in real scenario, would filter by completed_at)
        completed_today = await task_service.get_tasks_by_status(current_user.id, TaskStatus.COMPLETED)
        
        enhanced_stats = {
            **stats,
            "completed_today": len([t for t in completed_today if t.completed_at and t.completed_at >= today_start]),
            "active_tasks": len(await task_service.get_active_tasks(current_user.id))
        }
        
        success = await email_service.send_daily_summary(
            user=current_user,
            stats=enhanced_stats,
            upcoming_tasks=upcoming_tasks,
            overdue_tasks=overdue_tasks
        )
        
        return {"success": success, "message": "Daily summary sent" if success else "Failed to send summary"}
        
    except Exception as e:
        logger.error(f"Error sending daily summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send daily summary"
        )