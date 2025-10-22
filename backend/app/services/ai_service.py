"""AI Service for chat completions using Groq and OpenAI."""
import logging
from typing import Dict, List, Optional
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """AI Service with support for Groq and OpenAI."""
    
    def __init__(self):
        self.groq_api_key = getattr(settings, 'GROQ_API_KEY', None)
        self.openai_api_key = getattr(settings, 'OPENAI_API_KEY', None)
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        """Close HTTP client."""
        if hasattr(self, 'client'):
            await self.client.aclose()
    
    def is_groq_available(self) -> bool:
        """Check if Groq is configured."""
        return bool(self.groq_api_key)
    
    def is_openai_available(self) -> bool:
        """Check if OpenAI is configured."""
        return bool(self.openai_api_key)
    
    async def generate_chat_response(self, messages: List[Dict[str, str]], user_id: str) -> str:
        """Generate AI response for chat messages."""
        try:
            # Try Groq first if available
            if self.is_groq_available():
                try:
                    response = await self._call_groq(messages)
                    if response:
                        logger.info(f"Generated response using Groq for user {user_id}")
                        return response
                except Exception as e:
                    logger.error(f"Groq failed: {e}")
            
            # Fallback to OpenAI if available
            if self.is_openai_available():
                try:
                    response = await self._call_openai(messages)
                    if response:
                        logger.info(f"Generated response using OpenAI for user {user_id}")
                        return response
                except Exception as e:
                    logger.error(f"OpenAI failed: {e}")
            
            # Final fallback
            return self._get_fallback_response()
            
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return "I'm having trouble processing your request right now. Please try again."

    async def chat_completion(self, 
                            message: str, 
                            conversation_history: List[Dict[str, str]] = None,
                            model: str = None,
                            max_tokens: int = 1000,
                            temperature: float = 0.7,
                            user_name: str = None) -> Dict[str, any]:
        """Enhanced chat completion method for the chat API."""
        import time
        start_time = time.time()
        
        groq_error = None
        openai_error = None
        
        try:
            # Prepare messages for AI
            messages = conversation_history or []
            messages.append({"role": "user", "content": message})
            
            # Try Groq first
            if self.is_groq_available():
                try:
                    response = await self._call_groq_enhanced(messages, user_name, temperature, model)
                    if response:
                        processing_time = time.time() - start_time
                        logger.info(f"Groq response generated in {processing_time:.2f}s")
                        return {
                            "message": response,
                            "model": model or "openai/gpt-oss-20b",
                            "processing_time": processing_time,
                            "success": True,
                            "provider": "groq"
                        }
                except Exception as e:
                    groq_error = str(e)
                    logger.error(f"Groq failed: {e}")
            
            # Fallback to OpenAI
            if self.is_openai_available():
                try:
                    response = await self._call_openai(messages)
                    if response:
                        processing_time = time.time() - start_time
                        logger.info(f"OpenAI response generated in {processing_time:.2f}s")
                        return {
                            "message": response,
                            "model": "gpt-3.5-turbo",
                            "processing_time": processing_time,
                            "success": True,
                            "provider": "openai"
                        }
                except Exception as e:
                    openai_error = str(e)
                    logger.error(f"OpenAI failed: {e}")
            
            # Final fallback with informative message
            fallback_response = self._get_intelligent_fallback_response(groq_error, openai_error, message)
            processing_time = time.time() - start_time
            return {
                "message": fallback_response,
                "model": "fallback",
                "processing_time": processing_time,
                "success": True,
                "provider": "fallback"
            }
            
        except Exception as e:
            logger.error(f"Chat completion error: {e}")
            processing_time = time.time() - start_time
            return {
                "message": "I'm sorry, I'm having trouble processing your request right now. Please try again.",
                "model": "error",
                "processing_time": processing_time,
                "success": False,
                "provider": "none",
                "error": str(e)
            }
    

    async def _call_groq(self, messages: List[Dict[str, str]]) -> Optional[str]:
        """Call Groq API."""
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }
            
            # Format messages for Groq
            formatted_messages = [
                {
                    "role": "system", 
                    "content": """You are AURA (AI Unified Responsive Assistant), an advanced and sophisticated AI companion designed to provide exceptional assistance across a wide range of tasks. You embody intelligence, empathy, and professionalism in every interaction.

Your core capabilities include:
• Providing thoughtful, accurate, and well-researched answers to complex questions
• Offering creative solutions and innovative approaches to challenges
• Assisting with productivity, organization, and task management
• Engaging in meaningful conversations with depth and understanding
• Adapting your communication style to match the user's needs and preferences
• Maintaining a helpful, friendly, yet professional demeanor at all times

You approach each interaction with curiosity, patience, and a genuine desire to help users achieve their goals. Your responses are clear, concise, and actionable while being warm and personable.

IMPORTANT FORMATTING RULES:
- Do NOT use markdown formatting like **bold**, *italic*, or | tables |
- Use plain text only with clear structure
- Use bullet points with • or - for lists
- Use simple line breaks and spacing for organization
- Keep responses conversational and natural
- Avoid technical formatting symbols"""
                }
            ]
            
            # Add conversation history
            for msg in messages[-10:]:  # Last 10 messages
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                if role in ['user', 'assistant']:
                    formatted_messages.append({"role": role, "content": content})
            
            payload = {
                "model": "openai/gpt-oss-20b",
                "messages": formatted_messages,
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            response = await self.client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content']
                return self._clean_markdown_formatting(content)
            else:
                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Error calling Groq: {e}")
        
        return None

    async def _call_groq_enhanced(self, messages: List[Dict[str, str]], user_name: str = None, temperature: float = 0.7, model: str = None) -> Optional[str]:
        """Enhanced Groq call with conversation context."""
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }
            
            # Create system prompt with user context
            system_content = f"""You are AURA (AI Unified Responsive Assistant), an advanced and sophisticated AI companion designed to provide exceptional assistance across a wide range of tasks. You embody intelligence, empathy, and professionalism in every interaction.

Your core capabilities include:
• Providing thoughtful, accurate, and well-researched answers to complex questions
• Offering creative solutions and innovative approaches to challenges
• Assisting with productivity, organization, and task management
• Engaging in meaningful conversations with depth and understanding
• Adapting your communication style to match the user's needs and preferences
• Maintaining a helpful, friendly, yet professional demeanor at all times

You approach each interaction with curiosity, patience, and a genuine desire to help users achieve their goals. Your responses are clear, concise, and actionable while being warm and personable.

IMPORTANT FORMATTING RULES:
- Do NOT use markdown formatting like **bold**, *italic*, or | tables |
- Use plain text only with clear structure
- Use bullet points with • or - for lists
- Use simple line breaks and spacing for organization
- Keep responses conversational and natural
- Avoid technical formatting symbols

{f"The user's name is {user_name}. Please address them personally when appropriate." if user_name else ""}

Please respond as AURA with wisdom, creativity, and care using only plain text formatting."""

            # Format messages for Groq
            formatted_messages = [{"role": "system", "content": system_content}]
            
            # Add conversation history
            for msg in messages[-10:]:  # Last 10 messages for context
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                if role in ['user', 'assistant']:
                    formatted_messages.append({"role": role, "content": content})
            
            # Use specified model or default to available Groq model
            groq_model = model or "openai/gpt-oss-20b"
            
            payload = {
                "model": groq_model,
                "messages": formatted_messages,
                "max_tokens": 1000,
                "temperature": temperature
            }
            
            response = await self.client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                # Clean up any markdown formatting that might have slipped through
                return self._clean_markdown_formatting(content)
            elif response.status_code == 402:
                logger.warning(f"Groq insufficient credits: {response.text}")
                raise Exception(f"Groq 402: Insufficient credits - {response.text}")
            elif response.status_code == 401:
                logger.warning(f"Groq authentication failed: {response.text}")
                raise Exception(f"Groq 401: Authentication failed - {response.text}")
            elif response.status_code == 429:
                logger.warning(f"Groq rate limit exceeded: {response.text}")
                raise Exception(f"Groq 429: Rate limit exceeded - {response.text}")
            else:
                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                raise Exception(f"Groq {response.status_code}: {response.text}")
                
        except Exception as e:
            logger.error(f"Error calling Groq enhanced: {e}")
            raise e  # Re-raise to be caught by the caller
        
        return None
    
    async def _call_openai(self, messages: List[Dict[str, str]]) -> Optional[str]:
        """Call OpenAI API."""
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json"
            }
            
            # Format messages for OpenAI
            openai_messages = [
                {"role": "system", "content": "You are AURA, a helpful AI assistant."}
            ]
            
            for msg in messages[-10:]:  # Last 10 messages
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                if role in ['user', 'assistant']:
                    openai_messages.append({"role": role, "content": content})
            
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": openai_messages,
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            response = await self.client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                return data['choices'][0]['message']['content']
            elif response.status_code == 401:
                logger.warning(f"OpenAI authentication failed: {response.text}")
                raise Exception(f"OpenAI 401: Authentication failed - {response.text}")
            elif response.status_code == 429:
                logger.warning(f"OpenAI rate limit exceeded: {response.text}")
                raise Exception(f"OpenAI 429: Rate limit exceeded - {response.text}")
            else:
                logger.error(f"OpenAI API error: {response.status_code} - {response.text}")
                raise Exception(f"OpenAI {response.status_code}: {response.text}")
                
        except Exception as e:
            logger.error(f"Error calling OpenAI: {e}")
            raise e  # Re-raise to be caught by the caller
        
        return None
    
    def _clean_markdown_formatting(self, content: str) -> str:
        """Clean markdown formatting from AI responses."""
        import re
        
        # Remove markdown bold formatting
        content = re.sub(r'\*\*(.*?)\*\*', r'\1', content)
        content = re.sub(r'\*(.*?)\*', r'\1', content)
        
        # Clean up markdown tables - convert to simple text
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Detect table headers and separators
            if '|' in line and ('---' in line or line.count('|') >= 2):
                if '---' in line:
                    continue  # Skip table separator lines
                # Convert table row to simple text
                cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                if len(cells) >= 2:
                    cleaned_lines.append(f"{cells[0]}: {cells[1]}")
                continue
            
            # Remove other markdown formatting
            line = re.sub(r'#+\s*', '', line)  # Remove headers
            line = re.sub(r'>\s*', '', line)   # Remove blockquotes
            line = re.sub(r'-\s+', '• ', line) # Convert - to bullet points
            
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)

    def _get_fallback_response(self) -> str:
        """Get fallback response when AI is unavailable."""
        responses = [
            "I'm here to help! Could you tell me more about what you need assistance with?",
            "That's an interesting question. Let me think about the best way to help you with that.",
            "I'd be happy to assist you. Can you provide a bit more context?",
            "I understand you're looking for help. What specific area would you like me to focus on?",
            "Thank you for reaching out. How can I best support you today?",
        ]
        
        import random
        return random.choice(responses)
    
    def _get_intelligent_fallback_response(self, groq_error: str = None, openai_error: str = None, user_message: str = "") -> str:
        """Get intelligent fallback response based on the type of errors encountered."""
        
        # Check if it's a payment/credit issue
        if groq_error and ("402" in groq_error or "credits" in groq_error.lower() or "payment" in groq_error.lower()):
            return """🤖 Hi there! I'm AURA, your AI assistant. 

I'm currently running in local mode because my premium AI services need to be configured. But don't worry - I can still help you with:

✅ **Task Management**: I can help you organize and prioritize your tasks
✅ **Productivity Tips**: Get personalized advice for better productivity  
✅ **Schedule Planning**: Help you plan your day and manage time effectively
✅ **Goal Setting**: Assist with setting and tracking your goals
✅ **Workflow Optimization**: Suggest improvements to your daily routines

What would you like to work on today? I'm here to help make you more productive! 🚀"""

        # Check for authentication errors
        elif (groq_error and ("401" in groq_error or "unauthorized" in groq_error.lower())) or \
             (openai_error and ("401" in openai_error or "unauthorized" in openai_error.lower())):
            return """🤖 Hello! I'm AURA, your productivity assistant.

My advanced AI features are currently being set up, but I'm still ready to help you with productivity and task management!

I can assist you with:
• Creating and organizing tasks
• Setting priorities and deadlines  
• Planning your daily schedule
• Tracking your progress
• Productivity tips and strategies

What productivity challenge can I help you tackle today? 💪"""

        # Network or connection errors
        elif (groq_error and ("timeout" in groq_error.lower() or "connection" in groq_error.lower())) or \
             (openai_error and ("timeout" in openai_error.lower() or "connection" in openai_error.lower())):
            return """🤖 Hi! I'm AURA, your AI assistant.

I'm having some connectivity issues with my cloud AI services right now, but I'm still here to help!

I can provide assistance with:
📋 Task planning and organization
⏰ Time management strategies  
🎯 Goal setting and tracking
📊 Productivity analysis
💡 Workflow optimization tips

What would you like to work on? I'll do my best to help you stay productive! ✨"""

        # Generic fallback based on user input
        else:
            # Try to provide contextual help based on user message
            user_msg_lower = user_message.lower() if user_message else ""
            
            if any(word in user_msg_lower for word in ["task", "todo", "create", "add"]):
                return """🤖 I'm AURA, your task management assistant!

I'd love to help you with task creation and organization. While my advanced AI is initializing, I can still guide you through:

📝 **Creating Tasks**: Use the Tasks section to add new items
⭐ **Setting Priorities**: Mark tasks as high, medium, or low priority  
📅 **Adding Deadlines**: Set due dates to stay on track
🏷️ **Organizing with Tags**: Categorize tasks for better organization
📊 **Tracking Progress**: Monitor your completion rates

Head to the Tasks section to get started, or tell me more about what you'd like to accomplish!"""

            elif any(word in user_msg_lower for word in ["schedule", "calendar", "meeting", "plan"]):
                return """🤖 Hello! I'm AURA, your scheduling assistant!

I can help you with time management and planning. Here's what you can do:

📅 **Calendar Integration**: Check the Calendar section for scheduling
⏰ **Time Blocking**: Plan focused work sessions
🔔 **Smart Reminders**: Set up notifications for important tasks
📊 **Productivity Heatmaps**: See when you're most productive
⚡ **Task Orchestrator**: Use AI-powered task optimization

What aspect of your schedule would you like to work on today?"""

            elif any(word in user_msg_lower for word in ["productive", "productivity", "insight", "analytics"]):
                return """🤖 Hi! I'm AURA, your productivity coach!

I'm excited to help you boost your productivity! Here are the tools at your disposal:

📊 **Predictive Analytics**: Get insights into your work patterns  
🔥 **Productivity Heatmaps**: Visualize your peak performance times
⚡ **Task Orchestrator**: AI-powered task optimization  
🎯 **Goal Tracking**: Monitor progress toward your objectives
📈 **Performance Analysis**: Understand your productivity trends

Which productivity area interests you most? Let's make you more effective!"""

            else:
                return """🤖 Hello! I'm AURA, your AI-powered productivity assistant!

I'm here to help you be more productive and organized. While my advanced conversational AI is starting up, I can guide you to these powerful features:

🎯 **Tasks**: Create, organize, and track your to-dos
📅 **Calendar**: Schedule and plan your time effectively  
🔔 **Smart Reminders**: Never miss important deadlines
📊 **Analytics**: Get insights into your productivity patterns
⚡ **Task Orchestrator**: AI-powered task optimization
🧠 **Advanced Features**: Predictive analytics and intelligent suggestions

What would you like to accomplish today? I'm here to help you succeed! 🚀"""

    async def generate_response(self, prompt: str, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate AI response for a single prompt - used by tutoring system."""
        try:
            # Format as a single message for the AI
            messages = [
                {"role": "system", "content": "You are an expert AI tutor. Provide clear, educational explanations."},
                {"role": "user", "content": prompt}
            ]
            
            # Try Groq first if available
            if self.is_groq_available():
                try:
                    response = await self._call_groq_enhanced(messages, temperature=temperature)
                    if response:
                        logger.info("Generated tutor response using Groq")
                        return self._clean_markdown_formatting(response)
                except Exception as e:
                    logger.error(f"Groq failed in generate_response: {e}")
            
            # Fallback to OpenAI if available
            if self.is_openai_available():
                try:
                    response = await self._call_openai(messages)
                    if response:
                        logger.info("Generated tutor response using OpenAI")
                        return self._clean_markdown_formatting(response)
                except Exception as e:
                    logger.error(f"OpenAI failed in generate_response: {e}")
            
            # Fallback response if no AI service is available
            return """I'm currently unable to connect to AI services, but I can still help guide your learning!
            
For math problems, try breaking them down into steps:
1. Identify what the problem is asking for
2. List what information you have
3. Choose the appropriate method or formula
4. Work through the calculations step by step
5. Check your answer

For other subjects, focus on understanding core concepts and making connections between ideas."""
            
        except Exception as e:
            logger.error(f"Error in generate_response: {e}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again in a moment."


# Global AI service instance
ai_service = AIService()


async def get_ai_service() -> AIService:
    """Get the AI service instance."""
    return ai_service


async def cleanup_ai_service():
    """Cleanup AI service on shutdown."""
    await ai_service.close()