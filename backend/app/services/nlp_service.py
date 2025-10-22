"""
Natural Language Processing service for task creation and parsing.
Converts natural language input into structured task data.
"""
import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import json

from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

class NLPService:
    """Service for processing natural language task inputs"""
    
    def __init__(self):
        self.priority_keywords = {
            'urgent': ['urgent', 'asap', 'immediately', 'critical', 'emergency'],
            'high': ['important', 'priority', 'soon', 'high'],
            'medium': ['normal', 'regular', 'medium'],
            'low': ['later', 'sometime', 'when possible', 'low', 'eventually']
        }
        
        self.time_patterns = {
            'today': r'\b(today|this evening|tonight)\b',
            'tomorrow': r'\b(tomorrow|tmrw)\b',
            'this_week': r'\b(this week|by friday|end of week)\b',
            'next_week': r'\b(next week|following week)\b',
            'specific_date': r'\b(\d{1,2}[/-]\d{1,2}[/-]?\d{0,4})\b',
            'day_name': r'\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            'time_of_day': r'\b(\d{1,2}:\d{2}(?:\s*(?:am|pm))?|\d{1,2}\s*(?:am|pm))\b'
        }
        
        self.action_verbs = [
            'call', 'email', 'send', 'write', 'review', 'finish', 'complete',
            'submit', 'prepare', 'schedule', 'book', 'buy', 'order', 'fix',
            'update', 'create', 'plan', 'organize', 'clean', 'meet', 'discuss'
        ]

    async def parse_natural_language_task(self, text: str, user_context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Parse natural language input and extract task components
        
        Args:
            text: Natural language task description
            user_context: Optional user context for better parsing
            
        Returns:
            Dict with parsed task components
        """
        try:
            # Clean and normalize input
            cleaned_text = self._clean_text(text)
            
            # Extract basic components using regex patterns
            basic_parsing = self._extract_basic_components(cleaned_text)
            
            # Use AI for advanced parsing if available
            ai_parsing = await self._ai_enhanced_parsing(cleaned_text, user_context)
            
            # Merge results with AI taking precedence where available
            result = {**basic_parsing, **ai_parsing}
            
            # Validate and clean up the result
            validated_result = self._validate_parsed_result(result)
            
            logger.info(f"Successfully parsed task: {text[:50]}...")
            return validated_result
            
        except Exception as e:
            logger.error(f"Error parsing natural language task: {e}")
            # Return basic fallback parsing
            return self._fallback_parsing(text)

    def _clean_text(self, text: str) -> str:
        """Clean and normalize input text"""
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        # Convert to lowercase for pattern matching
        return text.lower()

    def _extract_basic_components(self, text: str) -> Dict[str, Any]:
        """Extract basic task components using regex patterns"""
        result = {
            'title': '',
            'description': text,
            'due_date': None,
            'priority': 'medium',
            'tags': [],
            'estimated_duration': None
        }
        
        # Extract priority
        result['priority'] = self._extract_priority(text)
        
        # Extract due date and time
        due_date_info = self._extract_due_date(text)
        if due_date_info:
            result['due_date'] = due_date_info
        
        # Extract tags (hashtags or @ mentions)
        result['tags'] = self._extract_tags(text)
        
        # Extract estimated duration
        duration = self._extract_duration(text)
        if duration:
            result['estimated_duration'] = duration
        
        # Generate title from action verb + object
        result['title'] = self._generate_title(text)
        
        return result

    def _extract_priority(self, text: str) -> str:
        """Extract priority level from text"""
        for priority, keywords in self.priority_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return priority
        return 'medium'  # default priority

    def _extract_due_date(self, text: str) -> Optional[datetime]:
        """Extract due date from text"""
        now = datetime.now()
        
        # Check for relative dates
        if re.search(self.time_patterns['today'], text):
            base_date = now.replace(hour=18, minute=0, second=0, microsecond=0)
        elif re.search(self.time_patterns['tomorrow'], text):
            base_date = (now + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
        elif re.search(self.time_patterns['this_week'], text):
            days_until_friday = (4 - now.weekday()) % 7
            if days_until_friday == 0 and now.hour > 17:
                days_until_friday = 7
            base_date = (now + timedelta(days=days_until_friday)).replace(hour=17, minute=0, second=0, microsecond=0)
        elif re.search(self.time_patterns['next_week'], text):
            days_until_next_monday = 7 - now.weekday()
            base_date = (now + timedelta(days=days_until_next_monday)).replace(hour=9, minute=0, second=0, microsecond=0)
        else:
            # Try to parse specific dates
            date_match = re.search(self.time_patterns['specific_date'], text)
            if date_match:
                try:
                    date_str = date_match.group(1)
                    # Handle various date formats
                    for fmt in ['%m/%d/%Y', '%m-%d-%Y', '%m/%d', '%m-%d']:
                        try:
                            parsed_date = datetime.strptime(date_str, fmt)
                            if fmt in ['%m/%d', '%m-%d']:
                                parsed_date = parsed_date.replace(year=now.year)
                                if parsed_date < now:
                                    parsed_date = parsed_date.replace(year=now.year + 1)
                            base_date = parsed_date.replace(hour=9, minute=0, second=0, microsecond=0)
                            break
                        except ValueError:
                            continue
                    else:
                        return None
                except Exception:
                    return None
            else:
                return None
        
        # Check for specific time
        time_match = re.search(self.time_patterns['time_of_day'], text)
        if time_match:
            try:
                time_str = time_match.group(1).replace(' ', '')
                # Parse time
                if ':' in time_str:
                    if 'am' in time_str or 'pm' in time_str:
                        time_obj = datetime.strptime(time_str, '%I:%M%p').time()
                    else:
                        # Assume 24-hour format
                        time_obj = datetime.strptime(time_str, '%H:%M').time()
                else:
                    # Just hour with am/pm
                    time_obj = datetime.strptime(time_str, '%I%p').time()
                
                base_date = base_date.replace(
                    hour=time_obj.hour,
                    minute=time_obj.minute,
                    second=0,
                    microsecond=0
                )
            except ValueError:
                pass  # Keep the default time
        
        return base_date

    def _extract_tags(self, text: str) -> List[str]:
        """Extract tags from hashtags and context"""
        tags = []
        
        # Extract hashtags
        hashtags = re.findall(r'#(\w+)', text)
        tags.extend(hashtags)
        
        # Extract context-based tags
        if any(word in text for word in ['work', 'office', 'meeting', 'project']):
            tags.append('work')
        if any(word in text for word in ['home', 'personal', 'family']):
            tags.append('personal')
        if any(word in text for word in ['call', 'phone', 'contact']):
            tags.append('communication')
        if any(word in text for word in ['buy', 'purchase', 'order', 'shopping']):
            tags.append('shopping')
        
        return list(set(tags))  # Remove duplicates

    def _extract_duration(self, text: str) -> Optional[int]:
        """Extract estimated duration in minutes"""
        # Look for duration patterns
        duration_patterns = [
            r'(\d+)\s*(?:hours?|hrs?|h)\s*(?:(\d+)\s*(?:minutes?|mins?|m))?',
            r'(\d+)\s*(?:minutes?|mins?|m)',
            r'(\d+)\s*(?:seconds?|secs?|s)'
        ]
        
        for pattern in duration_patterns:
            match = re.search(pattern, text)
            if match:
                if 'hour' in pattern or 'hr' in pattern or pattern.endswith('h'):
                    hours = int(match.group(1))
                    minutes = int(match.group(2)) if match.group(2) else 0
                    return hours * 60 + minutes
                elif 'minute' in pattern or 'min' in pattern or pattern.endswith('m'):
                    return int(match.group(1))
                elif 'second' in pattern or 'sec' in pattern or pattern.endswith('s'):
                    return max(1, int(match.group(1)) // 60)  # Convert to minutes, minimum 1
        
        return None

    def _generate_title(self, text: str) -> str:
        """Generate a concise title from the full text"""
        # Look for action verb + object pattern
        words = text.split()
        
        # Find action verbs
        action_indices = []
        for i, word in enumerate(words):
            if any(action in word for action in self.action_verbs):
                action_indices.append(i)
        
        if action_indices:
            # Take the first action verb and the following 2-4 words
            start_idx = action_indices[0]
            end_idx = min(start_idx + 5, len(words))
            title_words = words[start_idx:end_idx]
            
            # Remove time/date related words from title
            title_words = [w for w in title_words if not re.match(r'(\d|today|tomorrow|am|pm|:)', w)]
            
            title = ' '.join(title_words[:4])  # Limit to 4 words
        else:
            # Fallback: take first 5 words
            title = ' '.join(words[:5])
        
        # Clean up and capitalize
        title = re.sub(r'\b(at|on|by|in|for|the|a|an)\b', '', title)
        title = ' '.join(title.split())  # Remove extra spaces
        return title.strip().title()

    async def _ai_enhanced_parsing(self, text: str, user_context: Optional[Dict] = None) -> Dict[str, Any]:
        """Use AI service for enhanced parsing"""
        try:
            if not ai_service:
                return {}
            
            # Prepare context for AI
            context = user_context or {}
            
            prompt = f"""
            Parse this natural language task description into structured data:
            "{text}"
            
            Extract:
            1. A concise title (max 50 chars)
            2. Priority level (urgent/high/medium/low)
            3. Due date/time (if mentioned)
            4. Relevant tags/categories
            5. Estimated duration in minutes
            6. Any additional context or notes
            
            User context: {json.dumps(context, default=str) if context else "None"}
            
            Return a JSON object with these fields:
            {{
                "title": "string",
                "priority": "string",
                "due_date": "ISO datetime string or null",
                "tags": ["string"],
                "estimated_duration": number or null,
                "notes": "string"
            }}
            """
            
            response = await ai_service.generate_response(prompt)
            
            # Try to parse JSON from AI response
            try:
                # Extract JSON from response
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    ai_result = json.loads(json_match.group())
                    
                    # Convert due_date string to datetime if present
                    if ai_result.get('due_date'):
                        try:
                            ai_result['due_date'] = datetime.fromisoformat(ai_result['due_date'].replace('Z', '+00:00'))
                        except Exception:
                            ai_result['due_date'] = None
                    
                    return ai_result
            except (json.JSONDecodeError, AttributeError):
                logger.warning("Failed to parse AI response as JSON")
                return {}
                
        except Exception as e:
            logger.warning(f"AI enhanced parsing failed: {e}")
            return {}

    def _validate_parsed_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean up parsed results"""
        # Ensure required fields exist
        validated = {
            'title': result.get('title', 'New Task'),
            'description': result.get('description', ''),
            'priority': result.get('priority', 'medium'),
            'due_date': result.get('due_date'),
            'tags': result.get('tags', []),
            'estimated_duration': result.get('estimated_duration')
        }
        
        # Validate priority
        if validated['priority'] not in ['low', 'medium', 'high', 'urgent']:
            validated['priority'] = 'medium'
        
        # Ensure title is not empty and not too long
        if not validated['title'] or len(validated['title']) > 100:
            validated['title'] = validated['description'][:50] + '...' if validated['description'] else 'New Task'
        
        # Validate due_date is in future
        if validated['due_date'] and validated['due_date'] < datetime.now():
            validated['due_date'] = None
        
        # Ensure tags is a list
        if not isinstance(validated['tags'], list):
            validated['tags'] = []
        
        return validated

    def _fallback_parsing(self, text: str) -> Dict[str, Any]:
        """Fallback parsing when other methods fail"""
        return {
            'title': text[:50] + '...' if len(text) > 50 else text,
            'description': text,
            'priority': 'medium',
            'due_date': None,
            'tags': [],
            'estimated_duration': None
        }

    async def suggest_similar_tasks(self, text: str, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Suggest similar tasks based on input text"""
        try:
            # This would integrate with your existing task service
            # to find similar tasks by the user
            # For now, return empty list as placeholder
            return []
        except Exception as e:
            logger.error(f"Error suggesting similar tasks: {e}")
            return []

# Global NLP service instance
nlp_service = NLPService()