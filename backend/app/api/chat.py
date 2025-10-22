from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
import logging

from app.models.chat import (
    ConversationCreate, ConversationUpdate, ConversationInDB,
    MessageCreate, MessageInDB, ChatRequest, ChatResponse
)
from app.models.user import UserInDB
from app.services.chat_service import ChatService
from app.services.ai_service import AIService
from app.database.mongodb import get_database
from app.api.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

# Dependency to get chat service
def get_chat_service():
    database = get_database()
    return ChatService(database)

# Dependency to get AI service
async def get_ai_service():
    from app.services.ai_service import ai_service
    return ai_service

# Conversation endpoints
@router.post("/conversations", response_model=ConversationInDB)
async def create_conversation(
    conversation_data: ConversationCreate,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Create a new conversation"""
    try:
        conversation = await chat_service.create_conversation(conversation_data, current_user.id)
        return conversation
    except Exception as e:
        logger.error(f"Create conversation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create conversation"
        )

@router.get("/conversations", response_model=List[ConversationInDB])
async def get_conversations(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get user's conversations"""
    conversations = await chat_service.get_user_conversations(
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return conversations

@router.get("/conversations/search", response_model=List[ConversationInDB])
async def search_conversations(
    q: str = Query(..., description="Search term"),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Search user's conversations"""
    conversations = await chat_service.search_conversations(current_user.id, q, limit)
    return conversations

@router.get("/conversations/{conversation_id}", response_model=ConversationInDB)
async def get_conversation(
    conversation_id: str,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get a specific conversation"""
    conversation = await chat_service.get_conversation_by_id(conversation_id, current_user.id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    return conversation

@router.put("/conversations/{conversation_id}", response_model=ConversationInDB)
async def update_conversation(
    conversation_id: str,
    conversation_data: ConversationUpdate,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Update a conversation"""
    conversation = await chat_service.update_conversation(conversation_id, conversation_data, current_user.id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    return conversation

@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Delete a conversation"""
    success = await chat_service.delete_conversation(conversation_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    return {"message": "Conversation deleted successfully"}

# Message endpoints
@router.post("/conversations/{conversation_id}/messages", response_model=MessageInDB)
async def create_message(
    conversation_id: str,
    message_data: MessageCreate,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Create a new message in a conversation"""
    # Ensure conversation exists and belongs to user
    conversation = await chat_service.get_conversation_by_id(conversation_id, current_user.id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    # Set conversation_id in message data
    message_data.conversation_id = conversation_id
    
    try:
        message = await chat_service.create_message(message_data, current_user.id)
        return message
    except Exception as e:
        logger.error(f"Create message error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create message"
        )

@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageInDB])
async def get_conversation_messages(
    conversation_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get messages for a conversation"""
    # Ensure conversation exists and belongs to user
    conversation = await chat_service.get_conversation_by_id(conversation_id, current_user.id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    messages = await chat_service.get_conversation_messages(
        conversation_id=conversation_id,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return messages

@router.delete("/messages/{message_id}")
async def delete_message(
    message_id: str,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Delete a message"""
    success = await chat_service.delete_message(message_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return {"message": "Message deleted successfully"}

# Chat functionality  
@router.post("/", response_model=ChatResponse)
async def chat_with_ai(
    chat_request: ChatRequest,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """Chat with AI assistant"""
    try:
        # Get conversation history if conversation_id is provided
        conversation_history = []
        if chat_request.conversation_id:
            messages = await chat_service.get_conversation_messages(
                chat_request.conversation_id, 
                current_user.id, 
                limit=10  # Last 10 messages for context
            )
            conversation_history = [
                {
                    "role": "assistant" if msg.role == "assistant" else "user",
                    "content": msg.content
                }
                for msg in messages
            ]
        
        # Get AI response
        from app.core.config import settings
        ai_response = await ai_service.chat_completion(
            message=chat_request.message,
            conversation_history=conversation_history,
            model=settings.DEFAULT_AI_MODEL,
            max_tokens=settings.MAX_AI_TOKENS,
            temperature=settings.AI_TEMPERATURE,
            user_name=current_user.full_name
        )
        
        # Create response
        response = ChatResponse(
            message=ai_response["message"],
            conversation_id=chat_request.conversation_id,
            metadata={
                "model": ai_response["model"],
                "processing_time": ai_response["processing_time"],
                "tokens_used": ai_response.get("tokens_used", 0),
                "user_id": current_user.id,
                "success": ai_response["success"]
            }
        )
        
        # If this is a new conversation, create it and save messages
        if chat_request.conversation_id:
            # Save user message
            from app.models.chat import MessageCreate, MessageRole
            user_message = MessageCreate(
                content=chat_request.message,
                message_type=chat_request.message_type,
                role=MessageRole.USER,
                conversation_id=chat_request.conversation_id
            )
            await chat_service.create_message(user_message, current_user.id)
            
            # Save AI response
            ai_message = MessageCreate(
                content=ai_response["message"],
                role=MessageRole.ASSISTANT,
                conversation_id=chat_request.conversation_id,
                metadata=response.metadata
            )
            await chat_service.create_message(ai_message, current_user.id)
        
        return response
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Chat processing failed"
        )

@router.get("/messages/search", response_model=List[MessageInDB])
async def search_messages(
    q: str = Query(..., description="Search term"),
    conversation_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Search messages"""
    messages = await chat_service.search_messages(
        user_id=current_user.id,
        search_term=q,
        conversation_id=conversation_id,
        limit=limit
    )
    return messages

@router.get("/messages/recent", response_model=List[MessageInDB])
async def get_recent_messages(
    limit: int = Query(10, ge=1, le=50),
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get recent messages across all conversations"""
    messages = await chat_service.get_recent_messages(current_user.id, limit)
    return messages

@router.get("/statistics")
async def get_chat_statistics(
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get user's chat statistics"""
    stats = await chat_service.get_chat_statistics(current_user.id)
    return stats