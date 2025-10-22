"""Enhanced chat endpoint with intelligent task creation."""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
import logging

from app.models.chat import ChatRequest, ChatResponse
from app.models.user import UserInDB
from app.services.ai_service import get_ai_service, AIService
from app.services.task_extraction_service import TaskExtractionService
from app.services.chat_service import ChatService
from app.database.mongodb import get_database
from app.api.auth import get_current_user
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Dependencies
def get_chat_service():
    database = get_database()
    return ChatService(database)

async def get_task_extraction_service(ai_service: AIService = Depends(get_ai_service)):
    return TaskExtractionService(ai_service)

@router.post("/intelligent", response_model=ChatResponse)
async def intelligent_chat(
    chat_request: ChatRequest,
    current_user: UserInDB = Depends(get_current_user),
    ai_service: AIService = Depends(get_ai_service),
    task_service: TaskExtractionService = Depends(get_task_extraction_service),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Enhanced chat with intelligent task extraction and conversation memory."""
    try:
        import time
        start_time = time.time()
        
        # Get conversation history for context
        conversation_history = []
        if chat_request.conversation_id:
            messages = await chat_service.get_conversation_messages(
                chat_request.conversation_id, 
                current_user.id, 
                limit=10
            )
            conversation_history = [
                {
                    "role": "assistant" if msg.role == "assistant" else "user",
                    "content": msg.content
                }
                for msg in messages
            ]
        
        # Extract task information from user message
        task_extracted_info = task_service.extract_task_info(
            chat_request.message, 
            chat_request.conversation_id
        )
        
        # Extract calendar event information from user message
        from app.services.event_extraction_service import EventExtractionService
        event_extraction_service = EventExtractionService(ai_service)
        event_extracted_info = event_extraction_service.extract_event_info(
            chat_request.message,
            chat_request.conversation_id
        )
        
        # Handle task creation workflow
        if task_extracted_info.get("is_task_request"):
            response_message = await _handle_task_workflow(
                task_extracted_info, 
                chat_request, 
                current_user, 
                task_service,
                ai_service,
                conversation_history
            )
        # Handle calendar event creation workflow
        elif event_extracted_info.get("is_calendar_request"):
            response_message = await _handle_calendar_workflow(
                event_extracted_info,
                chat_request,
                current_user,
                event_extraction_service,
                ai_service,
                conversation_history
            )
        else:
            # Regular chat response
            ai_response = await ai_service.chat_completion(
                message=chat_request.message,
                conversation_history=conversation_history,
                model=settings.DEFAULT_AI_MODEL,
                temperature=settings.AI_TEMPERATURE,
                user_name=current_user.full_name
            )
            response_message = ai_response["message"]
        
        processing_time = time.time() - start_time
        
        # Create response
        response = ChatResponse(
            message=response_message,
            conversation_id=chat_request.conversation_id,
            metadata={
                "model": "enhanced-aura",
                "processing_time": processing_time,
                "user_id": current_user.id,
                "success": True,
                "provider": "groq-enhanced",
                "features_used": (
                    ["task_extraction", "conversation_memory"] if task_extracted_info.get("is_task_request") 
                    else ["calendar_extraction", "conversation_memory"] if event_extracted_info.get("is_calendar_request")
                    else ["standard_chat"]
                )
            }
        )
        
        # Save conversation if needed
        if chat_request.conversation_id:
            await _save_conversation_messages(
                chat_request, 
                response_message, 
                current_user, 
                chat_service, 
                response.metadata
            )
        
        return response
        
    except Exception as e:
        logger.error(f"Intelligent chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Enhanced chat processing failed"
        )

async def _handle_task_workflow(
    extracted_info: Dict[str, Any],
    chat_request: ChatRequest,
    current_user: UserInDB,
    task_service: TaskExtractionService,
    ai_service: AIService,
    conversation_history: list
) -> str:
    """Handle the intelligent task creation workflow."""
    
    if extracted_info.get("needs_clarification"):
        # Ask for missing information
        return await task_service.generate_clarification_response(
            extracted_info, 
            chat_request.conversation_id
        )
    else:
        # All information available - create task and confirm
        try:
            # Import required modules
            from app.services.task_service import TaskService
            from app.models.task import TaskCreate, TaskSource, TaskPriority, TaskStatus
            from app.database.mongodb import get_database
            from datetime import datetime, timedelta
            
            # Create task service instance
            database = get_database()
            task_srv = TaskService(database)
            
            # Convert extracted info to TaskCreate model
            task_data_dict = task_service.create_task_from_extracted_info(extracted_info)
            
            # Parse due_date string to datetime if provided
            due_date = None
            if task_data_dict.get("due_date"):
                try:
                    # Handle different date formats
                    due_date_str = task_data_dict["due_date"]
                    if due_date_str.lower() == "tomorrow":
                        due_date = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)
                    elif due_date_str.lower() == "today":
                        due_date = datetime.now().replace(hour=23, minute=59, second=59, microsecond=0)
                    elif due_date_str.lower() == "next week":
                        due_date = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=7)
                    else:
                        # Try to parse as date string
                        due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
                except Exception as date_error:
                    logger.warning(f"Could not parse due_date '{due_date_str}': {date_error}")
                    due_date = None
            
            # Map priority string to enum
            priority_mapping = {
                "low": TaskPriority.LOW,
                "medium": TaskPriority.MEDIUM,
                "high": TaskPriority.HIGH,
                "urgent": TaskPriority.HIGH  # Map urgent to high
            }
            
            priority = priority_mapping.get(
                task_data_dict.get("priority", "medium").lower(), 
                TaskPriority.MEDIUM
            )
            
            # Create TaskCreate object
            task_create = TaskCreate(
                title=task_data_dict.get("title", "AI Generated Task"),
                description=task_data_dict.get("description"),
                priority=priority,
                status=TaskStatus.PENDING,
                due_date=due_date,
                tags=task_data_dict.get("tags", []),
                source=TaskSource.AI_GENERATED,
                ai_context=f"Created from message: {chat_request.message}"
            )
            
            # Create the task
            created_task = await task_srv.create_task(task_create, current_user.id)
            
            # Format due date for display
            due_display = "Not specified"
            if created_task.due_date:
                due_display = created_task.due_date.strftime("%B %d, %Y")
            
            return f"""Perfect! I've successfully created your task:

📝 **{created_task.title}**
⚡ Priority: {created_task.priority.value.title()}
📅 Due Date: {due_display}
🏷️ Tags: {', '.join(created_task.tags) if created_task.tags else 'None'}

Your task has been added to your task management system! You can view and manage it in the Tasks section. Is there anything else you'd like me to help you with?"""
        
        except Exception as e:
            import traceback
            logger.error(f"Task creation failed: {e}")
            logger.error(f"Full traceback: {traceback.format_exc()}")
            
            # Extract basic info for fallback message
            title = extracted_info.get('title', 'your task')
            priority = extracted_info.get('priority', 'medium')
            due_date = extracted_info.get('due_date', 'not specified')
            
            return f"""I detected that you want to create this task:

📝 Title: {title}
⚡ Priority: {priority}
📅 Due Date: {due_date}

However, I'm having trouble saving it to your task system right now. Please try creating this task manually in the Tasks section, or let me know if you'd like to try again."""

async def _save_conversation_messages(
    chat_request: ChatRequest,
    response_message: str,
    current_user: UserInDB,
    chat_service: ChatService,
    metadata: Dict[str, Any]
):
    """Save user message and AI response to conversation."""
    try:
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
            content=response_message,
            role=MessageRole.ASSISTANT,
            conversation_id=chat_request.conversation_id,
            metadata=metadata
        )
        await chat_service.create_message(ai_message, current_user.id)
        
    except Exception as e:
        logger.error(f"Failed to save conversation messages: {e}")
        # Don't fail the whole request if saving fails


async def _handle_calendar_workflow(
    extracted_info: Dict[str, Any],
    chat_request: ChatRequest,
    current_user: UserInDB,
    event_extraction_service,
    ai_service: AIService,
    conversation_history: list
) -> str:
    """Handle the calendar event creation workflow."""
    try:
        from app.services.event_service import EventService
        from app.models.calendar import EventCreate
        from datetime import datetime
        from app.database.mongodb import get_database
        
        # Create event service with database instance
        database = get_database()
        event_service = EventService(database)
        
        # Parse the date string to datetime
        start_date = None
        if extracted_info.get("start_date"):
            try:
                date_str = extracted_info["start_date"]
                # Handle different date formats
                if isinstance(date_str, str):
                    # Try ISO format first
                    try:
                        start_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    except ValueError:
                        # Try common date formats
                        from dateutil.parser import parse
                        start_date = parse(date_str)
                elif isinstance(date_str, datetime):
                    start_date = date_str
            except Exception as date_error:
                logger.warning(f"Could not parse date '{extracted_info.get('start_date')}': {date_error}")
        
        # Determine event type
        event_type = extracted_info.get("event_type", "reminder")
        
        # Handle birthday reminders specifically
        if event_type == "birthday" or "birthday" in extracted_info.get("title", "").lower():
            person_name = extracted_info.get("person_name", "Someone")
            if not person_name or person_name == "Someone":
                # Try to extract from title
                title = extracted_info.get("title", "")
                if "birthday" in title.lower():
                    # Extract name from title like "birthday reminder on 8 October 2025"
                    person_name = "Birthday Reminder"
            
            created_events = await event_service.create_birthday_reminder(
                user_id=str(current_user.id),
                person_name=person_name,
                birthday_date=start_date,
                notes=f"Created from conversation: {chat_request.message}"
            )
            created_event = created_events[0] if created_events else None
        else:
            # Create general event
            event_data = {
                "title": extracted_info.get("title", "Calendar Event"),
                "description": extracted_info.get("description", "Created from AI conversation"),
                "start_date": start_date,
                "event_type": event_type,
                "priority": extracted_info.get("priority", "medium"),
                "created_by": str(current_user.id),
                "conversation_id": chat_request.conversation_id
            }
            
            # Remove None values
            event_data = {k: v for k, v in event_data.items() if v is not None}
            
            event_create = EventCreate(**event_data)
            created_event = await event_service.create_event(event_create)
        
        if created_event:
            # Format date for display
            date_display = "Not specified"
            if start_date:
                date_display = start_date.strftime("%B %d, %Y at %I:%M %p")
            elif extracted_info.get("start_date"):
                date_display = str(extracted_info["start_date"])
            
            event_type_text = "birthday reminder" if event_type == "birthday" else "calendar event"
            
            return f"""Perfect! I've successfully created your {event_type_text}:

📅 **{extracted_info.get('title', 'Calendar Event')}**
🗓️ Date: {date_display}
📋 Type: {event_type.title()}
⚡ Priority: {extracted_info.get('priority', 'medium').title()}

Your {event_type_text} has been added to your calendar! You can view and manage it in the Calendar section. Is there anything else you'd like me to help you with?"""
        else:
            return f"I understood you wanted to create a {event_type_text}, but encountered an issue. Could you try rephrasing your request?"
            
    except Exception as e:
        import traceback
        logger.error(f"Calendar event creation failed: {e}")
        logger.error(f"Full traceback: {traceback.format_exc()}")
        
        # Extract basic info for fallback message
        title = extracted_info.get('title', 'calendar event')
        event_type = extracted_info.get('event_type', 'reminder')
        date = extracted_info.get('start_date', 'not specified')
        
        # Clean up event type display
        clean_event_type = str(event_type).replace("EventType.", "").lower() if hasattr(event_type, 'name') else str(event_type).lower()
        
        return f"""I detected that you want to create this {clean_event_type}:

📅 Title: {title}
🗓️ Date: {date}
📋 Type: {clean_event_type}

However, I'm having trouble saving it to your calendar right now. Please try creating this event manually in the Calendar section, or let me know if you'd like to try again."""