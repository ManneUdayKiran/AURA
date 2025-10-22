from fastapi import APIRouter
from app.api import auth, tasks, chat, predictive_analytics
from app.api.v1 import smart_reminders, productivity_heatmaps, task_orchestrator, advanced_nlp, ai

api_router = APIRouter()

# Include all routers with their prefixes
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(ai.router, tags=["ai"])
api_router.include_router(smart_reminders.router, tags=["smart-reminders"])
api_router.include_router(productivity_heatmaps.router, tags=["productivity-heatmaps"])
api_router.include_router(task_orchestrator.router, tags=["task-orchestrator"])
api_router.include_router(predictive_analytics.router, tags=["predictive-analytics"])
api_router.include_router(advanced_nlp.router, tags=["advanced-nlp"])

# Health check endpoint
@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "AURA backend is running"}