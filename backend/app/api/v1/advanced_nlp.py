"""
Advanced Natural Language Processing API endpoints for AURA
Provides conversational AI, multi-turn dialogue, and voice command processing
"""

from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

from app.services.advanced_nlp_service import (
    AdvancedNLPService, 
    get_advanced_nlp_service,
    ConversationIntent,
    ConversationState
)
from app.services.ai_service import get_ai_service
from app.services.task_service import get_task_service
from app.models.user import UserInDB
from app.core.deps import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/nlp", tags=["Natural Language Processing"])

# Request/Response Models

class NLPRequest(BaseModel):
    """Natural language processing request"""
    text: str = Field(..., description="User input text to process")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

class ConversationContinueRequest(BaseModel):
    """Continue conversation request"""
    response: str = Field(..., description="User response to continue conversation")
    conversation_id: str = Field(..., description="Conversation ID")

class VoiceProcessingResponse(BaseModel):
    """Voice command processing response"""
    transcribed_text: str
    confidence: float
    intent: ConversationIntent
    entities: Dict[str, Any]
    response_audio_url: Optional[str] = None
    visual_feedback: Optional[Dict[str, Any]] = None

class NLPAnalysisResponse(BaseModel):
    """NLP analysis response"""
    intent: ConversationIntent
    confidence: float
    entities: Dict[str, Any]
    response_text: str
    follow_up_questions: List[str]
    suggested_actions: List[Dict[str, Any]]
    requires_clarification: bool
    context_update: Optional[Dict[str, Any]] = None
    conversation_id: Optional[str] = None

class ConversationPatternsResponse(BaseModel):
    """User conversation patterns analysis"""
    most_common_intents: Dict[str, int]
    preferred_task_attributes: Dict[str, Any]
    communication_style: Dict[str, Any]
    time_patterns: Dict[str, Any]
    clarity_score: float
    conversation_efficiency: float

class ConversationHistoryResponse(BaseModel):
    """User's conversation history"""
    conversations: List[Dict[str, Any]]
    total_conversations: int
    active_conversations: int
    average_session_length: float

# API Endpoints

@router.post("/process", response_model=NLPAnalysisResponse)
async def process_natural_language(
    request: NLPRequest,
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Process natural language input with advanced conversation management
    
    This endpoint provides sophisticated natural language understanding with:
    - Intent classification and entity extraction
    - Multi-turn conversation context
    - Intelligent clarification questions
    - Contextual task management
    """
    try:
        # Process the natural language input
        nlp_response = await nlp_service.process_natural_language(
            user_input=request.text,
            user_id=current_user.id,
            conversation_id=request.conversation_id
        )
        
        # Get conversation context for ID
        context = nlp_service.active_conversations.get(
            request.conversation_id or f"{current_user.id}_{datetime.now().timestamp()}"
        )
        
        return NLPAnalysisResponse(
            intent=nlp_response.intent,
            confidence=nlp_response.confidence,
            entities=nlp_response.entities.__dict__,
            response_text=nlp_response.response_text,
            follow_up_questions=nlp_response.follow_up_questions,
            suggested_actions=nlp_response.suggested_actions,
            requires_clarification=nlp_response.requires_clarification,
            context_update=nlp_response.context_update,
            conversation_id=context.conversation_id if context else None
        )
        
    except Exception as e:
        logger.error(f"Error processing natural language: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/voice/process", response_model=VoiceProcessingResponse)
async def process_voice_command(
    audio_file: UploadFile = File(..., description="Audio file containing voice command"),
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Process voice commands with speech-to-text and natural language understanding
    
    Features:
    - Speech-to-text conversion
    - Voice command intent recognition
    - Audio response generation
    - Visual feedback for voice interactions
    """
    try:
        # Validate audio file
        if not audio_file.content_type or not audio_file.content_type.startswith('audio/'):
            raise HTTPException(status_code=400, detail="Invalid audio file format")
        
        # Read audio data
        audio_data = await audio_file.read()
        
        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="Empty audio file")
        
        # Process voice command
        voice_result = await nlp_service.process_voice_command(
            audio_data=audio_data,
            user_id=current_user.id
        )
        
        return VoiceProcessingResponse(
            transcribed_text=voice_result.transcribed_text,
            confidence=voice_result.confidence,
            intent=voice_result.intent,
            entities=voice_result.entities.__dict__,
            response_audio_url=voice_result.response_audio_url,
            visual_feedback=voice_result.visual_feedback
        )
        
    except Exception as e:
        logger.error(f"Error processing voice command: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conversation/continue", response_model=NLPAnalysisResponse)
async def continue_conversation(
    request: ConversationContinueRequest,
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Continue an ongoing multi-turn conversation
    
    Handles:
    - Clarification responses
    - Detail collection in multi-step processes
    - Confirmation/rejection of proposed actions
    - Context-aware follow-up interactions
    """
    try:
        # Continue the conversation
        nlp_response = await nlp_service.continue_conversation(
            user_response=request.response,
            conversation_id=request.conversation_id
        )
        
        return NLPAnalysisResponse(
            intent=nlp_response.intent,
            confidence=nlp_response.confidence,
            entities=nlp_response.entities.__dict__,
            response_text=nlp_response.response_text,
            follow_up_questions=nlp_response.follow_up_questions,
            suggested_actions=nlp_response.suggested_actions,
            requires_clarification=nlp_response.requires_clarification,
            context_update=nlp_response.context_update,
            conversation_id=request.conversation_id
        )
        
    except Exception as e:
        logger.error(f"Error continuing conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation/patterns", response_model=ConversationPatternsResponse)
async def analyze_conversation_patterns(
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Analyze user's conversation patterns and communication preferences
    
    Provides insights into:
    - Most common interaction intents
    - Task creation preferences and patterns
    - Communication style analysis
    - Temporal usage patterns
    - Conversation efficiency metrics
    """
    try:
        patterns = await nlp_service.analyze_conversation_patterns(current_user.id)
        
        if "error" in patterns:
            raise HTTPException(status_code=500, detail=patterns["error"])
        
        return ConversationPatternsResponse(**patterns)
        
    except Exception as e:
        logger.error(f"Error analyzing conversation patterns: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation/history")
async def get_conversation_history(
    limit: int = 50,
    offset: int = 0,
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Get user's conversation history with pagination
    
    Returns:
    - Recent conversations with context
    - Conversation summaries and outcomes
    - Usage statistics and metrics
    """
    try:
        # Get user's conversations
        user_conversations = [
            {
                "conversation_id": conv.conversation_id,
                "start_time": conv.conversation_history[0]["timestamp"] if conv.conversation_history else None,
                "last_interaction": conv.last_interaction,
                "current_intent": conv.current_intent,
                "state": conv.state,
                "message_count": len(conv.conversation_history),
                "summary": f"Conversation about {conv.current_intent}" if conv.current_intent else "General conversation"
            }
            for conv in nlp_service.active_conversations.values()
            if conv.user_id == current_user.id
        ]
        
        # Apply pagination
        total_conversations = len(user_conversations)
        paginated_conversations = user_conversations[offset:offset + limit]
        
        # Calculate metrics
        active_conversations = len([
            conv for conv in nlp_service.active_conversations.values()
            if conv.user_id == current_user.id and conv.state != ConversationState.COMPLETED
        ])
        
        average_session_length = sum(
            len(conv.conversation_history) 
            for conv in nlp_service.active_conversations.values()
            if conv.user_id == current_user.id and conv.conversation_history
        ) / max(total_conversations, 1)
        
        return ConversationHistoryResponse(
            conversations=paginated_conversations,
            total_conversations=total_conversations,
            active_conversations=active_conversations,
            average_session_length=average_session_length
        )
        
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/conversation/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Delete a specific conversation and its context
    """
    try:
        # Check if conversation exists and belongs to user
        conversation = nlp_service.active_conversations.get(conversation_id)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        if conversation.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Delete the conversation
        del nlp_service.active_conversations[conversation_id]
        
        return {"message": "Conversation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/intents", response_model=Dict[str, List[str]])
async def get_supported_intents():
    """
    Get list of supported conversation intents and their descriptions
    """
    try:
        intents_info = {
            ConversationIntent.CREATE_TASK: [
                "Create new tasks and reminders",
                "Example: 'Create a task to review project documents'"
            ],
            ConversationIntent.UPDATE_TASK: [
                "Modify existing tasks",
                "Example: 'Change the deadline of my presentation task'"
            ],
            ConversationIntent.DELETE_TASK: [
                "Remove or complete tasks",
                "Example: 'Delete the completed grocery shopping task'"
            ],
            ConversationIntent.LIST_TASKS: [
                "View current tasks and schedule",
                "Example: 'Show me my tasks for today'"
            ],
            ConversationIntent.SCHEDULE_TASK: [
                "Schedule tasks at specific times",
                "Example: 'Schedule a meeting for tomorrow at 3 PM'"
            ],
            ConversationIntent.SET_REMINDER: [
                "Set up reminders and notifications",
                "Example: 'Remind me to call mom at 6 PM'"
            ],
            ConversationIntent.GET_STATUS: [
                "Get productivity status and progress",
                "Example: 'How am I doing with my tasks today?'"
            ],
            ConversationIntent.PRODUCTIVITY_QUERY: [
                "Ask about productivity insights and tips",
                "Example: 'How can I be more productive?'"
            ],
            ConversationIntent.GOAL_SETTING: [
                "Set and track goals and objectives",
                "Example: 'I want to set a goal to exercise 3 times a week'"
            ],
            ConversationIntent.TIME_MANAGEMENT: [
                "Get help with time management and scheduling",
                "Example: 'When do I have free time this week?'"
            ],
            ConversationIntent.GENERAL_CHAT: [
                "General conversation and help",
                "Example: 'What can you help me with?'"
            ]
        }
        
        return {intent.value: info for intent, info in intents_info.items()}
        
    except Exception as e:
        logger.error(f"Error getting supported intents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def nlp_health_check():
    """Health check endpoint for NLP service"""
    try:
        return {
            "status": "healthy",
            "service": "Advanced NLP Service",
            "features": [
                "Natural Language Understanding",
                "Multi-turn Conversations",
                "Voice Command Processing",
                "Entity Extraction",
                "Intent Classification",
                "Conversation Analytics"
            ],
            "timestamp": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")

# Utility endpoints for development and testing

@router.post("/debug/analyze-text")
async def debug_analyze_text(
    request: NLPRequest,
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """
    Debug endpoint to analyze text without creating conversation context
    """
    try:
        # Extract entities
        entities = await nlp_service._extract_entities(
            request.text, 
            nlp_service.active_conversations.get("debug", None)
        )
        
        # Classify intent
        intent, confidence = await nlp_service._classify_intent_with_context(
            request.text,
            nlp_service.active_conversations.get("debug", None),
            entities
        )
        
        return {
            "text": request.text,
            "intent": intent,
            "confidence": confidence,
            "entities": entities.__dict__,
            "analysis": {
                "word_count": len(request.text.split()),
                "character_count": len(request.text),
                "has_question": "?" in request.text,
                "has_time_reference": bool(entities.time_expressions),
                "has_priority_indicator": bool(entities.priority)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in debug analyze: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_nlp_statistics(
    current_user: UserInDB = Depends(get_current_user),
    nlp_service: AdvancedNLPService = Depends(lambda: get_advanced_nlp_service(
        get_ai_service(), get_task_service()
    ))
):
    """Get NLP service usage statistics"""
    try:
        total_conversations = len(nlp_service.active_conversations)
        user_conversations = len([
            conv for conv in nlp_service.active_conversations.values()
            if conv.user_id == current_user.id
        ])
        
        return {
            "total_active_conversations": total_conversations,
            "user_conversations": user_conversations,
            "supported_intents": len(ConversationIntent),
            "conversation_states": len(ConversationState),
            "service_uptime": "Active",
            "last_updated": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error getting NLP statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))