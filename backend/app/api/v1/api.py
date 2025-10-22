from fastapi import APIRouter
from app.api.v1.endpoints import (
    tasks, 
    chat, 
    ai_status, 
    calendar,
    tutor,
    productivity_heatmaps,
    reminders,
    task_orchestrator,
    user_profile,
    task_notifications
)
from app.api.v1.endpoints import documents_simple as documents
from app.api import auth as auth
from app.api import debug
from app.api.endpoints import courses

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(user_profile.router, prefix="/user-profile", tags=["User Profile"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(task_notifications.router, prefix="/task-notifications", tags=["Task Notifications"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(ai_status.router, prefix="/ai", tags=["AI Status"])
api_router.include_router(calendar.router, prefix="/calendar", tags=["Calendar"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])

# Add missing endpoints that were causing 404 errors
api_router.include_router(tutor.router, prefix="/tutor", tags=["AI Tutor"])
api_router.include_router(productivity_heatmaps.router, prefix="/productivity-heatmaps", tags=["Productivity"])
api_router.include_router(reminders.router, prefix="/reminders", tags=["Reminders"])
api_router.include_router(task_orchestrator.router, prefix="/task-orchestrator", tags=["Task Orchestrator"])

# Course recommendation endpoints
api_router.include_router(courses.router, tags=["Courses"])

# Debug endpoints (remove in production)
api_router.include_router(debug.router, prefix="/debug", tags=["Debug"])
