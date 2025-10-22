"""
Enhanced AI Service for intelligent task extraction and conversation memory
"""
import json
import re
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from app.services.ai_service import AIService

class TaskExtractionService:
    """Service for extracting task information from natural language and managing conversation context."""
    
    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service
        self.conversation_contexts = {}  # Store conversation memory
    
    def extract_task_info(self, user_message: str, conversation_id: str = None) -> Dict[str, Any]:
        """Extract task information from user message using AI and pattern matching."""
        
        # Get conversation context
        context = self._get_conversation_context(conversation_id) if conversation_id else {}
        
        # Task extraction patterns
        task_indicators = [
            r'create.*task', r'add.*task', r'new task', r'task.*for',
            r'need to.*do', r'have to.*complete', r'project.*completion',
            r'reminder.*for', r'schedule.*task', r'plan.*to'
        ]
        
        # Check if this is task-related
        is_task_request = any(re.search(pattern, user_message.lower()) for pattern in task_indicators)
        
        if not is_task_request:
            return {"is_task_request": False}
        
        # Extract basic information using patterns
        extracted_info = {
            "is_task_request": True,
            "title": self._extract_title(user_message),
            "description": self._extract_description(user_message),
            "due_date": self._extract_due_date(user_message),
            "priority": self._extract_priority(user_message),
            "tags": self._extract_tags(user_message),
            "context": context
        }
        
        # Use AI to enhance extraction
        enhanced_info = self._ai_enhance_extraction(user_message, extracted_info, context)
        
        # Determine what information is missing
        missing_info = self._identify_missing_info(enhanced_info)
        
        return {
            **enhanced_info,
            "missing_info": missing_info,
            "needs_clarification": len(missing_info) > 0
        }
    
    async def generate_clarification_response(self, extracted_info: Dict[str, Any], conversation_id: str = None) -> str:
        """Generate AI response asking for missing task information."""
        
        missing_info = extracted_info.get("missing_info", [])
        context = extracted_info.get("context", {})
        
        if not missing_info:
            return await self._generate_task_confirmation_response(extracted_info)
        
        # Create AI prompt for asking clarification
        clarification_prompt = f"""
        A user wants to create a task. I've extracted this information:
        - Title: {extracted_info.get('title', 'Not specified')}
        - Description: {extracted_info.get('description', 'Not specified')}  
        - Due Date: {extracted_info.get('due_date', 'Not specified')}
        - Priority: {extracted_info.get('priority', 'Not specified')}
        
        Missing information: {', '.join(missing_info)}
        
        Context from previous conversation: {json.dumps(context) if context else 'None'}
        
        Generate a helpful response that:
        1. Acknowledges what I understood about the task
        2. Asks for the missing information in a natural, conversational way
        3. Provides helpful examples or suggestions
        4. Keeps the conversation flowing naturally
        
        Remember: Use plain text only, no markdown formatting.
        """
        
        response = await self.ai_service.chat_completion(
            message=clarification_prompt,
            conversation_history=[],
            temperature=0.7
        )
        
        # Store context for next interaction
        if conversation_id:
            self._update_conversation_context(conversation_id, extracted_info)
        
        return response.get("message", "Could you provide more details about your task?")
    
    async def _generate_task_confirmation_response(self, extracted_info: Dict[str, Any]) -> str:
        """Generate confirmation response when all task info is available."""
        
        confirmation_prompt = f"""
        I have all the information needed to create a task:
        - Title: {extracted_info.get('title')}
        - Description: {extracted_info.get('description')}
        - Due Date: {extracted_info.get('due_date')}
        - Priority: {extracted_info.get('priority')}
        - Tags: {', '.join(extracted_info.get('tags', []))}
        
        Generate a friendly confirmation response that:
        1. Summarizes what I'll create
        2. Confirms the task will be added to their task list
        3. Offers to make any final adjustments
        
        Use plain text only, no markdown formatting.
        """
        
        response = await self.ai_service.chat_completion(
            message=confirmation_prompt,
            conversation_history=[],
            temperature=0.7
        )
        
        return response.get("message", "Perfect! I'll create that task for you.")
    
    def _extract_title(self, text: str) -> Optional[str]:
        """Extract potential task title from text."""
        
        # Patterns for extracting titles
        title_patterns = [
            r'create.*task.*?["\']([^"\']+)["\']',
            r'task.*?["\']([^"\']+)["\']',
            r'create.*task.*?for\s+([^.!?]+)',  # "Create task for X"
            r'add.*task.*?for\s+([^.!?]+)',     # "Add task for X"
            r'task.*?for\s+([^.!?]+)',          # "Task for X"
            r'need to ([^.!?]+)',
            r'have to ([^.!?]+)',
            r'project.*?([A-Z][^.!?]+)',
            r'completion.*?([^.!?]+)'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                # Clean up common words from the end
                title = re.sub(r'\s+(due|by|on|with|at).*$', '', title, flags=re.IGNORECASE)
                if len(title) > 2 and len(title) < 100:  # Reasonable title length
                    return title.title()  # Capitalize properly
        
        # Fallback: extract key phrases
        key_phrases = re.findall(r'(?:create|make|build|develop|complete|finish)\s+([^.!?]+)', text, re.IGNORECASE)
        if key_phrases:
            title = key_phrases[0].strip()
            title = re.sub(r'\s+(due|by|on|with|at).*$', '', title, flags=re.IGNORECASE)
            return title[:50].title()  # Limit length and capitalize
        
        return None
    
    def _extract_description(self, text: str) -> Optional[str]:
        """Extract task description from text."""
        
        description_indicators = [
            r'description[:\s]+([^.!?]+)',
            r'details[:\s]+([^.!?]+)',
            r'involves[:\s]+([^.!?]+)',
            r'includes[:\s]+([^.!?]+)'
        ]
        
        for pattern in description_indicators:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # If no explicit description, use the original text as context
        if len(text) > 50:
            return text[:200] + "..." if len(text) > 200 else text
        
        return None
    
    def _extract_due_date(self, text: str) -> Optional[str]:
        """Extract due date from text."""
        
        # Date patterns
        date_patterns = [
            r'due\s+(?:on\s+|by\s+)?(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
            r'deadline\s+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
            r'by\s+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
            r'(\d{4}-\d{1,2}-\d{1,2})',  # ISO format
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Relative dates
        relative_patterns = [
            (r'tomorrow', 1),
            (r'next week', 7),
            (r'in (\d+) days?', None),
            (r'in (\d+) weeks?', None),
        ]
        
        for pattern, days in relative_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if days:
                    future_date = datetime.now() + timedelta(days=days)
                    return future_date.strftime("%Y-%m-%d")
                else:
                    # Extract number from match
                    num = int(match.group(1))
                    if 'week' in pattern:
                        num *= 7
                    future_date = datetime.now() + timedelta(days=num)
                    return future_date.strftime("%Y-%m-%d")
        
        return None
    
    def _extract_priority(self, text: str) -> Optional[str]:
        """Extract priority from text."""
        
        priority_keywords = {
            'urgent': ['urgent', 'asap', 'immediately', 'critical', 'emergency'],
            'high': ['high priority', 'important', 'high', 'soon'],
            'medium': ['medium', 'normal', 'regular'],
            'low': ['low priority', 'low', 'whenever', 'eventually', 'nice to have']
        }
        
        text_lower = text.lower()
        
        # Check for priority keywords in order of importance
        for priority, keywords in priority_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return priority
        
        # Default to medium if no priority specified
        return "medium"
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract relevant tags from text."""
        
        # Common task categories
        tag_patterns = {
            'work': r'\b(?:work|office|business|meeting|project|professional)\b',
            'personal': r'\b(?:personal|home|family|self)\b',
            'learning': r'\b(?:learn|study|course|training|education)\b',
            'health': r'\b(?:health|exercise|workout|fitness|medical)\b',
            'finance': r'\b(?:money|budget|finance|payment|bill)\b',
            'shopping': r'\b(?:buy|purchase|shopping|groceries)\b',
            'travel': r'\b(?:travel|trip|vacation|flight|hotel)\b'
        }
        
        tags = []
        text_lower = text.lower()
        
        for tag, pattern in tag_patterns.items():
            if re.search(pattern, text_lower):
                tags.append(tag)
        
        return tags[:3]  # Limit to 3 most relevant tags
    
    def _ai_enhance_extraction(self, user_message: str, extracted_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Use AI to enhance and validate extracted information."""
        
        # For now, return extracted info as-is
        # In future, could use AI to better understand context and improve extraction
        return extracted_info
    
    def _identify_missing_info(self, extracted_info: Dict[str, Any]) -> List[str]:
        """Identify what required information is missing."""
        
        missing = []
        
        # Title is required
        if not extracted_info.get("title"):
            missing.append("title")
        
        # Due date and priority are optional - we can create task without them
        # Only require clarification for critical missing info
        
        return missing
    
    def _get_conversation_context(self, conversation_id: str) -> Dict[str, Any]:
        """Get stored conversation context."""
        return self.conversation_contexts.get(conversation_id, {})
    
    def _update_conversation_context(self, conversation_id: str, extracted_info: Dict[str, Any]):
        """Update conversation context with new information."""
        if conversation_id not in self.conversation_contexts:
            self.conversation_contexts[conversation_id] = {}
        
        context = self.conversation_contexts[conversation_id]
        
        # Merge new information with existing context
        for key, value in extracted_info.items():
            if value and key != "missing_info" and key != "needs_clarification":
                context[key] = value
        
        context["last_updated"] = datetime.now().isoformat()
        
    def create_task_from_extracted_info(self, extracted_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create task object from extracted information."""
        
        return {
            "title": extracted_info.get("title", "Untitled Task"),
            "description": extracted_info.get("description"),
            "priority": extracted_info.get("priority", "medium"),
            "due_date": extracted_info.get("due_date"),
            "tags": extracted_info.get("tags", []),
            "ai_generated": True,
            "source": "ai_suggestion"
        }