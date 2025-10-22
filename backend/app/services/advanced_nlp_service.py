"""
Advanced Natural Language Processing Service for AURA
Provides sophisticated conversational AI, multi-turn dialogue, and context-aware task management
"""

import re
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

from app.services.ai_service import AIService
from app.services.task_service import TaskService
from app.models.task import TaskPriority

logger = logging.getLogger(__name__)

class ConversationIntent(str, Enum):
    """Types of conversation intents"""
    CREATE_TASK = "create_task"
    UPDATE_TASK = "update_task"
    DELETE_TASK = "delete_task"
    LIST_TASKS = "list_tasks"
    SCHEDULE_TASK = "schedule_task"
    SET_REMINDER = "set_reminder"
    GET_STATUS = "get_status"
    PRODUCTIVITY_QUERY = "productivity_query"
    GOAL_SETTING = "goal_setting"
    TIME_MANAGEMENT = "time_management"
    GENERAL_CHAT = "general_chat"
    CLARIFICATION = "clarification"
    MULTI_STEP_TASK = "multi_step_task"

class ConversationState(str, Enum):
    """States of conversation flow"""
    IDLE = "idle"
    AWAITING_CLARIFICATION = "awaiting_clarification"
    COLLECTING_DETAILS = "collecting_details"
    CONFIRMING_ACTION = "confirming_action"
    PROCESSING = "processing"
    COMPLETED = "completed"

@dataclass
class EntityExtraction:
    """Extracted entities from user input"""
    task_title: Optional[str] = None
    task_description: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    duration: Optional[int] = None
    tags: List[str] = None
    person_names: List[str] = None
    locations: List[str] = None
    time_expressions: List[str] = None
    numbers: List[int] = None

@dataclass
class ConversationContext:
    """Context for ongoing conversation"""
    user_id: str
    conversation_id: str
    current_intent: Optional[ConversationIntent] = None
    state: ConversationState = ConversationState.IDLE
    entities: EntityExtraction = None
    pending_task: Optional[Dict] = None
    conversation_history: List[Dict] = None
    last_interaction: datetime = None
    follow_up_questions: List[str] = None
    context_stack: List[Dict] = None
    preferences: Dict[str, Any] = None

@dataclass
class NLPResponse:
    """Response from NLP processing"""
    intent: ConversationIntent
    confidence: float
    entities: EntityExtraction
    response_text: str
    follow_up_questions: List[str]
    suggested_actions: List[Dict[str, Any]]
    requires_clarification: bool
    context_update: Optional[Dict] = None

@dataclass
class VoiceCommand:
    """Voice command processing result"""
    transcribed_text: str
    confidence: float
    intent: ConversationIntent
    entities: EntityExtraction
    response_audio_url: Optional[str] = None
    visual_feedback: Optional[Dict] = None

class AdvancedNLPService:
    """Advanced Natural Language Processing with conversational AI"""
    
    def __init__(self, ai_service: AIService, task_service: TaskService):
        self.ai_service = ai_service
        self.task_service = task_service
        self.active_conversations: Dict[str, ConversationContext] = {}
        self.entity_patterns = self._initialize_entity_patterns()
        self.intent_keywords = self._initialize_intent_keywords()
        
        # Conversation templates
        self.response_templates = self._initialize_response_templates()
        self.clarification_questions = self._initialize_clarification_questions()
    
    def _initialize_entity_patterns(self) -> Dict[str, List[str]]:
        """Initialize regex patterns for entity extraction"""
        return {
            "time_expressions": [
                r"\b(?:today|tomorrow|yesterday)\b",
                r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
                r"\b(?:this|next|last)\s+(?:week|month|year)\b",
                r"\b(?:in\s+)?(?:\d+)\s+(?:minutes?|hours?|days?|weeks?|months?)\b",
                r"\b(?:at\s+)?(?:\d{1,2}):(?:\d{2})\s*(?:am|pm)?\b",
                r"\b(?:by\s+)?(?:\d{1,2}/\d{1,2}(?:/\d{2,4})?)\b",
                r"\b(?:before|after|until)\s+\w+\b"
            ],
            "priority_indicators": [
                r"\b(?:urgent|asap|immediately|critical|high priority)\b",
                r"\b(?:low priority|whenever|not urgent|later)\b",
                r"\b(?:important|medium priority|normal)\b"
            ],
            "duration_indicators": [
                r"\b(?:takes?|will take|needs?|requires?)\s+(?:about\s+)?(?:\d+)\s+(?:minutes?|hours?)\b",
                r"\b(?:quick|fast|short)\s+(?:task|job)\b",
                r"\b(?:long|lengthy|time[- ]consuming)\s+(?:task|job|project)\b"
            ],
            "person_names": [
                r"\b(?:with|for|from|to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b",
                r"\b(?:@|mention|notify|tell)\s+([A-Z][a-z]+)\b"
            ],
            "locations": [
                r"\b(?:at|in|near|from|to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b",
                r"\b(?:office|home|gym|store|restaurant|meeting room)\b"
            ]
        }
    
    def _initialize_intent_keywords(self) -> Dict[ConversationIntent, List[str]]:
        """Initialize keyword patterns for intent classification"""
        return {
            ConversationIntent.CREATE_TASK: [
                "create", "add", "new task", "remind me", "don't forget", "schedule", 
                "I need to", "I have to", "I should", "plan", "organize"
            ],
            ConversationIntent.UPDATE_TASK: [
                "change", "update", "modify", "edit", "reschedule", "move", 
                "postpone", "priority", "deadline"
            ],
            ConversationIntent.DELETE_TASK: [
                "delete", "remove", "cancel", "done with", "completed", 
                "finished", "no longer need"
            ],
            ConversationIntent.LIST_TASKS: [
                "show me", "list", "what do I have", "my tasks", "schedule", 
                "agenda", "todo", "what's next", "upcoming"
            ],
            ConversationIntent.GET_STATUS: [
                "how am I doing", "progress", "status", "summary", 
                "productivity", "performance", "overview"
            ],
            ConversationIntent.PRODUCTIVITY_QUERY: [
                "productive", "efficiency", "time management", "focus", 
                "distraction", "optimize", "improve"
            ],
            ConversationIntent.GOAL_SETTING: [
                "goal", "target", "objective", "aim", "achieve", 
                "accomplish", "milestone", "deadline"
            ],
            ConversationIntent.TIME_MANAGEMENT: [
                "time", "calendar", "availability", "free time", 
                "busy", "schedule", "appointment", "meeting"
            ]
        }
    
    def _initialize_response_templates(self) -> Dict[str, List[str]]:
        """Initialize response templates for different scenarios"""
        return {
            "task_created": [
                "✅ Perfect! I've created the task '{title}' for you.",
                "🎯 Task '{title}' has been added to your list!",
                "👍 Got it! '{title}' is now on your agenda."
            ],
            "need_clarification": [
                "🤔 I need a bit more information. {question}",
                "📝 Could you clarify: {question}",
                "❓ Just to make sure I understand: {question}"
            ],
            "multiple_options": [
                "🎯 I found a few options. Which one did you mean?",
                "🤷 Could you be more specific? I see several possibilities:",
                "📋 Let me clarify - are you referring to:"
            ],
            "task_confirmation": [
                "🔍 Let me confirm: You want me to {action} '{details}'. Is that right?",
                "✨ So you'd like me to {action}. Should I go ahead?",
                "📝 Just to double-check: {action} - correct?"
            ],
            "error_recovery": [
                "😅 I'm not quite sure what you mean. Could you rephrase that?",
                "🤖 I didn't catch that. Can you try a different way?",
                "💭 Hmm, I'm having trouble understanding. Could you be more specific?"
            ],
            "success_feedback": [
                "🎉 All done! Is there anything else I can help you with?",
                "✨ Perfect! Task completed. What's next on your agenda?",
                "👌 Success! Ready for the next challenge?"
            ]
        }
    
    def _initialize_clarification_questions(self) -> Dict[str, List[str]]:
        """Initialize clarification questions for incomplete requests"""
        return {
            "missing_title": [
                "What would you like to call this task?",
                "Could you give me a title for this task?",
                "What should I name this task?"
            ],
            "missing_due_date": [
                "When do you need this completed?",
                "What's the deadline for this task?",
                "By when should this be done?"
            ],
            "missing_priority": [
                "How important is this task? (High, Medium, or Low priority)",
                "What priority should I set for this?",
                "Is this urgent or can it wait?"
            ],
            "ambiguous_time": [
                "Which specific time did you mean?",
                "Could you clarify the exact date and time?",
                "When exactly would you like this scheduled?"
            ],
            "multiple_tasks": [
                "I see multiple tasks here. Should I create them all separately?",
                "Would you like me to break this into separate tasks?",
                "Should these be individual tasks or one combined task?"
            ]
        }
    
    async def process_natural_language(
        self, 
        user_input: str, 
        user_id: str,
        conversation_id: Optional[str] = None
    ) -> NLPResponse:
        """Process natural language input with advanced conversation management"""
        try:
            # Get or create conversation context
            context = await self._get_conversation_context(user_id, conversation_id)
            
            # Update conversation history
            context.conversation_history.append({
                "timestamp": datetime.now(),
                "type": "user_input",
                "content": user_input
            })
            
            # Extract entities from input
            entities = await self._extract_entities(user_input, context)
            
            # Classify intent with context awareness
            intent, confidence = await self._classify_intent_with_context(
                user_input, context, entities
            )
            
            # Process based on conversation state and intent
            response = await self._process_contextual_request(
                user_input, intent, entities, context
            )
            
            # Update conversation context
            context.last_interaction = datetime.now()
            context.current_intent = intent
            context.entities = entities
            
            # Store updated context
            self.active_conversations[context.conversation_id] = context
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing natural language: {e}")
            return NLPResponse(
                intent=ConversationIntent.GENERAL_CHAT,
                confidence=0.1,
                entities=EntityExtraction(),
                response_text="I'm having trouble understanding that. Could you try rephrasing?",
                follow_up_questions=[],
                suggested_actions=[],
                requires_clarification=True
            )
    
    async def process_voice_command(
        self, 
        audio_data: bytes, 
        user_id: str
    ) -> VoiceCommand:
        """Process voice input and return structured command"""
        try:
            # Mock speech-to-text processing (in real implementation, use Azure Speech Services, Google Speech-to-Text, etc.)
            transcribed_text = await self._speech_to_text(audio_data)
            
            if not transcribed_text:
                return VoiceCommand(
                    transcribed_text="",
                    confidence=0.0,
                    intent=ConversationIntent.GENERAL_CHAT,
                    entities=EntityExtraction(),
                    response_audio_url=None
                )
            
            # Process the transcribed text
            nlp_response = await self.process_natural_language(
                transcribed_text, user_id
            )
            
            # Generate audio response (mock URL)
            response_audio_url = await self._text_to_speech(nlp_response.response_text)
            
            return VoiceCommand(
                transcribed_text=transcribed_text,
                confidence=nlp_response.confidence,
                intent=nlp_response.intent,
                entities=nlp_response.entities,
                response_audio_url=response_audio_url,
                visual_feedback={
                    "response_text": nlp_response.response_text,
                    "suggested_actions": nlp_response.suggested_actions
                }
            )
            
        except Exception as e:
            logger.error(f"Error processing voice command: {e}")
            return VoiceCommand(
                transcribed_text="",
                confidence=0.0,
                intent=ConversationIntent.GENERAL_CHAT,
                entities=EntityExtraction(),
                response_audio_url=None
            )
    
    async def continue_conversation(
        self, 
        user_response: str, 
        conversation_id: str
    ) -> NLPResponse:
        """Continue an ongoing conversation with context awareness"""
        try:
            context = self.active_conversations.get(conversation_id)
            if not context:
                return await self.process_natural_language(user_response, "unknown")
            
            # Process response based on current conversation state
            if context.state == ConversationState.AWAITING_CLARIFICATION:
                return await self._handle_clarification_response(user_response, context)
            elif context.state == ConversationState.COLLECTING_DETAILS:
                return await self._handle_detail_collection(user_response, context)
            elif context.state == ConversationState.CONFIRMING_ACTION:
                return await self._handle_confirmation_response(user_response, context)
            else:
                return await self.process_natural_language(
                    user_response, context.user_id, conversation_id
                )
                
        except Exception as e:
            logger.error(f"Error continuing conversation: {e}")
            return NLPResponse(
                intent=ConversationIntent.GENERAL_CHAT,
                confidence=0.1,
                entities=EntityExtraction(),
                response_text="I lost track of our conversation. Could you start over?",
                follow_up_questions=[],
                suggested_actions=[],
                requires_clarification=False
            )
    
    async def analyze_conversation_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze user's conversation patterns and preferences"""
        try:
            # Get conversation history for user
            user_conversations = [
                conv for conv in self.active_conversations.values() 
                if conv.user_id == user_id
            ]
            
            if not user_conversations:
                return {"message": "No conversation history available"}
            
            # Analyze patterns
            patterns = {
                "most_common_intents": await self._analyze_intent_frequency(user_conversations),
                "preferred_task_attributes": await self._analyze_task_preferences(user_conversations),
                "communication_style": await self._analyze_communication_style(user_conversations),
                "time_patterns": await self._analyze_temporal_patterns(user_conversations),
                "clarity_score": await self._calculate_clarity_score(user_conversations),
                "conversation_efficiency": await self._calculate_efficiency_score(user_conversations)
            }
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error analyzing conversation patterns: {e}")
            return {"error": str(e)}
    
    # Helper methods for entity extraction and processing
    
    async def _extract_entities(
        self, 
        text: str, 
        context: ConversationContext
    ) -> EntityExtraction:
        """Extract entities from text with context awareness"""
        entities = EntityExtraction()
        
        # Extract time expressions
        entities.time_expressions = self._extract_time_expressions(text)
        
        # Extract priority indicators
        priority = self._extract_priority(text)
        if priority:
            entities.priority = priority
        
        # Extract task title and description
        entities.task_title, entities.task_description = self._extract_task_content(text)
        
        # Extract duration indicators
        entities.duration = self._extract_duration(text)
        
        # Extract person names
        entities.person_names = self._extract_person_names(text)
        
        # Extract locations
        entities.locations = self._extract_locations(text)
        
        # Extract numbers
        entities.numbers = self._extract_numbers(text)
        
        # Extract tags/categories
        entities.tags = self._extract_tags(text)
        
        # Parse due date from time expressions
        if entities.time_expressions:
            entities.due_date = await self._parse_due_date(entities.time_expressions, context)
        
        return entities
    
    async def _classify_intent_with_context(
        self, 
        text: str, 
        context: ConversationContext,
        entities: EntityExtraction
    ) -> Tuple[ConversationIntent, float]:
        """Classify intent with conversation context"""
        text_lower = text.lower()
        
        # If in middle of conversation, consider context
        if context.state != ConversationState.IDLE:
            if context.current_intent:
                return context.current_intent, 0.9
        
        # Score each intent based on keywords
        intent_scores = {}
        
        for intent, keywords in self.intent_keywords.items():
            score = 0.0
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    score += 1.0
            
            # Normalize by number of keywords
            if keywords:
                intent_scores[intent] = score / len(keywords)
        
        # Apply context boosts
        if context.current_intent and context.current_intent in intent_scores:
            intent_scores[context.current_intent] *= 1.2
        
        # Find highest scoring intent
        if intent_scores:
            best_intent = max(intent_scores.items(), key=lambda x: x[1])
            return best_intent[0], min(best_intent[1], 1.0)
        
        # Default to general chat
        return ConversationIntent.GENERAL_CHAT, 0.3
    
    async def _process_contextual_request(
        self, 
        text: str, 
        intent: ConversationIntent,
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Process request with full context awareness"""
        
        if intent == ConversationIntent.CREATE_TASK:
            return await self._handle_create_task(text, entities, context)
        elif intent == ConversationIntent.LIST_TASKS:
            return await self._handle_list_tasks(text, entities, context)
        elif intent == ConversationIntent.UPDATE_TASK:
            return await self._handle_update_task(text, entities, context)
        elif intent == ConversationIntent.DELETE_TASK:
            return await self._handle_delete_task(text, entities, context)
        elif intent == ConversationIntent.GET_STATUS:
            return await self._handle_status_query(text, entities, context)
        elif intent == ConversationIntent.PRODUCTIVITY_QUERY:
            return await self._handle_productivity_query(text, entities, context)
        else:
            return await self._handle_general_chat(text, entities, context)
    
    async def _handle_create_task(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle task creation with intelligent clarification"""
        
        # Check if we have minimum required information
        missing_info = []
        
        if not entities.task_title:
            missing_info.append("title")
        
        if missing_info:
            # Ask for clarification
            question = self._get_clarification_question(missing_info[0])
            context.state = ConversationState.AWAITING_CLARIFICATION
            context.pending_task = asdict(entities)
            
            return NLPResponse(
                intent=ConversationIntent.CREATE_TASK,
                confidence=0.8,
                entities=entities,
                response_text=question,
                follow_up_questions=[question],
                suggested_actions=[],
                requires_clarification=True,
                context_update={"awaiting": missing_info[0]}
            )
        
        # Create the task
        try:
            # In production, would use: await self.task_service.create_task(task_data)
            # task_data = TaskCreate(
            #     title=entities.task_title,
            #     description=entities.task_description or "",
            #     priority=self._convert_priority(entities.priority),
            #     due_date=entities.due_date,
            #     estimated_duration=entities.duration,
            #     tags=entities.tags or []
            # )
            
            # Use mock task creation for now
            response_text = self._get_random_template("task_created").format(
                title=entities.task_title
            )
            
            context.state = ConversationState.COMPLETED
            
            return NLPResponse(
                intent=ConversationIntent.CREATE_TASK,
                confidence=0.95,
                entities=entities,
                response_text=response_text,
                follow_up_questions=[],
                suggested_actions=[
                    {
                        "type": "view_task",
                        "label": "View Task",
                        "data": {"task_id": "mock_id"}
                    }
                ],
                requires_clarification=False
            )
            
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return NLPResponse(
                intent=ConversationIntent.CREATE_TASK,
                confidence=0.5,
                entities=entities,
                response_text="I had trouble creating that task. Could you try again?",
                follow_up_questions=[],
                suggested_actions=[],
                requires_clarification=False
            )
    
    # Additional helper methods (simplified for brevity)
    
    def _extract_time_expressions(self, text: str) -> List[str]:
        """Extract time-related expressions from text"""
        expressions = []
        for pattern in self.entity_patterns["time_expressions"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            expressions.extend(matches)
        return expressions
    
    def _extract_priority(self, text: str) -> Optional[str]:
        """Extract priority indicators from text"""
        text_lower = text.lower()
        if any(word in text_lower for word in ["urgent", "asap", "critical", "high"]):
            return "high"
        elif any(word in text_lower for word in ["low", "whenever", "later"]):
            return "low"
        return "medium"
    
    def _extract_task_content(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Extract task title and description"""
        # Simple extraction - in production, use more sophisticated NLP
        text = text.strip()
        
        # Remove command words
        command_words = ["create", "add", "new", "task", "remind me", "I need to", "I have to"]
        for word in command_words:
            text = re.sub(rf"\b{word}\b", "", text, flags=re.IGNORECASE).strip()
        
        if not text:
            return None, None
        
        # If text is long, split into title and description
        if len(text) > 50:
            sentences = text.split('.')
            title = sentences[0].strip()
            description = '.'.join(sentences[1:]).strip() if len(sentences) > 1 else None
        else:
            title = text
            description = None
        
        return title, description
    
    def _extract_duration(self, text: str) -> Optional[int]:
        """Extract duration in minutes"""
        duration_pattern = r"(?:takes?|will take|needs?|requires?)\s+(?:about\s+)?(\d+)\s+(minutes?|hours?)"
        match = re.search(duration_pattern, text, re.IGNORECASE)
        
        if match:
            number = int(match.group(1))
            unit = match.group(2).lower()
            
            if "hour" in unit:
                return number * 60
            else:
                return number
        
        return None
    
    def _extract_person_names(self, text: str) -> List[str]:
        """Extract person names from text"""
        # Simplified name extraction
        names = []
        for pattern in self.entity_patterns["person_names"]:
            matches = re.findall(pattern, text)
            names.extend(matches)
        return names
    
    def _extract_locations(self, text: str) -> List[str]:
        """Extract location references"""
        locations = []
        for pattern in self.entity_patterns["locations"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            locations.extend(matches)
        return locations
    
    def _extract_numbers(self, text: str) -> List[int]:
        """Extract numbers from text"""
        numbers = re.findall(r'\b\d+\b', text)
        return [int(n) for n in numbers]
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract hashtags and categories"""
        hashtags = re.findall(r'#(\w+)', text)
        
        # Add category detection based on keywords
        categories = []
        category_keywords = {
            "work": ["work", "office", "meeting", "project", "business"],
            "personal": ["personal", "home", "family", "self"],
            "health": ["health", "exercise", "doctor", "gym", "fitness"],
            "shopping": ["buy", "shop", "store", "purchase", "grocery"]
        }
        
        text_lower = text.lower()
        for category, keywords in category_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                categories.append(category)
        
        return hashtags + categories
    
    def _convert_priority(self, priority_str: Optional[str]) -> TaskPriority:
        """Convert string priority to TaskPriority enum"""
        if not priority_str:
            return TaskPriority.MEDIUM
        
        priority_lower = priority_str.lower()
        if priority_lower in ["high", "urgent", "important"]:
            return TaskPriority.HIGH
        elif priority_lower in ["low", "later"]:
            return TaskPriority.LOW
        else:
            return TaskPriority.MEDIUM
    
    def _get_clarification_question(self, missing_info: str) -> str:
        """Get appropriate clarification question"""
        questions = self.clarification_questions.get(f"missing_{missing_info}", [
            "Could you provide more details about that?"
        ])
        return questions[0] if questions else "Could you provide more details?"
    
    def _get_random_template(self, template_type: str) -> str:
        """Get a random template from the specified type"""
        templates = self.response_templates.get(template_type, [
            "I'll help you with that!"
        ])
        import random
        return random.choice(templates)
    
    # Mock implementations for speech processing
    
    async def _speech_to_text(self, audio_data: bytes) -> str:
        """Mock speech-to-text conversion"""
        # In production, integrate with Azure Speech Services, Google STT, etc.
        return "Create a task to review project documents"
    
    async def _text_to_speech(self, text: str) -> str:
        """Mock text-to-speech conversion"""
        # In production, generate actual audio file
        return f"/api/v1/tts/audio_{hash(text)}.mp3"
    
    # Context management methods
    
    async def _get_conversation_context(
        self, 
        user_id: str, 
        conversation_id: Optional[str] = None
    ) -> ConversationContext:
        """Get or create conversation context"""
        if conversation_id and conversation_id in self.active_conversations:
            return self.active_conversations[conversation_id]
        
        # Create new context
        new_conversation_id = f"{user_id}_{datetime.now().timestamp()}"
        context = ConversationContext(
            user_id=user_id,
            conversation_id=new_conversation_id,
            entities=EntityExtraction(),
            conversation_history=[],
            follow_up_questions=[],
            context_stack=[],
            preferences={}
        )
        
        self.active_conversations[new_conversation_id] = context
        return context
    
    async def _parse_due_date(
        self, 
        time_expressions: List[str], 
        context: ConversationContext
    ) -> Optional[datetime]:
        """Parse due date from time expressions"""
        if not time_expressions:
            return None
        
        # Simple date parsing - in production, use more sophisticated parsing
        now = datetime.now()
        
        for expr in time_expressions:
            expr_lower = expr.lower()
            
            if "today" in expr_lower:
                return now.replace(hour=17, minute=0, second=0, microsecond=0)
            elif "tomorrow" in expr_lower:
                tomorrow = now + timedelta(days=1)
                return tomorrow.replace(hour=17, minute=0, second=0, microsecond=0)
            elif "next week" in expr_lower:
                next_week = now + timedelta(weeks=1)
                return next_week.replace(hour=17, minute=0, second=0, microsecond=0)
        
        return None
    
    # Placeholder methods for conversation handling
    
    async def _handle_clarification_response(
        self, 
        response: str, 
        context: ConversationContext
    ) -> NLPResponse:
        """Handle user response to clarification question"""
        # Implementation for handling clarification responses
        return NLPResponse(
            intent=ConversationIntent.CREATE_TASK,
            confidence=0.8,
            entities=EntityExtraction(),
            response_text="Thanks for the clarification!",
            follow_up_questions=[],
            suggested_actions=[],
            requires_clarification=False
        )
    
    async def _handle_detail_collection(
        self, 
        response: str, 
        context: ConversationContext
    ) -> NLPResponse:
        """Handle collection of additional task details"""
        # Implementation for collecting additional details
        return NLPResponse(
            intent=ConversationIntent.CREATE_TASK,
            confidence=0.8,
            entities=EntityExtraction(),
            response_text="Got it! Any other details?",
            follow_up_questions=[],
            suggested_actions=[],
            requires_clarification=False
        )
    
    async def _handle_confirmation_response(
        self, 
        response: str, 
        context: ConversationContext
    ) -> NLPResponse:
        """Handle user confirmation/rejection of proposed action"""
        response_lower = response.lower()
        
        if any(word in response_lower for word in ["yes", "correct", "right", "ok", "sure"]):
            # Execute the pending action
            return NLPResponse(
                intent=context.current_intent or ConversationIntent.CREATE_TASK,
                confidence=0.95,
                entities=context.entities or EntityExtraction(),
                response_text="Perfect! I've completed that for you.",
                follow_up_questions=[],
                suggested_actions=[],
                requires_clarification=False
            )
        else:
            # Cancel or restart
            return NLPResponse(
                intent=ConversationIntent.GENERAL_CHAT,
                confidence=0.8,
                entities=EntityExtraction(),
                response_text="No problem! What would you like to do instead?",
                follow_up_questions=[],
                suggested_actions=[],
                requires_clarification=False
            )
    
    # Additional placeholder methods for other intents
    
    async def _handle_list_tasks(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle task listing requests"""
        return NLPResponse(
            intent=ConversationIntent.LIST_TASKS,
            confidence=0.9,
            entities=entities,
            response_text="Here are your current tasks:\n• Review project documents\n• Call client meeting\n• Update presentation",
            follow_up_questions=[],
            suggested_actions=[
                {"type": "view_all_tasks", "label": "View All Tasks"}
            ],
            requires_clarification=False
        )
    
    async def _handle_update_task(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle task update requests"""
        return NLPResponse(
            intent=ConversationIntent.UPDATE_TASK,
            confidence=0.8,
            entities=entities,
            response_text="Which task would you like to update?",
            follow_up_questions=["Which task would you like to modify?"],
            suggested_actions=[],
            requires_clarification=True
        )
    
    async def _handle_delete_task(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle task deletion requests"""
        return NLPResponse(
            intent=ConversationIntent.DELETE_TASK,
            confidence=0.8,
            entities=entities,
            response_text="Which task would you like to delete?",
            follow_up_questions=["Which task should I remove?"],
            suggested_actions=[],
            requires_clarification=True
        )
    
    async def _handle_status_query(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle productivity status queries"""
        return NLPResponse(
            intent=ConversationIntent.GET_STATUS,
            confidence=0.9,
            entities=entities,
            response_text="📊 You've completed 3 out of 8 tasks today. Your productivity score is 78%. Great work!",
            follow_up_questions=[],
            suggested_actions=[
                {"type": "view_analytics", "label": "View Detailed Analytics"}
            ],
            requires_clarification=False
        )
    
    async def _handle_productivity_query(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle productivity improvement queries"""
        return NLPResponse(
            intent=ConversationIntent.PRODUCTIVITY_QUERY,
            confidence=0.85,
            entities=entities,
            response_text="💡 Based on your patterns, you're most productive between 9-11 AM. Consider scheduling important tasks then!",
            follow_up_questions=[],
            suggested_actions=[
                {"type": "optimize_schedule", "label": "Optimize My Schedule"}
            ],
            requires_clarification=False
        )
    
    async def _handle_general_chat(
        self, 
        text: str, 
        entities: EntityExtraction,
        context: ConversationContext
    ) -> NLPResponse:
        """Handle general conversation"""
        return NLPResponse(
            intent=ConversationIntent.GENERAL_CHAT,
            confidence=0.6,
            entities=entities,
            response_text="I'm here to help you manage your tasks and productivity. What can I do for you?",
            follow_up_questions=[
                "Would you like to create a new task?",
                "Need help with your schedule?"
            ],
            suggested_actions=[
                {"type": "create_task", "label": "Create Task"},
                {"type": "view_schedule", "label": "View Schedule"}
            ],
            requires_clarification=False
        )
    
    # Analysis methods (placeholder implementations)
    
    async def _analyze_intent_frequency(self, conversations: List[ConversationContext]) -> Dict[str, int]:
        """Analyze most common user intents"""
        return {"create_task": 45, "list_tasks": 23, "get_status": 18, "productivity_query": 14}
    
    async def _analyze_task_preferences(self, conversations: List[ConversationContext]) -> Dict[str, Any]:
        """Analyze user's task creation preferences"""
        return {
            "preferred_priority": "medium",
            "average_task_duration": 45,
            "common_tags": ["work", "personal", "urgent"],
            "preferred_due_time": "17:00"
        }
    
    async def _analyze_communication_style(self, conversations: List[ConversationContext]) -> Dict[str, Any]:
        """Analyze user's communication patterns"""
        return {
            "formality_level": "casual",
            "average_message_length": 12,
            "uses_emojis": True,
            "prefers_confirmations": True
        }
    
    async def _analyze_temporal_patterns(self, conversations: List[ConversationContext]) -> Dict[str, Any]:
        """Analyze when user interacts with the system"""
        return {
            "most_active_hours": ["9:00", "14:00", "19:00"],
            "peak_days": ["Tuesday", "Wednesday", "Thursday"],
            "session_duration_avg": 8.5
        }
    
    async def _calculate_clarity_score(self, conversations: List[ConversationContext]) -> float:
        """Calculate how clearly user communicates requests"""
        return 0.82
    
    async def _calculate_efficiency_score(self, conversations: List[ConversationContext]) -> float:
        """Calculate conversation efficiency (tasks completed per interaction)"""
        return 0.74


# Singleton service
_advanced_nlp_service: Optional[AdvancedNLPService] = None

def get_advanced_nlp_service(
    ai_service: AIService = None,
    task_service: TaskService = None
) -> AdvancedNLPService:
    """Get or create the advanced NLP service instance"""
    global _advanced_nlp_service
    if _advanced_nlp_service is None:
        if ai_service is None or task_service is None:
            raise ValueError("ai_service and task_service required for first initialization")
        _advanced_nlp_service = AdvancedNLPService(ai_service, task_service)
    return _advanced_nlp_service