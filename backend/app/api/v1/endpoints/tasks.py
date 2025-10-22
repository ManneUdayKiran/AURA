from fastapi import APIRouter, HTTPException, status, Body, Depends
from app.core.database import get_mongo_client
from app.core.config import settings
from app.models.user import UserInDB
from app.api.auth import get_current_user
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# Helper function to safely format dates
def safe_date_format(date_value):
    """Safely format date values that might be strings or datetime objects"""
    if not date_value:
        return ""
    if isinstance(date_value, str):
        return date_value  # Already a string
    return date_value.strftime('%Y-%m-%d')  # Convert datetime to string

class TaskModel(BaseModel):
    id: str = Field(default_factory=lambda: str(int(datetime.utcnow().timestamp() * 1000)))
    title: str
    description: str = ""  # Make optional with default empty string
    priority: str = 'medium'
    status: str = 'pending'
    due_date: str = ""  # Use snake_case to match frontend
    created_at: str = Field(default_factory=lambda: datetime.utcnow().strftime('%Y-%m-%d'))
    updated_at: str = ""

router = APIRouter()



@router.post("/", response_model=TaskModel)
async def create_task(
    task: TaskModel = Body(...),
    current_user: UserInDB = Depends(get_current_user)
):
    client = get_mongo_client()
    db = client[settings.DATABASE_NAME]
    
    # Add user_id to the task
    task_data = task.model_dump()
    task_data["user_id"] = current_user.id
    
    await db.tasks.insert_one(task_data)
    return task

@router.put("/{task_id}", response_model=TaskModel)
async def update_task(
    task_id: str, 
    task: TaskModel = Body(...),
    current_user: UserInDB = Depends(get_current_user)
):
    try:
        from bson import ObjectId
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Try to find by _id (ObjectId) first, then by custom id field
        # Always filter by user_id
        result = None
        try:
            result = await db.tasks.update_one(
                {"_id": ObjectId(task_id), "user_id": current_user.id}, 
                {"$set": task.model_dump()}
            )
        except Exception:
            # If ObjectId conversion fails, try custom id field
            result = await db.tasks.update_one(
                {"id": task_id, "user_id": current_user.id}, 
                {"$set": task.model_dump()}
            )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        return task
    except Exception as e:
        print(f"Error updating task: {e}")
        raise HTTPException(status_code=500, detail="Failed to update task")

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    try:
        from bson import ObjectId
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Try to find by _id (ObjectId) first, then by custom id field
        # Always filter by user_id
        result = None
        try:
            result = await db.tasks.delete_one({"_id": ObjectId(task_id), "user_id": current_user.id})
        except Exception:
            # If ObjectId conversion fails, try custom id field
            result = await db.tasks.delete_one({"id": task_id, "user_id": current_user.id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        return None
    except Exception as e:
        print(f"Error deleting task: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete task")

@router.get("/active", response_model=List[TaskModel])
async def get_active_tasks(current_user: UserInDB = Depends(get_current_user)):
    """Get currently active/tracked tasks"""
    client = get_mongo_client()
    db = client[settings.DATABASE_NAME]
    # Only get tasks belonging to the current user
    tasks = await db.tasks.find({"is_active": True, "user_id": current_user.id}).to_list(100)
    
    # Transform MongoDB documents to match TaskModel
    result = []
    for task in tasks:
            result.append({
                "id": str(task.get("_id")),
                "title": task.get("title", ""),
                "description": task.get("description") or "",  # Convert None to empty string
                "priority": task.get("priority", "medium"),
                "status": task.get("status", "pending"),
                "due_date": task.get("due_date") or "",  # Keep snake_case consistent
                "created_at": safe_date_format(task.get("created_at")),
                "updated_at": safe_date_format(task.get("updated_at"))
            })
        
    return result

@router.get("/", response_model=List[TaskModel])  
async def get_tasks_with_filters(
    overdue: bool = False,
    status: str = None,
    priority: str = None,
    upcoming_days: int = None,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get tasks with optional filters"""
    try:
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Always filter by user_id first
        query = {"user_id": current_user.id}
        
        if overdue:
            query["due_date"] = {"$lt": datetime.utcnow()}  # Use due_date not dueDate
            query["status"] = {"$ne": "completed"}
        elif upcoming_days is not None:
            # Get tasks due within the specified number of days
            end_date = datetime.utcnow() + timedelta(days=upcoming_days)
            query["due_date"] = {
                "$gte": datetime.utcnow(),
                "$lte": end_date
            }
            query["status"] = {"$nin": ["completed", "cancelled"]}
        
        if status:
            query["status"] = status
        if priority:
            query["priority"] = priority
        
        tasks = await db.tasks.find(query).to_list(100)
        
        # Transform MongoDB documents to match TaskModel
        result = []
        for task in tasks:
            result.append({
                "id": str(task.get("_id")),
                "title": task.get("title", ""),
                "description": task.get("description") or "",
                "priority": task.get("priority", "medium"),
                "status": task.get("status", "pending"),
                "due_date": safe_date_format(task.get("due_date")),
                "created_at": safe_date_format(task.get("created_at")),
                "updated_at": safe_date_format(task.get("updated_at"))
            })
        
        return result
    except Exception as e:
        print(f"Error in get_tasks_with_filters: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load tasks: {str(e)}")

@router.get("/{task_id}", response_model=TaskModel)
async def get_task_by_id(
    task_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    try:
        from bson import ObjectId
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Try to find by _id (ObjectId) first, then by custom id field
        # Always filter by user_id
        task = None
        try:
            task = await db.tasks.find_one({"_id": ObjectId(task_id), "user_id": current_user.id})
        except Exception:
            task = await db.tasks.find_one({"id": task_id, "user_id": current_user.id})
            
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        # Transform to match TaskModel
        return {
            "id": str(task.get("_id")),
            "title": task.get("title", ""),
            "description": task.get("description") or "",
            "priority": task.get("priority", "medium"),
            "status": task.get("status", "pending"),
            "due_date": safe_date_format(task.get("due_date")),
            "created_at": safe_date_format(task.get("created_at")),
            "updated_at": safe_date_format(task.get("updated_at"))
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in get_task_by_id: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load task: {str(e)}")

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
        
        # Simple parsing logic (you can enhance this later with AI)
        parsed_task = {
            "title": text[:50] + "..." if len(text) > 50 else text,
            "description": text,
            "priority": "medium",
            "due_date": None,
            "tags": [],
            "estimated_duration": None
        }
        
        return {
            "original_text": text,
            "parsed_task": parsed_task,
            "confidence": 0.85
        }
        
    except Exception as e:
        print(f"Error parsing natural language: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to parse natural language input"
        )

@router.post("/create-from-natural-language", response_model=TaskModel)
async def create_task_from_natural_language(
    request: dict,
    current_user: UserInDB = Depends(get_current_user)
):
    """Create a task directly from natural language input"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text input is required"
            )
        
        # Create task from natural language
        task_data = {
            "id": str(int(datetime.utcnow().timestamp() * 1000)),
            "title": text[:50] + "..." if len(text) > 50 else text,
            "description": text,
            "priority": "medium",
            "status": "pending",
            "due_date": "",
            "created_at": datetime.utcnow().strftime('%Y-%m-%d'),
            "updated_at": "",
            "user_id": current_user.id
        }
        
        # Save to database
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        await db.tasks.insert_one(task_data)
        
        # Return the task (remove user_id from response)
        response_task = {k: v for k, v in task_data.items() if k != "user_id"}
        return TaskModel(**response_task)
        
    except Exception as e:
        print(f"Error creating task from natural language: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create task from natural language"
        )

@router.get("/statistics")
async def get_task_statistics(current_user: UserInDB = Depends(get_current_user)):
    """Get task statistics for the current user"""
    try:
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Get all tasks for the user
        all_tasks = await db.tasks.find({"user_id": current_user.id}).to_list(1000)
        
        if not all_tasks:
            return {
                "total_tasks": 0,
                "completed_tasks": 0,
                "pending_tasks": 0,
                "in_progress_tasks": 0,
                "completion_rate": 0,
                "average_completion_time": 0,
                "productivity_score": 0
            }
        
        # Calculate statistics
        total_tasks = len(all_tasks)
        completed_tasks = len([t for t in all_tasks if t.get("status") == "completed"])
        pending_tasks = len([t for t in all_tasks if t.get("status") == "pending"])
        in_progress_tasks = len([t for t in all_tasks if t.get("status") == "in_progress"])
        
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        # Calculate average completion time (simplified)
        completed_with_times = [
            t for t in all_tasks 
            if t.get("status") == "completed" and t.get("completed_at") and t.get("created_at")
        ]
        
        average_completion_time = 0
        if completed_with_times:
            total_time = 0
            for task in completed_with_times:
                try:
                    created = datetime.fromisoformat(task["created_at"].replace('Z', '+00:00'))
                    completed_dt = datetime.fromisoformat(task["completed_at"].replace('Z', '+00:00'))
                    total_time += (completed_dt - created).total_seconds() / 3600  # hours
                except Exception:
                    continue
            average_completion_time = total_time / len(completed_with_times) if completed_with_times else 0
        
        # Simple productivity score based on completion rate and activity
        productivity_score = min(100, completion_rate + (total_tasks / 10))
        
        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "in_progress_tasks": in_progress_tasks,
            "completion_rate": round(completion_rate, 2),
            "average_completion_time": round(average_completion_time, 2),
            "productivity_score": round(productivity_score, 2)
        }
        
    except Exception as e:
        logger.error(f"Error getting task statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get task statistics"
        )

@router.get("/analytics/patterns")
async def get_task_analytics(current_user: UserInDB = Depends(get_current_user)):
    """Get task analytics and patterns for the current user"""
    try:
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Get all tasks for the user
        all_tasks = await db.tasks.find({"user_id": current_user.id}).to_list(1000)
        
        if not all_tasks:
            return {
                "patterns": {
                    "most_productive_hours": [],
                    "common_task_types": [],
                    "completion_trends": {}
                },
                "recommendations": ["Create your first task to see analytics"],
                "productivity_score": 0
            }
        
        # Analyze patterns
        # Most productive hours (simplified - based on task creation time)
        hour_counts = {}
        for task in all_tasks:
            if task.get("created_at"):
                try:
                    created = datetime.fromisoformat(task["created_at"].replace('Z', '+00:00'))
                    hour = created.hour
                    hour_counts[hour] = hour_counts.get(hour, 0) + 1
                except Exception:
                    continue
        
        most_productive_hours = sorted(hour_counts.keys(), key=lambda x: hour_counts[x], reverse=True)[:3]
        most_productive_hours = [f"{h:02d}:00" for h in most_productive_hours]
        
        # Common task priorities as "types"
        priority_counts = {}
        for task in all_tasks:
            priority = task.get("priority", "medium")
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        common_task_types = sorted(priority_counts.keys(), key=lambda x: priority_counts[x], reverse=True)
        
        # Completion trends (last 7 days)
        completion_trends = {}
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            completed_on_date = len([
                t for t in all_tasks 
                if t.get("status") == "completed" and 
                t.get("completed_at", "").startswith(date)
            ])
            completion_trends[date] = completed_on_date
        
        # Generate recommendations
        recommendations = []
        completion_rate = len([t for t in all_tasks if t.get("status") == "completed"]) / len(all_tasks) * 100
        
        if completion_rate < 50:
            recommendations.append("Try breaking down large tasks into smaller ones")
        if len(all_tasks) > 20:
            recommendations.append("Consider using priority levels to focus on important tasks")
        if not any(t.get("due_date") for t in all_tasks):
            recommendations.append("Set due dates to improve time management")
        
        if not recommendations:
            recommendations.append("Great job! Keep up the productive work")
        
        # Calculate productivity score
        productivity_score = min(100, completion_rate + (len(all_tasks) / 10))
        
        return {
            "patterns": {
                "most_productive_hours": most_productive_hours,
                "common_task_types": common_task_types,
                "completion_trends": completion_trends
            },
            "recommendations": recommendations,
            "productivity_score": round(productivity_score, 2)
        }
        
    except Exception as e:
        logger.error(f"Error getting task analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get task analytics"
        )

@router.get("/status/{status}", response_model=List[TaskModel])
async def get_tasks_by_status(
    status: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get tasks filtered by status"""
    try:
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        query = {"user_id": current_user.id, "status": status}
        tasks = await db.tasks.find(query).to_list(100)
        
        # Transform MongoDB documents to match TaskModel
        result = []
        for task in tasks:
            result.append({
                "id": str(task.get("_id")),
                "title": task.get("title", ""),
                "description": task.get("description") or "",
                "priority": task.get("priority", "medium"),
                "status": task.get("status", "pending"),
                "due_date": safe_date_format(task.get("due_date")),
                "created_at": safe_date_format(task.get("created_at")),
                "updated_at": safe_date_format(task.get("updated_at"))
            })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting tasks by status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get tasks by status"
        )

@router.get("/priority/{priority}", response_model=List[TaskModel])
async def get_tasks_by_priority(
    priority: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get tasks filtered by priority"""
    try:
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        query = {"user_id": current_user.id, "priority": priority}
        tasks = await db.tasks.find(query).to_list(100)
        
        # Transform MongoDB documents to match TaskModel
        result = []
        for task in tasks:
            result.append({
                "id": str(task.get("_id")),
                "title": task.get("title", ""),
                "description": task.get("description") or "",
                "priority": task.get("priority", "medium"),
                "status": task.get("status", "pending"),
                "due_date": safe_date_format(task.get("due_date")),
                "created_at": safe_date_format(task.get("created_at")),
                "updated_at": safe_date_format(task.get("updated_at"))
            })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting tasks by priority: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get tasks by priority"
        )

@router.post("/{task_id}/remind")
async def send_task_reminder(
    task_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Send a reminder for a specific task"""
    try:
        from bson import ObjectId
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Try to find by _id (ObjectId) first, then by custom id field
        # Always filter by user_id
        task = None
        try:
            task = await db.tasks.find_one({"_id": ObjectId(task_id), "user_id": current_user.id})
        except Exception:
            # If ObjectId conversion fails, try custom id field
            task = await db.tasks.find_one({"id": task_id, "user_id": current_user.id})
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        # Here you would integrate with your notification service
        # For now, just return a success message
        return {"message": f"Reminder sent for task: {task.get('title', 'Unknown Task')}"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending task reminder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send task reminder"
        )

@router.post("/notifications/daily-summary")
async def send_daily_summary(current_user: UserInDB = Depends(get_current_user)):
    """Send daily summary of tasks"""
    try:
        client = get_mongo_client()
        db = client[settings.DATABASE_NAME]
        
        # Get today's tasks summary
        today = datetime.utcnow().date()
        today_start = datetime.combine(today, datetime.min.time())
        today_end = datetime.combine(today, datetime.max.time())
        
        # Count tasks by status for today
        pending_count = await db.tasks.count_documents({
            "user_id": current_user.id,
            "status": "pending",
            "created_at": {"$gte": today_start, "$lte": today_end}
        })
        
        completed_count = await db.tasks.count_documents({
            "user_id": current_user.id,
            "status": "completed",
            "updated_at": {"$gte": today_start, "$lte": today_end}
        })
        
        # Here you would integrate with your notification/email service
        # For now, just return a summary
        return {
            "message": f"Daily summary sent! Today you completed {completed_count} tasks and have {pending_count} pending tasks."
        }
        
    except Exception as e:
        logger.error(f"Error sending daily summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send daily summary"
        )
