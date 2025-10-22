from fastapi import APIRouter, HTTPException, status, UploadFile, File, Body, Depends
from app.core.database import get_mongo_client
from app.core.config import settings
from app.models.user import UserInDB
from app.api.auth import get_current_user
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

# Import the intelligent chat router
from app.api.v1.endpoints.intelligent_chat import router as intelligent_chat_router

# Import ChatService and models for conversation management
from app.services.chat_service import ChatService
from app.database.mongodb import get_database
from app.models.chat import ConversationCreate, ConversationInDB, MessageInDB

class MessageModel(BaseModel):
    id: str = Field(default_factory=lambda: str(int(datetime.utcnow().timestamp() * 1000)))
    type: str = 'user'
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    attachments: Optional[List[str]] = []

class ChatResponseModel(BaseModel):
    message: MessageModel
    suggestions: Optional[List[str]] = []

router = APIRouter()

# Dependencies
def get_chat_service():
    database = get_database()
    return ChatService(database)

# Include the intelligent chat router
router.include_router(intelligent_chat_router)

@router.post("/message", response_model=ChatResponseModel)
async def send_message(
    request: MessageModel = Body(...),
    current_user: UserInDB = Depends(get_current_user)
):
    # Simulate intent recognition and response
    response_content = f"I understand you want to: '{request.content}'. This is a simulated response."
    response_message = MessageModel(
        id=str(int(datetime.utcnow().timestamp() * 1000)),
        type='assistant',
        content=response_content,
        timestamp=datetime.utcnow(),
        attachments=[]
    )
    return ChatResponseModel(message=response_message, suggestions=["Would you like to add this as a task?"])

@router.get("/history", response_model=List[MessageModel])
async def get_chat_history(
    limit: int = 50,
    current_user: UserInDB = Depends(get_current_user)
):
    # Simulate chat history for this user
    return [
        MessageModel(
            id="1",
            type="assistant",
            content="Hello! I'm AURA, your AI assistant. How can I help you today?",
            timestamp=datetime.utcnow(),
            attachments=[]
        )
    ]

@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def clear_chat_history(current_user: UserInDB = Depends(get_current_user)):
    # Simulate clearing chat history for this user only
    return None

@router.post("/voice-to-text")
async def process_voice_input(audio: UploadFile = File(...)):
    # Simulate voice-to-text
    return {"text": "Simulated voice transcription."}

@router.post("/image-to-text")
async def process_image_input(image: UploadFile = File(...)):
    # Simulate OCR
    return {"text": "Simulated OCR result."}


# Conversation Management Endpoints
@router.post("/conversations", response_model=ConversationInDB)
async def create_conversation(
    conversation: ConversationCreate,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Create a new conversation."""
    try:
        created_conversation = await chat_service.create_conversation(
            conversation, current_user.id
        )
        return created_conversation
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create conversation: {str(e)}"
        )


@router.get("/conversations", response_model=List[ConversationInDB])
async def get_conversations(
    skip: int = 0,
    limit: int = 50,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get user's conversations."""
    try:
        conversations = await chat_service.get_user_conversations(
            current_user.id, skip, limit
        )
        return conversations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch conversations: {str(e)}"
        )


@router.get("/conversations/{conversation_id}", response_model=ConversationInDB)
async def get_conversation(
    conversation_id: str,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get a specific conversation."""
    try:
        conversation = await chat_service.get_conversation_by_id(
            conversation_id, current_user.id
        )
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        return conversation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch conversation: {str(e)}"
        )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Delete a conversation."""
    try:
        success = await chat_service.delete_conversation(
            conversation_id, current_user.id
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete conversation: {str(e)}"
        )


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageInDB])
async def get_conversation_messages(
    conversation_id: str,
    skip: int = 0,
    limit: int = 100,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get messages for a conversation."""
    try:
        messages = await chat_service.get_conversation_messages(
            conversation_id, current_user.id, skip, limit
        )
        return messages
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch messages: {str(e)}"
        )


@router.get("/conversations/search", response_model=List[ConversationInDB])
async def search_conversations(
    q: str,
    limit: int = 20,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Search user's conversations."""
    try:
        conversations = await chat_service.search_conversations(
            current_user.id, q, limit
        )
        return conversations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search conversations: {str(e)}"
        )


@router.delete("/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_message(
    message_id: str,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Delete a message."""
    try:
        success = await chat_service.delete_message(message_id, current_user.id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )
        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete message: {str(e)}"
        )


@router.get("/messages/search", response_model=List[MessageInDB])
async def search_messages(
    q: str,
    conversation_id: Optional[str] = None,
    limit: int = 50,
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Search messages."""
    try:
        messages = await chat_service.search_messages(
            current_user.id, q, conversation_id, limit
        )
        return messages
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search messages: {str(e)}"
        )


@router.get("/statistics")
async def get_chat_statistics(
    current_user: UserInDB = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get chat statistics for the user."""
    try:
        # Use the optimized statistics method from ChatService
        statistics = await chat_service.get_chat_statistics(current_user.id)
        return statistics
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch statistics: {str(e)}"
        )
