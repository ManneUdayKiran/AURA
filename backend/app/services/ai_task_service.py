"""AI-powered task management service."""
import logging
from typing import List, Optional, Dict, Any
import json

from app.models.task import (
    TaskSuggestion, TaskSuggestionRequest, TaskSuggestionResponse,
    TaskPriority, TaskSource, TaskCreate, TaskInDB
)
from app.services.ai_service import AIService
from app.services.task_service import TaskService

logger = logging.getLogger(__name__)

class AITaskService:
    """AI-powered task management and suggestions."""
    
    def __init__(self, ai_service: AIService, task_service: TaskService):
        self.ai_service = ai_service
        self.task_service = task_service
    
    async def generate_task_suggestions(self, 
                                      request: TaskSuggestionRequest, 
                                      user_id: str,
                                      user_context: Optional[Dict[str, Any]] = None) -> TaskSuggestionResponse:
        """Generate AI-powered task suggestions based on user context."""
        try:
            # Get user's existing tasks for context
            existing_tasks = await self.task_service.get_user_tasks(user_id, limit=50)
            
            # Build context for AI
            context_prompt = self._build_suggestion_prompt(request, existing_tasks, user_context)
            
            # Get AI response
            ai_response = await self.ai_service.chat_completion(
                message=context_prompt,
                model="anthropic/claude-3.5-sonnet",
                temperature=0.7,
                max_tokens=2000
            )
            
            if not ai_response["success"]:
                raise Exception(f"AI service failed: {ai_response.get('error', 'Unknown error')}")
            
            # Parse AI response to extract task suggestions
            suggestions = self._parse_ai_suggestions(ai_response["message"], request)
            logger.info(f"Parsed {len(suggestions)} suggestions successfully")
            
            context_analysis = self._extract_context_analysis(ai_response["message"])
            logger.info(f"Context analysis: {context_analysis[:100]}...")
            
            response = TaskSuggestionResponse(
                suggestions=suggestions,
                context_analysis=context_analysis
            )
            logger.info(f"Generated TaskSuggestionResponse with {len(response.suggestions)} suggestions")
            return response
            
        except Exception as e:
            logger.error(f"Error generating task suggestions: {e}")
            # Return fallback suggestions
            return self._get_fallback_suggestions(request)
    
    def _build_suggestion_prompt(self, 
                               request: TaskSuggestionRequest,
                               existing_tasks: List,
                               user_context: Optional[Dict[str, Any]]) -> str:
        """Build a comprehensive prompt for AI task suggestions."""
        
        # Analyze existing tasks
        task_summary = self._analyze_existing_tasks(existing_tasks)
        
        # Build user context
        context_info = ""
        if user_context:
            context_info = f"""
User Profile Context:
- Name: {user_context.get('name', 'Not provided')}
- Role/Profession: {user_context.get('profession', 'Not provided')}
- Work Schedule: {user_context.get('schedule', 'Not provided')}
- Current Goals: {user_context.get('goals', 'Not provided')}
"""

        prompt = f"""You are AURA, an AI assistant specializing in intelligent task management and productivity optimization. 

TASK SUGGESTION REQUEST:
Context: {request.user_context}
User Preferences: {request.preferences}
Number of suggestions needed: {request.num_suggestions}
Priority preference: {request.priority_preference or 'No preference'}
Available time: {request.time_available or 'Not specified'} minutes

{context_info}

EXISTING TASK ANALYSIS:
{task_summary}

INSTRUCTIONS:
1. Analyze the provided context and existing tasks
2. Generate {request.num_suggestions} specific, actionable task suggestions
3. Each suggestion should be:
   - Relevant to the context provided
   - Realistic and achievable
   - Well-structured with clear outcomes
   - Appropriately prioritized
   - Time-estimated based on complexity

4. Format your response as a JSON structure:
{{
    "context_analysis": "Your analysis of the user's current situation and productivity patterns",
    "suggestions": [
        {{
            "title": "Clear, actionable task title",
            "description": "Detailed description of what needs to be done",
            "priority": "low|medium|high",
            "estimated_duration": <minutes_as_integer>,
            "tags": ["tag1", "tag2"],
            "reasoning": "Why this task is important and relevant right now"
        }}
    ]
}}

FOCUS ON:
- Productivity improvement
- Goal alignment
- Time management
- Work-life balance
- Skill development
- Project advancement

Generate intelligent, personalized task suggestions now:"""

        return prompt
    
    def _analyze_existing_tasks(self, tasks: List) -> str:
        """Analyze existing tasks to provide context for new suggestions."""
        if not tasks:
            return "No existing tasks found. This appears to be a new user starting fresh."
        
        # Analyze task patterns
        total_tasks = len(tasks)
        completed_tasks = len([t for t in tasks if t.status == "completed"])
        high_priority_tasks = len([t for t in tasks if t.priority == "high"])
        
        # Get common tags
        all_tags = []
        for task in tasks:
            all_tags.extend(task.tags)
        
        common_tags = {}
        for tag in all_tags:
            common_tags[tag] = common_tags.get(tag, 0) + 1
        
        top_tags = sorted(common_tags.items(), key=lambda x: x[1], reverse=True)[:5]
        
        analysis = f"""
Total tasks: {total_tasks}
Completion rate: {(completed_tasks/total_tasks)*100:.1f}%
High priority tasks: {high_priority_tasks}
Common focus areas: {', '.join([tag[0] for tag in top_tags[:3]])}
Recent task titles: {', '.join([t.title for t in tasks[:3]])}
"""
        
        return analysis.strip()
    
    def _parse_ai_suggestions(self, ai_response: str, request: TaskSuggestionRequest) -> List[TaskSuggestion]:
        """Parse AI response to extract task suggestions."""
        logger.info(f"AI response length: {len(ai_response)}")
        logger.info(f"AI response preview: {ai_response[:500]}...")
        
        try:
            # Try to extract JSON from the response
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            
            logger.info(f"JSON bounds: start={json_start}, end={json_end}")
            
            if json_start != -1 and json_end > json_start:
                json_str = ai_response[json_start:json_end]
                logger.info(f"Extracted JSON: {json_str[:200]}...")
                
                data = json.loads(json_str)
                logger.info(f"Parsed JSON data keys: {list(data.keys())}")
                
                suggestions = []
                suggestions_data = data.get('suggestions', [])
                logger.info(f"Found {len(suggestions_data)} suggestions in response")
                
                for i, suggestion_data in enumerate(suggestions_data):
                    logger.info(f"Processing suggestion {i}: {suggestion_data}")
                    try:
                        suggestion = TaskSuggestion(
                            title=suggestion_data.get('title', 'AI Generated Task'),
                            description=suggestion_data.get('description', 'Task description'),
                            priority=TaskPriority(suggestion_data.get('priority', 'medium')),
                            estimated_duration=suggestion_data.get('estimated_duration', 30),
                            tags=suggestion_data.get('tags', []),
                            reasoning=suggestion_data.get('reasoning', suggestion_data.get('rationale', 'AI recommended this task'))
                        )
                        suggestions.append(suggestion)
                        logger.info(f"Successfully created suggestion: {suggestion.title}")
                    except Exception as e:
                        logger.error(f"Error creating suggestion {i}: {e}")
                        continue
                
                final_suggestions = suggestions[:request.num_suggestions]
                logger.info(f"Returning {len(final_suggestions)} suggestions")
                return final_suggestions
            else:
                logger.warning("No valid JSON structure found in AI response")
            
        except Exception as e:
            logger.error(f"Error parsing AI suggestions: {e}")
            logger.error(f"AI response: {ai_response}")
        
        # Fallback parsing if JSON parsing fails
        logger.info("Using fallback parsing method")
        return self._parse_ai_suggestions_fallback(ai_response, request)
    
    def _parse_ai_suggestions_fallback(self, ai_response: str, request: TaskSuggestionRequest) -> List[TaskSuggestion]:
        """Fallback method to parse AI suggestions if JSON parsing fails."""
        suggestions = []
        
        # Simple pattern matching for task suggestions
        lines = ai_response.split('\n')
        current_suggestion = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('Title:') or line.startswith('title:'):
                if current_suggestion:
                    suggestions.append(self._create_suggestion_from_dict(current_suggestion))
                current_suggestion = {'title': line.split(':', 1)[1].strip()}
            elif line.startswith('Description:') or line.startswith('description:'):
                current_suggestion['description'] = line.split(':', 1)[1].strip()
            elif line.startswith('Priority:') or line.startswith('priority:'):
                current_suggestion['priority'] = line.split(':', 1)[1].strip().lower()
            elif line.startswith('Duration:') or line.startswith('duration:'):
                try:
                    duration_str = line.split(':', 1)[1].strip()
                    duration = int(''.join(filter(str.isdigit, duration_str)))
                    current_suggestion['estimated_duration'] = duration
                except Exception:
                    current_suggestion['estimated_duration'] = 30
        
        if current_suggestion:
            suggestions.append(self._create_suggestion_from_dict(current_suggestion))
        
        # Ensure we have the requested number of suggestions
        while len(suggestions) < request.num_suggestions:
            suggestions.append(TaskSuggestion(
                title=f"AI Suggested Task {len(suggestions) + 1}",
                description="A productivity-focused task suggested by AI",
                priority=request.priority_preference or TaskPriority.MEDIUM,
                estimated_duration=request.time_available or 30,
                tags=["ai-suggested"],
                reasoning="Generated to help improve productivity"
            ))
        
        return suggestions[:request.num_suggestions]
    
    def _create_suggestion_from_dict(self, data: Dict[str, Any]) -> TaskSuggestion:
        """Create a TaskSuggestion from a dictionary."""
        return TaskSuggestion(
            title=data.get('title', 'AI Generated Task'),
            description=data.get('description', 'Task description'),
            priority=TaskPriority(data.get('priority', 'medium')),
            estimated_duration=data.get('estimated_duration', 30),
            tags=data.get('tags', ['ai-suggested']),
            reasoning=data.get('reasoning', data.get('rationale', 'AI recommended this task'))
        )
    
    def _extract_context_analysis(self, ai_response: str) -> str:
        """Extract context analysis from AI response."""
        try:
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = ai_response[json_start:json_end]
                data = json.loads(json_str)
                return data.get('context_analysis', 'AI analyzed your context and provided relevant suggestions.')
        except Exception:
            pass
        
        # Fallback: extract first paragraph as analysis
        lines = ai_response.split('\n')
        for line in lines:
            if len(line.strip()) > 50:  # Substantial content
                return line.strip()
        
        return "AI analyzed your current situation and generated personalized task suggestions to improve your productivity."
    
    def _get_fallback_suggestions(self, request: TaskSuggestionRequest) -> TaskSuggestionResponse:
        """Generate fallback suggestions if AI fails."""
        fallback_suggestions = [
            TaskSuggestion(
                title="Review and organize current projects",
                description="Take time to review all ongoing projects and organize them by priority and deadline",
                priority=TaskPriority.MEDIUM,
                estimated_duration=45,
                tags=["organization", "productivity"],
                reasoning="Regular project review helps maintain focus and prevents tasks from falling through the cracks"
            ),
            TaskSuggestion(
                title="Plan tomorrow's priorities",
                description="Identify the top 3 most important tasks for tomorrow and prepare necessary resources",
                priority=TaskPriority.HIGH,
                estimated_duration=20,
                tags=["planning", "productivity"],
                reasoning="Daily planning improves focus and helps start the next day with clear direction"
            ),
            TaskSuggestion(
                title="Clear and organize workspace",
                description="Organize your physical and digital workspace to improve focus and efficiency",
                priority=TaskPriority.LOW,
                estimated_duration=30,
                tags=["organization", "environment"],
                reasoning="A clean workspace reduces distractions and improves mental clarity"
            ),
            TaskSuggestion(
                title="Review and update goals",
                description="Assess progress on current goals and adjust them if necessary",
                priority=TaskPriority.MEDIUM,
                estimated_duration=35,
                tags=["goals", "reflection"],
                reasoning="Regular goal review ensures you're working on what matters most"
            ),
            TaskSuggestion(
                title="Learn something new related to your field",
                description="Spend time learning a new skill or concept that can advance your career or projects",
                priority=TaskPriority.MEDIUM,
                estimated_duration=60,
                tags=["learning", "development"],
                reasoning="Continuous learning is essential for professional growth and staying competitive"
            )
        ]
        
        return TaskSuggestionResponse(
            suggestions=fallback_suggestions[:request.num_suggestions],
            context_analysis="AI service is temporarily unavailable. Here are some general productivity suggestions."
        )
    
    async def create_task_from_suggestion(self, 
                                        suggestion: TaskSuggestion, 
                                        user_id: str,
                                        ai_context: str) -> 'TaskInDB':
        """Create a task from an AI suggestion."""
        task_data = TaskCreate(
            title=suggestion.title,
            description=suggestion.description,
            priority=suggestion.priority,
            tags=suggestion.tags,
            source=TaskSource.AI_SUGGESTED,
            estimated_duration=suggestion.estimated_duration,
            ai_context=ai_context
        )
        
        return await self.task_service.create_task(task_data, user_id)
    
    async def analyze_task_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze user's task completion patterns and provide insights."""
        try:
            tasks = await self.task_service.get_user_tasks(user_id, limit=100)
            
            # Analyze patterns
            analysis = {
                "productivity_score": self._calculate_productivity_score(tasks),
                "completion_patterns": self._analyze_completion_patterns(tasks),
                "priority_distribution": self._analyze_priority_distribution(tasks),
                "time_estimation_accuracy": self._analyze_time_estimation(tasks),
                "recommendations": await self._generate_productivity_recommendations(tasks, user_id)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing task patterns: {e}")
            return {"error": "Failed to analyze task patterns"}
    
    def _calculate_productivity_score(self, tasks: List) -> float:
        """Calculate a productivity score based on task completion patterns."""
        if not tasks:
            return 0.0
        
        completed_tasks = [t for t in tasks if t.status == "completed"]
        completion_rate = len(completed_tasks) / len(tasks)
        
        # Factor in priority completion
        high_priority_completed = len([t for t in completed_tasks if t.priority == "high"])
        high_priority_total = len([t for t in tasks if t.priority == "high"])
        priority_score = high_priority_completed / high_priority_total if high_priority_total > 0 else 1.0
        
        # Factor in timeliness (tasks completed before due date)
        timely_completion = 0.8  # Placeholder - would need due date analysis
        
        productivity_score = (completion_rate * 0.4 + priority_score * 0.4 + timely_completion * 0.2) * 100
        
        return round(productivity_score, 1)
    
    def _analyze_completion_patterns(self, tasks: List) -> Dict[str, Any]:
        """Analyze when and how tasks are typically completed."""
        completed_tasks = [t for t in tasks if t.status == "completed" and t.completed_at]
        
        if not completed_tasks:
            return {"message": "Not enough completion data"}
        
        # Analyze completion times, days, patterns
        return {
            "total_completed": len(completed_tasks),
            "avg_completion_time": "Analysis would require more detailed time tracking",
            "peak_productivity_hours": "Analysis would require completion time data"
        }
    
    def _analyze_priority_distribution(self, tasks: List) -> Dict[str, int]:
        """Analyze how tasks are distributed by priority."""
        distribution = {"high": 0, "medium": 0, "low": 0}
        
        for task in tasks:
            distribution[task.priority] = distribution.get(task.priority, 0) + 1
        
        return distribution
    
    def _analyze_time_estimation(self, tasks: List) -> Dict[str, Any]:
        """Analyze accuracy of time estimations."""
        tasks_with_times = [t for t in tasks if hasattr(t, 'estimated_duration') and hasattr(t, 'actual_duration') 
                           and t.estimated_duration and t.actual_duration]
        
        if not tasks_with_times:
            return {"message": "Not enough time tracking data"}
        
        # Calculate estimation accuracy
        accuracy_scores = []
        for task in tasks_with_times:
            if task.estimated_duration > 0:
                accuracy = 1 - abs(task.actual_duration - task.estimated_duration) / task.estimated_duration
                accuracy_scores.append(max(0, accuracy))
        
        avg_accuracy = sum(accuracy_scores) / len(accuracy_scores) if accuracy_scores else 0
        
        return {
            "estimation_accuracy": round(avg_accuracy * 100, 1),
            "tasks_analyzed": len(tasks_with_times)
        }
    
    async def _generate_productivity_recommendations(self, tasks: List, user_id: str) -> List[str]:
        """Generate AI-powered productivity recommendations."""
        try:
            # Build context about user's task patterns
            context = f"""
User has {len(tasks)} total tasks.
Completed: {len([t for t in tasks if t.status == 'completed'])}
In Progress: {len([t for t in tasks if t.status == 'in-progress'])}
Pending: {len([t for t in tasks if t.status == 'pending'])}

Analyze this task data and provide 3-5 specific, actionable productivity recommendations.
Focus on practical advice for better task management, time allocation, and goal achievement.
"""
            
            ai_response = await self.ai_service.chat_completion(
                message=context,
                temperature=0.8,
                max_tokens=500
            )
            
            if ai_response["success"]:
                # Extract recommendations from AI response
                recommendations = []
                lines = ai_response["message"].split('\n')
                for line in lines:
                    line = line.strip()
                    if line and (line.startswith('-') or line.startswith('•') or line.startswith('1.') or line.startswith('2.')):
                        recommendations.append(line.lstrip('-•1234567890. '))
                
                return recommendations[:5] if recommendations else self._get_default_recommendations()
            
        except Exception as e:
            logger.error(f"Error generating AI recommendations: {e}")
        
        return self._get_default_recommendations()
    
    def _get_default_recommendations(self) -> List[str]:
        """Get default productivity recommendations."""
        return [
            "Break large tasks into smaller, manageable subtasks",
            "Use time-blocking to dedicate specific periods to focused work",
            "Review and prioritize your tasks daily using the Eisenhower Matrix",
            "Set realistic deadlines and build in buffer time for unexpected delays",
            "Regularly review completed tasks to identify patterns and improve estimation"
        ]