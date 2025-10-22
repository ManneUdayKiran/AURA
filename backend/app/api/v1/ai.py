"""AI router for AI-related endpoints."""
from fastapi import APIRouter
from app.api.v1.endpoints import ai_status, intelligent_chat

router = APIRouter()

# Include AI status endpoints
router.include_router(ai_status.router, prefix="/ai", tags=["ai"])

# Include intelligent chat endpoints
router.include_router(intelligent_chat.router, prefix="/chat", tags=["intelligent-chat"])