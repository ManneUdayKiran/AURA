"""AI Status endpoint for checking AI service availability."""
from fastapi import APIRouter, Depends
from typing import Dict, Any
from app.services.ai_service import get_ai_service, AIService

router = APIRouter()

@router.get("/status")
async def get_ai_status(ai_service: AIService = Depends(get_ai_service)) -> Dict[str, Any]:
    """Get AI service status and availability."""
    
    status = {
        "ai_services": {
            "groq": {
                "available": ai_service.is_groq_available(),
                "model": "openai/gpt-oss-20b" if ai_service.is_groq_available() else None,
                "description": "Ultra-fast AI with GPT OSS 20B via Groq - Lightning speed responses"
            },
            "openai": {
                "available": ai_service.is_openai_available(),
                "model": "gpt-3.5-turbo" if ai_service.is_openai_available() else None,
                "description": "Fast and reliable AI with GPT-3.5-turbo"
            },
            "fallback": {
                "available": True,
                "model": "local-assistant",
                "description": "Intelligent local assistant with productivity guidance"
            }
        },
        "current_mode": "local_assistant",  # Will be updated based on available services
        "capabilities": [
            "Task management guidance",
            "Productivity tips and strategies", 
            "Schedule planning assistance",
            "Goal setting and tracking",
            "Workflow optimization suggestions",
            "Time management advice"
        ],
        "features": {
            "conversational_ai": ai_service.is_groq_available() or ai_service.is_openai_available(),
            "local_assistance": True,
            "task_guidance": True,
            "productivity_coaching": True
        }
    }
    
    # Determine current mode
    if ai_service.is_groq_available():
        status["current_mode"] = "advanced_ai"
        status["capabilities"].extend([
            "Ultra-fast AI responses (Groq speed)",
            "Advanced natural language understanding",
            "Complex reasoning and problem solving",
            "Creative assistance and brainstorming",
            "Detailed explanations and analysis"
        ])
    elif ai_service.is_openai_available():
        status["current_mode"] = "standard_ai"
        status["capabilities"].extend([
            "Natural language conversations",
            "Question answering and explanations", 
            "Basic reasoning and assistance"
        ])
    
    return status

@router.get("/test")
async def test_ai_services(ai_service: AIService = Depends(get_ai_service)) -> Dict[str, Any]:
    """Test AI services connectivity (for admin/debugging)."""
    
    test_results = {
        "groq": {
            "configured": ai_service.is_groq_available(),
            "status": "not_tested"
        },
        "openai": {
            "configured": ai_service.is_openai_available(), 
            "status": "not_tested"
        },
        "fallback": {
            "configured": True,
            "status": "available"
        }
    }
    
    # Test Groq if configured
    if ai_service.is_groq_available():
        try:
            test_response = await ai_service._call_groq_enhanced(
                [{"role": "user", "content": "test"}], "test_user", 0.7
            )
            test_results["groq"]["status"] = "working" if test_response else "failed"
        except Exception as e:
            test_results["groq"]["status"] = f"error: {str(e)[:100]}"
    
    # Test OpenAI if configured  
    if ai_service.is_openai_available():
        try:
            test_response = await ai_service._call_openai([{"role": "user", "content": "test"}])
            test_results["openai"]["status"] = "working" if test_response else "failed"
        except Exception as e:
            test_results["openai"]["status"] = f"error: {str(e)[:100]}"
    
    return test_results