from typing import Optional, List
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING, ASCENDING
from bson import ObjectId
import logging

from app.models.task import TaskInDB, TaskCreate, TaskUpdate, TaskStatus, TaskPriority

logger = logging.getLogger(__name__)

def convert_objectid_to_string(doc):
    """Convert MongoDB ObjectId fields to strings for Pydantic models"""
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
        # Also set id field for frontend compatibility
        doc["id"] = doc["_id"]
    return doc

class TaskService:
    def __init__(self, database):
        self.database = database
        self.collection = database.tasks
    
    def _convert_object_ids(self, document: dict) -> dict:
        """Convert MongoDB ObjectIds to strings for Pydantic models"""
        if document is None:
            return None
        
        # Convert _id to string and also add as id field for frontend
        if "_id" in document:
            document["_id"] = str(document["_id"])
            # Ensure id field exists for frontend compatibility
            document["id"] = document["_id"]
        
        return document

    async def create_task(self, task_data: TaskCreate, user_id: str) -> TaskInDB:
        """Create a new task"""
        task_doc = {
            **task_data.dict(),
            "user_id": user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "completed_at": None
        }

        result = await self.collection.insert_one(task_doc)
        task_doc["_id"] = result.inserted_id  # Keep ObjectId for converter
        convert_objectid_to_string(task_doc)  # Properly convert with id field
        
        created_task = TaskInDB(**task_doc)
        
        logger.info(f"Created task: {task_data.title} for user {user_id}")
        
        # Automatically send SMS notification for high-priority tasks
        if task_data.priority == TaskPriority.HIGH:
            try:
                from app.services.task_notification_service import TaskNotificationService
                notification_service = TaskNotificationService(self.database)
                await notification_service.send_high_priority_notifications(user_id)
                logger.info(f"Sent SMS notification for high-priority task: {task_data.title}")
            except Exception as e:
                logger.error(f"Failed to send SMS notification for high-priority task: {e}")
        
        return created_task

    async def get_task_by_id(self, task_id: str, user_id: str) -> Optional[TaskInDB]:
        """Get task by ID (only if it belongs to the user)"""
        try:
            task_doc = await self.collection.find_one({
                "_id": ObjectId(task_id),
                "user_id": user_id
            })
            if task_doc:
                convert_objectid_to_string(task_doc)
                return TaskInDB(**task_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting task {task_id}: {e}")
            return None

    async def get_user_tasks(self, 
                           user_id: str,
                           skip: int = 0,
                           limit: int = 100,
                           status: Optional[TaskStatus] = None,
                           priority: Optional[TaskPriority] = None,
                           due_date_from: Optional[datetime] = None,
                           due_date_to: Optional[datetime] = None) -> List[TaskInDB]:
        """Get user's tasks with optional filters"""
        try:
            query = {"user_id": user_id}
            
            if status:
                query["status"] = status
            if priority:
                query["priority"] = priority
            if due_date_from and due_date_to:
                query["due_date"] = {"$gte": due_date_from, "$lte": due_date_to}
            elif due_date_from:
                query["due_date"] = {"$gte": due_date_from}
            elif due_date_to:
                query["due_date"] = {"$lte": due_date_to}

            cursor = self.collection.find(query).skip(skip).limit(limit).sort("created_at", DESCENDING)
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            
            return tasks
        except Exception as e:
            logger.error(f"Error getting tasks for user {user_id}: {e}")
            return []

    async def update_task(self, task_id: str, task_data: TaskUpdate, user_id: str) -> Optional[TaskInDB]:
        """Update task (only if it belongs to the user)"""
        try:
            # Get original task to compare changes
            original_task = await self.get_task_by_id(task_id, user_id)
            if not original_task:
                return None
            
            update_data = task_data.dict(exclude_unset=True)
            if not update_data:
                return original_task

            update_data["updated_at"] = datetime.utcnow()

            # Handle status change to completed
            if update_data.get("status") == TaskStatus.COMPLETED:
                update_data["completed_at"] = datetime.utcnow()
                update_data["is_active"] = False  # Stop tracking when completed
            elif update_data.get("status") in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
                update_data["completed_at"] = None

            result = await self.collection.update_one(
                {"_id": ObjectId(task_id), "user_id": user_id},
                {"$set": update_data}
            )

            if result.modified_count:
                updated_task = await self.get_task_by_id(task_id, user_id)
                
                # Check if task priority changed to HIGH or if task is now overdue
                priority_changed_to_high = (
                    update_data.get("priority") == TaskPriority.HIGH and 
                    original_task.priority != TaskPriority.HIGH
                )
                
                # Send SMS notifications for priority changes or overdue status
                if priority_changed_to_high or updated_task.priority == TaskPriority.HIGH:
                    try:
                        from app.services.task_notification_service import TaskNotificationService
                        notification_service = TaskNotificationService(self.database)
                        
                        if priority_changed_to_high:
                            await notification_service.send_high_priority_notifications(user_id)
                            logger.info(f"Sent SMS notification for task priority change to HIGH: {updated_task.title}")
                        
                        # Check if task is now overdue and send notification
                        if (updated_task.due_date and 
                            updated_task.due_date < datetime.utcnow() and 
                            updated_task.status not in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]):
                            await notification_service.send_overdue_notifications(user_id)
                            logger.info(f"Sent SMS notification for overdue task: {updated_task.title}")
                            
                    except Exception as e:
                        logger.error(f"Failed to send SMS notification for task update: {e}")
                
                return updated_task
            return None
        except Exception as e:
            logger.error(f"Error updating task {task_id}: {e}")
            return None

    async def delete_task(self, task_id: str, user_id: str) -> bool:
        """Delete task (only if it belongs to the user)"""
        try:
            # Validate ObjectId format
            if not ObjectId.is_valid(task_id):
                logger.error(f"Invalid ObjectId format for task_id: {task_id}")
                return False
                
            result = await self.collection.delete_one({
                "_id": ObjectId(task_id),
                "user_id": user_id
            })
            
            if result.deleted_count > 0:
                logger.info(f"Successfully deleted task {task_id} for user {user_id}")
                return True
            else:
                logger.warning(f"No task found with id {task_id} for user {user_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting task {task_id}: {e}")
            return False

    async def search_tasks(self, 
                         user_id: str,
                         search_term: str,
                         limit: int = 20) -> List[TaskInDB]:
        """Search user's tasks by title, description, or tags"""
        try:
            query = {
                "user_id": user_id,
                "$or": [
                    {"title": {"$regex": search_term, "$options": "i"}},
                    {"description": {"$regex": search_term, "$options": "i"}},
                    {"tags": {"$in": [search_term]}}
                ]
            }
            
            cursor = self.collection.find(query).limit(limit).sort("created_at", DESCENDING)
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            
            return tasks
        except Exception as e:
            logger.error(f"Error searching tasks for user {user_id}: {e}")
            return []

    async def get_overdue_tasks(self, user_id: str) -> List[TaskInDB]:
        """Get user's overdue tasks"""
        try:
            query = {
                "user_id": user_id,
                "status": {"$ne": "completed"},  # Use string instead of enum
                "due_date": {"$exists": True, "$ne": "", "$lt": datetime.utcnow().strftime('%Y-%m-%d')}  # Use snake_case to match frontend
            }
            
            cursor = self.collection.find(query).sort("due_date", ASCENDING)
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            
            return tasks
        except Exception as e:
            logger.error(f"Error getting overdue tasks for user {user_id}: {e}")
            return []

    async def get_upcoming_tasks(self, user_id: str, days: int = 7) -> List[TaskInDB]:
        """Get user's upcoming tasks (due within specified days)"""
        try:
            end_date = datetime.utcnow() + timedelta(days=days)
            query = {
                "user_id": user_id,
                "status": {"$ne": TaskStatus.COMPLETED},
                "due_date": {
                    "$gte": datetime.utcnow(),
                    "$lte": end_date
                }
            }
            
            cursor = self.collection.find(query).sort("due_date", ASCENDING)
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            
            return tasks
        except Exception as e:
            logger.error(f"Error getting upcoming tasks for user {user_id}: {e}")
            return []

    async def get_tasks_by_status(self, user_id: str, status: TaskStatus) -> List[TaskInDB]:
        """Get user's tasks by status"""
        try:
            query = {"user_id": user_id, "status": status}
            cursor = self.collection.find(query).sort("created_at", DESCENDING)
            
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            
            return tasks
        except Exception as e:
            logger.error(f"Error getting tasks by status for user {user_id}: {e}")
            return []

    async def get_tasks_by_priority(self, user_id: str, priority: TaskPriority) -> List[TaskInDB]:
        """Get user's tasks by priority"""
        try:
            query = {"user_id": user_id, "priority": priority}
            cursor = self.collection.find(query).sort("due_date", ASCENDING)
            
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            
            return tasks
        except Exception as e:
            logger.error(f"Error getting tasks by priority for user {user_id}: {e}")
            return []

    async def count_tasks_by_status(self, user_id: str) -> dict:
        """Count user's tasks by status"""
        try:
            pipeline = [
                {"$match": {"user_id": user_id}},
                {"$group": {"_id": "$status", "count": {"$sum": 1}}}
            ]
            
            result = {}
            async for doc in self.collection.aggregate(pipeline):
                result[doc["_id"]] = doc["count"]
            
            return result
        except Exception as e:
            logger.error(f"Error counting tasks by status for user {user_id}: {e}")
            return {}

    async def get_task_statistics(self, user_id: str) -> dict:
        """Get comprehensive task statistics for user"""
        try:
            total_tasks = await self.collection.count_documents({"user_id": user_id})
            completed_tasks = await self.collection.count_documents({
                "user_id": user_id, 
                "status": TaskStatus.COMPLETED
            })
            pending_tasks = await self.collection.count_documents({
                "user_id": user_id, 
                "status": TaskStatus.PENDING
            })
            in_progress_tasks = await self.collection.count_documents({
                "user_id": user_id, 
                "status": TaskStatus.IN_PROGRESS
            })
            overdue_tasks = await self.collection.count_documents({
                "user_id": user_id,
                "status": {"$ne": TaskStatus.COMPLETED},
                "due_date": {"$lt": datetime.utcnow()}
            })
            
            # Calculate completion rate
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            # Calculate average completion time (in hours)
            completed_with_times = []
            async for task in self.collection.find({
                "user_id": user_id,
                "status": TaskStatus.COMPLETED,
                "completed_at": {"$exists": True},
                "created_at": {"$exists": True}
            }):
                if task.get("completed_at") and task.get("created_at"):
                    completion_time = (task["completed_at"] - task["created_at"]).total_seconds() / 3600  # hours
                    completed_with_times.append(completion_time)
            
            average_completion_time = sum(completed_with_times) / len(completed_with_times) if completed_with_times else 0
            
            # Calculate productivity score (based on completion rate and timeliness)
            productivity_score = completion_rate
            if total_tasks > 0:
                on_time_completion_rate = ((completed_tasks - overdue_tasks) / total_tasks * 100) if completed_tasks > overdue_tasks else 0
                productivity_score = (completion_rate * 0.7) + (on_time_completion_rate * 0.3)
            
            return {
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "pending_tasks": pending_tasks,
                "in_progress_tasks": in_progress_tasks,
                "overdue_tasks": overdue_tasks,
                "completion_rate": round(completion_rate, 2),
                "average_completion_time": round(average_completion_time, 2),
                "productivity_score": round(productivity_score, 2)
            }
        except Exception as e:
            logger.error(f"Error getting task statistics for user {user_id}: {e}")
            return {
                "total_tasks": 0,
                "completed_tasks": 0,
                "pending_tasks": 0,
                "in_progress_tasks": 0,
                "overdue_tasks": 0,
                "completion_rate": 0,
                "average_completion_time": 0,
                "productivity_score": 0
            }

    async def start_task_tracking(self, task_id: str, user_id: str) -> Optional[TaskInDB]:
        """Start time tracking for a task"""
        try:
            # Stop any other active tasks first
            await self.collection.update_many(
                {"user_id": user_id, "is_active": True},
                {"$set": {"is_active": False, "paused_at": datetime.utcnow()}}
            )
            
            # Start tracking this task
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id), "user_id": user_id},
                {
                    "$set": {
                        "is_active": True,
                        "started_at": datetime.utcnow(),
                        "paused_at": None,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            if result.modified_count:
                return await self.get_task_by_id(task_id, user_id)
            return None
        except Exception as e:
            logger.error(f"Error starting task tracking {task_id}: {e}")
            return None

    async def pause_task_tracking(self, task_id: str, user_id: str) -> Optional[TaskInDB]:
        """Pause time tracking for a task"""
        try:
            task = await self.get_task_by_id(task_id, user_id)
            if not task or not task.is_active:
                return None
            
            # Calculate session duration
            session_duration = 0
            if task.started_at:
                session_duration = int((datetime.utcnow() - task.started_at).total_seconds() / 60)
            
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id), "user_id": user_id},
                {
                    "$set": {
                        "is_active": False,
                        "paused_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    },
                    "$inc": {"time_tracked": session_duration}
                }
            )
            
            if result.modified_count:
                return await self.get_task_by_id(task_id, user_id)
            return None
        except Exception as e:
            logger.error(f"Error pausing task tracking {task_id}: {e}")
            return None

    async def stop_task_tracking(self, task_id: str, user_id: str) -> Optional[TaskInDB]:
        """Stop time tracking for a task"""
        try:
            task = await self.get_task_by_id(task_id, user_id)
            if not task:
                return None
            
            # Calculate session duration if task was active
            session_duration = 0
            if task.is_active and task.started_at:
                session_duration = int((datetime.utcnow() - task.started_at).total_seconds() / 60)
            
            total_time = (task.time_tracked or 0) + session_duration
            
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id), "user_id": user_id},
                {
                    "$set": {
                        "is_active": False,
                        "paused_at": datetime.utcnow(),
                        "time_tracked": total_time,
                        "actual_duration": total_time,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            if result.modified_count:
                return await self.get_task_by_id(task_id, user_id)
            return None
        except Exception as e:
            logger.error(f"Error stopping task tracking {task_id}: {e}")
            return None

    async def get_active_tasks(self, user_id: str) -> List[TaskInDB]:
        """Get currently active/tracked tasks for user"""
        try:
            cursor = self.collection.find({"user_id": user_id, "is_active": True})
            tasks = []
            async for task_doc in cursor:
                convert_objectid_to_string(task_doc)
                tasks.append(TaskInDB(**task_doc))
            return tasks
        except Exception as e:
            logger.error(f"Error getting active tasks for user {user_id}: {e}")
            return []


# Global task service instance
task_service_instance = None

def get_task_service() -> TaskService:
    """Get the task service instance for dependency injection"""
    global task_service_instance
    if task_service_instance is None:
        # This would normally be injected from the main app
        # For now, we'll need to initialize it when the database is available
        from app.core.database import database
        task_service_instance = TaskService(database)
    return task_service_instance