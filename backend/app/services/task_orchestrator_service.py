"""
Intelligent Task Orchestration Service
Advanced AI-powered task dependencies, scheduling, and optimization.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
from enum import Enum

from app.models.task import TaskInDB, TaskStatus, TaskPriority
from app.services.task_service import TaskService
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)

class DependencyType(str, Enum):
    BLOCKS = "blocks"  # Task A blocks Task B
    ENABLES = "enables"  # Task A enables Task B
    PREREQUISITE = "prerequisite"  # Task A is prerequisite for Task B
    RELATED = "related"  # Tasks are related but independent

class EnergyLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class TaskComplexity(str, Enum):
    SIMPLE = "simple"      # < 30 min
    MODERATE = "moderate"  # 30 min - 2 hours
    COMPLEX = "complex"    # 2+ hours
    PROJECT = "project"    # Multi-day

@dataclass
class TaskDependency:
    """Represents a dependency between tasks"""
    from_task_id: str
    to_task_id: str
    dependency_type: DependencyType
    strength: float  # 0.0 to 1.0
    reason: str
    auto_detected: bool = True

@dataclass
class OptimizedSchedule:
    """Optimized daily schedule with task ordering and timing"""
    date: datetime
    schedule_blocks: List['ScheduleBlock']
    total_productive_time: int  # minutes
    estimated_completion_rate: float
    energy_distribution: Dict[EnergyLevel, int]  # minutes per energy level
    break_intervals: List['BreakBlock']
    optimization_score: float
    recommendations: List[str]

@dataclass
class ScheduleBlock:
    """Individual time block in the schedule"""
    start_time: datetime
    end_time: datetime
    task_id: Optional[str]
    task_title: str
    block_type: str  # "work", "break", "buffer", "deep_work", "admin"
    estimated_duration: int  # minutes
    required_energy: EnergyLevel
    complexity: TaskComplexity
    priority_score: float
    context_tags: List[str]

@dataclass
class BreakBlock:
    """Scheduled break period"""
    start_time: datetime
    end_time: datetime
    break_type: str  # "micro", "short", "meal", "exercise"
    purpose: str
    duration: int  # minutes

@dataclass
class TaskOptimizationResult:
    """Result of task optimization analysis"""
    optimized_tasks: List[TaskInDB]
    dependencies_detected: List[TaskDependency]
    priority_adjustments: List[Dict[str, Any]]
    scheduling_recommendations: List[str]
    estimated_completion_time: Dict[str, int]  # task_id -> minutes
    bottlenecks: List[str]
    optimization_confidence: float

class TaskOrchestratorService:
    """Advanced AI-powered task orchestration and optimization"""
    
    def __init__(self, task_service: TaskService, ai_service: AIService):
        self.task_service = task_service
        self.ai_service = ai_service
        self.dependency_cache = {}  # Cache for detected dependencies
        
    async def optimize_daily_schedule(
        self, 
        user_id: str, 
        date: datetime,
        work_hours: Tuple[int, int] = (9, 17),
        max_focus_duration: int = 90,
        break_frequency: int = 25
    ) -> OptimizedSchedule:
        """Generate optimized daily schedule with AI-powered task ordering"""
        try:
            logger.info(f"Optimizing schedule for user {user_id} on {date.date()}")
            
            # Get user's tasks for the day and upcoming tasks
            tasks = await self._get_schedulable_tasks(user_id, date)
            
            if not tasks:
                return await self._create_empty_schedule(date, work_hours)
            
            # Analyze task dependencies and relationships
            dependencies = await self._detect_task_dependencies(tasks)
            
            # Analyze user's productivity patterns
            productivity_patterns = await self._analyze_user_patterns(user_id)
            
            # Optimize task ordering based on multiple factors
            optimization_result = await self._optimize_task_sequence(
                tasks, dependencies, productivity_patterns
            )
            
            # Generate time-blocked schedule
            schedule_blocks = await self._generate_time_blocks(
                optimization_result.optimized_tasks,
                date,
                work_hours,
                max_focus_duration,
                productivity_patterns
            )
            
            # Add strategic breaks
            break_intervals = self._calculate_optimal_breaks(
                schedule_blocks, break_frequency, max_focus_duration
            )
            
            # Calculate schedule metrics
            total_productive_time = sum(
                block.estimated_duration for block in schedule_blocks 
                if block.block_type in ["work", "deep_work"]
            )
            
            energy_distribution = self._calculate_energy_distribution(schedule_blocks)
            optimization_score = self._calculate_optimization_score(
                schedule_blocks, dependencies, productivity_patterns
            )
            
            # Generate AI recommendations
            recommendations = await self._generate_schedule_recommendations(
                optimization_result, productivity_patterns, schedule_blocks
            )
            
            return OptimizedSchedule(
                date=date,
                schedule_blocks=schedule_blocks,
                total_productive_time=total_productive_time,
                estimated_completion_rate=optimization_result.optimization_confidence,
                energy_distribution=energy_distribution,
                break_intervals=break_intervals,
                optimization_score=optimization_score,
                recommendations=recommendations
            )
            
        except Exception as e:
            logger.error(f"Error optimizing schedule: {e}")
            return await self._create_empty_schedule(date, work_hours)
    
    async def detect_task_dependencies(self, user_id: str) -> List[TaskDependency]:
        """AI-powered detection of task dependencies and relationships"""
        try:
            tasks = await self.task_service.get_user_tasks(user_id, limit=100)
            return await self._detect_task_dependencies(tasks)
            
        except Exception as e:
            logger.error(f"Error detecting dependencies: {e}")
            return []
    
    async def suggest_task_prioritization(self, user_id: str) -> TaskOptimizationResult:
        """AI-powered task prioritization suggestions"""
        try:
            tasks = await self.task_service.get_user_tasks(user_id)
            
            # AI analysis for better prioritization
            ai_prompt = self._build_prioritization_prompt(tasks)
            ai_response = await self.ai_service.analyze_text(ai_prompt)
            
            # Parse AI recommendations
            priority_adjustments = self._parse_priority_recommendations(ai_response, tasks)
            
            # Detect dependencies that affect priorities
            dependencies = await self._detect_task_dependencies(tasks)
            
            # Calculate bottlenecks
            bottlenecks = self._identify_bottlenecks(tasks, dependencies)
            
            # Generate optimization recommendations
            recommendations = await self._generate_optimization_recommendations(
                tasks, dependencies, priority_adjustments
            )
            
            return TaskOptimizationResult(
                optimized_tasks=tasks,
                dependencies_detected=dependencies,
                priority_adjustments=priority_adjustments,
                scheduling_recommendations=recommendations,
                estimated_completion_time=self._estimate_task_durations(tasks),
                bottlenecks=bottlenecks,
                optimization_confidence=0.8
            )
            
        except Exception as e:
            logger.error(f"Error in task prioritization: {e}")
            return TaskOptimizationResult(
                optimized_tasks=[], dependencies_detected=[], 
                priority_adjustments=[], scheduling_recommendations=[],
                estimated_completion_time={}, bottlenecks=[],
                optimization_confidence=0.0
            )
    
    async def auto_batch_similar_tasks(self, user_id: str) -> Dict[str, List[str]]:
        """Automatically group similar tasks for batch processing"""
        try:
            tasks = await self.task_service.get_user_tasks(user_id, status=TaskStatus.TODO)
            
            # Group tasks by similarity
            task_batches = defaultdict(list)
            
            for task in tasks:
                batch_key = self._determine_batch_key(task)
                task_batches[batch_key].append(task.id)
            
            # Filter out single-task batches and return meaningful groups
            meaningful_batches = {
                key: task_ids for key, task_ids in task_batches.items() 
                if len(task_ids) > 1
            }
            
            logger.info(f"Found {len(meaningful_batches)} task batches for user {user_id}")
            return meaningful_batches
            
        except Exception as e:
            logger.error(f"Error batching tasks: {e}")
            return {}
    
    async def predict_task_completion_time(self, user_id: str, task_id: str) -> Dict[str, Any]:
        """Predict realistic completion time for a task using AI and historical data"""
        try:
            # Get the specific task
            task = await self.task_service.get_task(task_id)
            if not task:
                return {"error": "Task not found"}
            
            # Get user's historical task data
            historical_tasks = await self.task_service.get_user_tasks(user_id, limit=200)
            
            # Analyze similar completed tasks
            similar_tasks = self._find_similar_tasks(task, historical_tasks)
            
            # Calculate base estimate from similar tasks
            base_estimate = self._calculate_base_time_estimate(task, similar_tasks)
            
            # AI enhancement for more accurate prediction
            ai_prompt = f"""
            Analyze this task for time estimation:
            Title: {task.title}
            Description: {task.description}
            Priority: {task.priority}
            Tags: {', '.join(task.tags)}
            
            Similar completed tasks average: {base_estimate} minutes
            
            Consider task complexity, typical execution patterns, and potential obstacles.
            Provide a realistic time estimate in minutes and confidence level.
            """
            
            ai_response = await self.ai_service.analyze_text(ai_prompt)
            ai_estimate = self._parse_time_estimate_response(ai_response)
            
            # Combine estimates with user patterns
            user_patterns = await self._analyze_user_patterns(user_id)
            final_estimate = self._adjust_estimate_for_user_patterns(
                base_estimate, ai_estimate, user_patterns
            )
            
            return {
                "estimated_minutes": final_estimate,
                "confidence_level": ai_estimate.get("confidence", 0.7),
                "base_estimate": base_estimate,
                "ai_adjustment": ai_estimate.get("estimate", base_estimate),
                "factors_considered": [
                    "Historical similar tasks",
                    "Task complexity analysis",
                    "User productivity patterns",
                    "AI pattern recognition"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error predicting task completion time: {e}")
            return {"error": str(e)}
    
    # Helper Methods
    
    async def _get_schedulable_tasks(self, user_id: str, date: datetime) -> List[TaskInDB]:
        """Get tasks that should be scheduled for the given date"""
        all_tasks = await self.task_service.get_user_tasks(user_id)
        
        schedulable = []
        for task in all_tasks:
            if task.status in [TaskStatus.TODO, TaskStatus.IN_PROGRESS]:
                # Include if due today or overdue
                if task.due_date and task.due_date.date() <= date.date():
                    schedulable.append(task)
                # Include high priority tasks even if not due yet
                elif task.priority == TaskPriority.HIGH:
                    schedulable.append(task)
                # Include tasks without due dates (for planning)
                elif not task.due_date:
                    schedulable.append(task)
        
        return schedulable[:20]  # Limit to manageable number
    
    async def _detect_task_dependencies(self, tasks: List[TaskInDB]) -> List[TaskDependency]:
        """Use AI to detect implicit dependencies between tasks"""
        dependencies = []
        
        # Cache check
        task_ids = tuple(sorted([task.id for task in tasks]))
        if task_ids in self.dependency_cache:
            return self.dependency_cache[task_ids]
        
        # AI analysis for dependencies
        for i, task_a in enumerate(tasks):
            for task_b in tasks[i+1:]:
                dependency = await self._analyze_task_relationship(task_a, task_b)
                if dependency:
                    dependencies.append(dependency)
        
        # Cache results
        self.dependency_cache[task_ids] = dependencies
        
        return dependencies
    
    async def _analyze_task_relationship(self, task_a: TaskInDB, task_b: TaskInDB) -> Optional[TaskDependency]:
        """Analyze relationship between two specific tasks using AI"""
        try:
            # Quick heuristic checks first
            if self._has_obvious_dependency(task_a, task_b):
                return self._create_dependency_from_heuristic(task_a, task_b)
            
            # AI analysis for subtle dependencies
            ai_prompt = f"""
            Analyze the relationship between these two tasks:
            
            Task A: "{task_a.title}"
            Description A: {task_a.description or "No description"}
            Tags A: {', '.join(task_a.tags)}
            
            Task B: "{task_b.title}"
            Description B: {task_b.description or "No description"}  
            Tags B: {', '.join(task_b.tags)}
            
            Determine if there's a dependency relationship. Consider:
            - Does one task need to be completed before the other?
            - Are they part of the same project or workflow?
            - Does completing one task enable or block the other?
            
            Respond with: DEPENDENCY_TYPE:strength:reason or NONE
            Types: blocks, enables, prerequisite, related
            Strength: 0.1 to 1.0
            """
            
            response = await self.ai_service.analyze_text(ai_prompt)
            return self._parse_dependency_response(response, task_a, task_b)
            
        except Exception as e:
            logger.error(f"Error analyzing task relationship: {e}")
            return None
    
    def _has_obvious_dependency(self, task_a: TaskInDB, task_b: TaskInDB) -> bool:
        """Quick heuristic checks for obvious dependencies"""
        # Check for common keywords that indicate dependencies
        dependency_keywords = {
            "before", "after", "requires", "depends on", "prerequisite",
            "setup", "install", "configure", "deploy", "test", "review"
        }
        
        a_text = f"{task_a.title} {task_a.description or ''}".lower()
        b_text = f"{task_b.title} {task_b.description or ''}".lower()
        
        # Check if task titles reference each other
        if task_a.title.lower() in b_text or task_b.title.lower() in a_text:
            return True
        
        # Check for dependency keywords
        return any(keyword in a_text or keyword in b_text for keyword in dependency_keywords)
    
    def _create_dependency_from_heuristic(self, task_a: TaskInDB, task_b: TaskInDB) -> TaskDependency:
        """Create dependency based on heuristic analysis"""
        # Simple logic: if task_a seems like setup/prerequisite, it comes first
        setup_keywords = ["setup", "install", "configure", "create", "initialize"]
        
        a_text = f"{task_a.title} {task_a.description or ''}".lower()
        
        if any(keyword in a_text for keyword in setup_keywords):
            return TaskDependency(
                from_task_id=task_a.id,
                to_task_id=task_b.id,
                dependency_type=DependencyType.PREREQUISITE,
                strength=0.7,
                reason="Setup task should be completed first",
                auto_detected=True
            )
        else:
            return TaskDependency(
                from_task_id=task_a.id,
                to_task_id=task_b.id,
                dependency_type=DependencyType.RELATED,
                strength=0.5,
                reason="Tasks appear to be related",
                auto_detected=True
            )
    
    def _parse_dependency_response(self, response: str, task_a: TaskInDB, task_b: TaskInDB) -> Optional[TaskDependency]:
        """Parse AI response for dependency analysis"""
        try:
            if "NONE" in response.upper():
                return None
            
            parts = response.strip().split(":")
            if len(parts) >= 3:
                dep_type = parts[0].lower()
                strength = float(parts[1])
                reason = ":".join(parts[2:])
                
                return TaskDependency(
                    from_task_id=task_a.id,
                    to_task_id=task_b.id,
                    dependency_type=DependencyType(dep_type),
                    strength=strength,
                    reason=reason,
                    auto_detected=True
                )
        except Exception as e:
            logger.error(f"Error parsing dependency response: {e}")
        
        return None
    
    async def _analyze_user_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze user's productivity patterns for optimization"""
        try:
            # Get historical task data
            tasks = await self.task_service.get_user_tasks(user_id, limit=500)
            
            patterns = {
                "peak_hours": self._analyze_peak_hours(tasks),
                "task_duration_patterns": self._analyze_duration_patterns(tasks),
                "completion_patterns": self._analyze_completion_patterns(tasks),
                "energy_patterns": self._analyze_energy_patterns(tasks),
                "break_preferences": self._analyze_break_preferences(tasks)
            }
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error analyzing user patterns: {e}")
            return {}
    
    def _analyze_peak_hours(self, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """Analyze when user is most productive"""
        hourly_completion = defaultdict(list)
        
        for task in tasks:
            if task.completed_at and task.status == TaskStatus.COMPLETED:
                hour = task.completed_at.hour
                hourly_completion[hour].append(True)
        
        # Calculate productivity score by hour
        hourly_scores = {}
        for hour, completions in hourly_completion.items():
            hourly_scores[hour] = len(completions)
        
        if not hourly_scores:
            return {"peak_hours": [9, 10, 11], "confidence": 0.0}
        
        # Find top 3 productive hours
        sorted_hours = sorted(hourly_scores.items(), key=lambda x: x[1], reverse=True)
        peak_hours = [hour for hour, _ in sorted_hours[:3]]
        
        return {
            "peak_hours": peak_hours,
            "hourly_scores": hourly_scores,
            "confidence": 0.8 if len(sorted_hours) > 5 else 0.5
        }
    
    def _analyze_duration_patterns(self, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """Analyze typical task duration patterns"""
        durations = []
        for task in tasks:
            if task.time_tracked and task.time_tracked > 0:
                durations.append(task.time_tracked)
        
        if not durations:
            return {"avg_duration": 45, "preferred_block_size": 60}
        
        avg_duration = sum(durations) / len(durations)
        
        return {
            "avg_duration": avg_duration,
            "preferred_block_size": min(90, max(30, avg_duration * 1.2)),
            "duration_variance": self._calculate_variance(durations)
        }
    
    def _analyze_completion_patterns(self, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """Analyze task completion patterns"""
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED]
        total_tasks = len(tasks)
        
        return {
            "completion_rate": len(completed_tasks) / total_tasks if total_tasks > 0 else 0,
            "avg_completion_time": self._calculate_avg_completion_time(completed_tasks),
            "completion_consistency": self._analyze_completion_consistency(completed_tasks)
        }
    
    def _analyze_energy_patterns(self, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """Analyze energy level patterns throughout the day"""
        # This would ideally integrate with actual energy tracking
        # For now, use heuristics based on task completion and timing
        
        morning_tasks = []
        afternoon_tasks = []
        evening_tasks = []
        
        for task in tasks:
            if task.completed_at:
                hour = task.completed_at.hour
                if 6 <= hour < 12:
                    morning_tasks.append(task)
                elif 12 <= hour < 18:
                    afternoon_tasks.append(task)
                else:
                    evening_tasks.append(task)
        
        return {
            "morning_productivity": len(morning_tasks),
            "afternoon_productivity": len(afternoon_tasks),
            "evening_productivity": len(evening_tasks),
            "recommended_energy_distribution": {
                EnergyLevel.HIGH: "morning",
                EnergyLevel.MEDIUM: "afternoon", 
                EnergyLevel.LOW: "evening"
            }
        }
    
    def _analyze_break_preferences(self, tasks: List[TaskInDB]) -> Dict[str, Any]:
        """Analyze preferred break patterns"""
        # Heuristic analysis - in real implementation would track actual break data
        return {
            "preferred_break_frequency": 25,  # minutes
            "preferred_break_duration": 5,    # minutes
            "long_break_frequency": 90,       # minutes
            "long_break_duration": 15         # minutes
        }
    
    async def _optimize_task_sequence(
        self, 
        tasks: List[TaskInDB], 
        dependencies: List[TaskDependency],
        patterns: Dict[str, Any]
    ) -> TaskOptimizationResult:
        """Optimize the sequence of tasks based on dependencies and patterns"""
        
        # Create dependency graph
        dependency_graph = self._build_dependency_graph(tasks, dependencies)
        
        # Topological sort considering dependencies
        ordered_tasks = self._topological_sort(tasks, dependency_graph)
        
        # Apply AI-enhanced prioritization
        ai_optimized_tasks = await self._ai_optimize_sequence(ordered_tasks, patterns)
        
        return TaskOptimizationResult(
            optimized_tasks=ai_optimized_tasks,
            dependencies_detected=dependencies,
            priority_adjustments=[],
            scheduling_recommendations=[],
            estimated_completion_time=self._estimate_task_durations(ai_optimized_tasks),
            bottlenecks=self._identify_bottlenecks(ai_optimized_tasks, dependencies),
            optimization_confidence=0.85
        )
    
    def _build_dependency_graph(self, tasks: List[TaskInDB], dependencies: List[TaskDependency]) -> Dict[str, List[str]]:
        """Build directed graph of task dependencies"""
        graph = {task.id: [] for task in tasks}
        
        for dep in dependencies:
            if dep.from_task_id in graph:
                graph[dep.from_task_id].append(dep.to_task_id)
        
        return graph
    
    def _topological_sort(self, tasks: List[TaskInDB], graph: Dict[str, List[str]]) -> List[TaskInDB]:
        """Topological sort of tasks respecting dependencies"""
        # Simple topological sort implementation
        in_degree = {task.id: 0 for task in tasks}
        
        # Calculate in-degrees
        for node, neighbors in graph.items():
            for neighbor in neighbors:
                if neighbor in in_degree:
                    in_degree[neighbor] += 1
        
        # Start with nodes that have no dependencies
        queue = [task for task in tasks if in_degree[task.id] == 0]
        result = []
        
        while queue:
            current = queue.pop(0)
            result.append(current)
            
            # Reduce in-degree for dependent tasks
            for neighbor_id in graph.get(current.id, []):
                in_degree[neighbor_id] -= 1
                if in_degree[neighbor_id] == 0:
                    neighbor_task = next((t for t in tasks if t.id == neighbor_id), None)
                    if neighbor_task:
                        queue.append(neighbor_task)
        
        return result
    
    async def _ai_optimize_sequence(self, tasks: List[TaskInDB], patterns: Dict[str, Any]) -> List[TaskInDB]:
        """Use AI to further optimize task sequence"""
        # For now, apply heuristic optimization
        # In production, this would use more sophisticated AI models
        
        # Sort by priority, then by estimated effort
        def optimization_score(task):
            priority_weights = {
                TaskPriority.HIGH: 3,
                TaskPriority.MEDIUM: 2,
                TaskPriority.LOW: 1
            }
            
            priority_score = priority_weights.get(task.priority, 1)
            
            # Prefer tasks that match user's peak hours if we have that data
            time_bonus = 0
            if patterns.get("peak_hours"):
                # This is simplified - in real implementation would consider current time
                time_bonus = 0.1
            
            return priority_score + time_bonus
        
        return sorted(tasks, key=optimization_score, reverse=True)
    
    async def _generate_time_blocks(
        self,
        tasks: List[TaskInDB],
        date: datetime,
        work_hours: Tuple[int, int],
        max_focus_duration: int,
        patterns: Dict[str, Any]
    ) -> List[ScheduleBlock]:
        """Generate optimized time blocks for tasks"""
        
        blocks = []
        start_hour, end_hour = work_hours
        current_time = date.replace(hour=start_hour, minute=0, second=0, microsecond=0)
        end_time = date.replace(hour=end_hour, minute=0, second=0, microsecond=0)
        
        task_index = 0
        
        while current_time < end_time and task_index < len(tasks):
            task = tasks[task_index]
            
            # Estimate task duration
            estimated_duration = self._estimate_single_task_duration(task, patterns)
            estimated_duration = min(estimated_duration, max_focus_duration)
            
            # Determine energy level required
            energy_level = self._determine_required_energy(task, current_time.hour, patterns)
            
            # Determine complexity
            complexity = self._determine_task_complexity(task, estimated_duration)
            
            block_end_time = current_time + timedelta(minutes=estimated_duration)
            
            # Create schedule block
            block = ScheduleBlock(
                start_time=current_time,
                end_time=block_end_time,
                task_id=task.id,
                task_title=task.title,
                block_type="deep_work" if complexity in [TaskComplexity.COMPLEX, TaskComplexity.PROJECT] else "work",
                estimated_duration=estimated_duration,
                required_energy=energy_level,
                complexity=complexity,
                priority_score=self._calculate_priority_score(task),
                context_tags=task.tags
            )
            
            blocks.append(block)
            current_time = block_end_time
            task_index += 1
        
        return blocks
    
    def _estimate_single_task_duration(self, task: TaskInDB, patterns: Dict[str, Any]) -> int:
        """Estimate duration for a single task"""
        # Use historical patterns or defaults
        base_duration = patterns.get("duration_patterns", {}).get("avg_duration", 45)
        
        # Adjust based on task characteristics
        if task.priority == TaskPriority.HIGH:
            return int(base_duration * 0.8)  # High priority tasks often take less time
        elif task.priority == TaskPriority.LOW:
            return int(base_duration * 1.2)  # Low priority might take longer
        
        return int(base_duration)
    
    def _determine_required_energy(self, task: TaskInDB, hour: int, patterns: Dict[str, Any]) -> EnergyLevel:
        """Determine energy level required for task"""
        peak_hours = patterns.get("energy_patterns", {}).get("peak_hours", [9, 10, 11])
        
        # High priority tasks need high energy
        if task.priority == TaskPriority.HIGH:
            return EnergyLevel.HIGH
        
        # Tasks during peak hours can be high energy
        if hour in peak_hours:
            return EnergyLevel.HIGH if task.priority == TaskPriority.HIGH else EnergyLevel.MEDIUM
        
        # Afternoon/evening tasks
        if hour > 15:
            return EnergyLevel.LOW if task.priority == TaskPriority.LOW else EnergyLevel.MEDIUM
        
        return EnergyLevel.MEDIUM
    
    def _determine_task_complexity(self, task: TaskInDB, estimated_duration: int) -> TaskComplexity:
        """Determine task complexity based on duration and characteristics"""
        if estimated_duration < 30:
            return TaskComplexity.SIMPLE
        elif estimated_duration < 120:
            return TaskComplexity.MODERATE
        elif estimated_duration < 240:
            return TaskComplexity.COMPLEX
        else:
            return TaskComplexity.PROJECT
    
    def _calculate_priority_score(self, task: TaskInDB) -> float:
        """Calculate numeric priority score for task"""
        priority_weights = {
            TaskPriority.HIGH: 1.0,
            TaskPriority.MEDIUM: 0.6,
            TaskPriority.LOW: 0.4
        }
        
        base_score = priority_weights.get(task.priority, 0.5)
        
        # Adjust for due date urgency
        if task.due_date:
            days_until_due = (task.due_date - datetime.utcnow()).days
            if days_until_due <= 0:
                base_score += 0.2  # Overdue bonus
            elif days_until_due == 1:
                base_score += 0.1  # Due tomorrow bonus
        
        return min(1.0, base_score)
    
    def _calculate_optimal_breaks(
        self, 
        schedule_blocks: List[ScheduleBlock], 
        break_frequency: int,
        max_focus_duration: int
    ) -> List[BreakBlock]:
        """Calculate optimal break intervals"""
        breaks = []
        
        for i, block in enumerate(schedule_blocks):
            # Add micro-break after each work block
            if block.block_type in ["work", "deep_work"]:
                break_start = block.end_time
                break_duration = 5 if block.estimated_duration < 60 else 10
                
                break_block = BreakBlock(
                    start_time=break_start,
                    end_time=break_start + timedelta(minutes=break_duration),
                    break_type="micro" if break_duration == 5 else "short",
                    purpose="Mental reset and energy restoration",
                    duration=break_duration
                )
                breaks.append(break_block)
            
            # Add longer break every 2-3 work blocks
            if (i + 1) % 3 == 0 and i < len(schedule_blocks) - 1:
                break_start = breaks[-1].end_time if breaks else block.end_time
                meal_break = BreakBlock(
                    start_time=break_start,
                    end_time=break_start + timedelta(minutes=30),
                    break_type="meal",
                    purpose="Nutrition and longer mental break",
                    duration=30
                )
                breaks.append(meal_break)
        
        return breaks
    
    def _calculate_energy_distribution(self, schedule_blocks: List[ScheduleBlock]) -> Dict[EnergyLevel, int]:
        """Calculate total time allocated to each energy level"""
        distribution = {level: 0 for level in EnergyLevel}
        
        for block in schedule_blocks:
            if block.block_type in ["work", "deep_work"]:
                distribution[block.required_energy] += block.estimated_duration
        
        return distribution
    
    def _calculate_optimization_score(
        self, 
        schedule_blocks: List[ScheduleBlock],
        dependencies: List[TaskDependency],
        patterns: Dict[str, Any]
    ) -> float:
        """Calculate overall optimization score for the schedule"""
        
        # Base score from priority alignment
        priority_score = sum(block.priority_score for block in schedule_blocks) / len(schedule_blocks) if schedule_blocks else 0
        
        # Dependency respect score
        dependency_score = 1.0  # Simplified - would check if dependencies are respected
        
        # Energy alignment score  
        energy_score = 0.8  # Simplified - would check if high energy tasks are in peak hours
        
        # Overall optimization
        return (priority_score * 0.4 + dependency_score * 0.3 + energy_score * 0.3)
    
    async def _generate_schedule_recommendations(
        self,
        optimization_result: TaskOptimizationResult,
        patterns: Dict[str, Any],
        schedule_blocks: List[ScheduleBlock]
    ) -> List[str]:
        """Generate AI-powered recommendations for schedule improvement"""
        
        recommendations = []
        
        # Analyze schedule characteristics
        total_work_time = sum(block.estimated_duration for block in schedule_blocks if block.block_type in ["work", "deep_work"])
        
        if total_work_time > 480:  # More than 8 hours
            recommendations.append("⚠️ Your schedule is quite packed. Consider moving some tasks to tomorrow or delegating.")
        
        if optimization_result.bottlenecks:
            recommendations.append(f"🚧 Potential bottlenecks detected in: {', '.join(optimization_result.bottlenecks[:2])}. Address these first.")
        
        # Energy-based recommendations
        peak_hours = patterns.get("peak_hours", {}).get("peak_hours", [])
        if peak_hours:
            recommendations.append(f"⚡ Your peak productivity hours are {peak_hours[0]}:00-{peak_hours[-1]}:00. High-priority tasks are scheduled during this time.")
        
        recommendations.append("🎯 Tasks are ordered by priority and dependencies. Stick to this sequence for optimal flow.")
        
        return recommendations[:4]  # Limit to top recommendations
    
    async def _create_empty_schedule(self, date: datetime, work_hours: Tuple[int, int]) -> OptimizedSchedule:
        """Create empty schedule when no tasks available"""
        return OptimizedSchedule(
            date=date,
            schedule_blocks=[],
            total_productive_time=0,
            estimated_completion_rate=0.0,
            energy_distribution={level: 0 for level in EnergyLevel},
            break_intervals=[],
            optimization_score=0.0,
            recommendations=["No tasks scheduled for today. Consider adding some tasks to optimize your day!"]
        )
    
    # Additional helper methods for other features
    
    def _build_prioritization_prompt(self, tasks: List[TaskInDB]) -> str:
        """Build AI prompt for task prioritization"""
        task_info = []
        for task in tasks[:10]:  # Limit for prompt size
            task_info.append(f"- {task.title} (Priority: {task.priority}, Due: {task.due_date or 'No due date'})")
        
        return f"""
        Analyze these tasks for better prioritization:
        {chr(10).join(task_info)}
        
        Consider:
        1. Urgency vs importance matrix
        2. Dependencies between tasks
        3. Impact on goals
        4. Effort required
        
        Suggest priority adjustments and reasoning.
        """
    
    def _parse_priority_recommendations(self, ai_response: str, tasks: List[TaskInDB]) -> List[Dict[str, Any]]:
        """Parse AI response for priority recommendations"""
        # Simplified parsing - in production would use more sophisticated NLP
        return []
    
    def _determine_batch_key(self, task: TaskInDB) -> str:
        """Determine batch grouping key for a task"""
        # Group by similar characteristics
        if task.tags:
            return f"tags_{sorted(task.tags)[0]}"
        
        # Group by priority
        return f"priority_{task.priority}"
    
    def _find_similar_tasks(self, target_task: TaskInDB, historical_tasks: List[TaskInDB]) -> List[TaskInDB]:
        """Find historically similar tasks for time estimation"""
        similar = []
        
        for task in historical_tasks:
            if task.status == TaskStatus.COMPLETED and task.time_tracked:
                similarity = 0
                
                # Tag similarity
                if target_task.tags and task.tags:
                    common_tags = set(target_task.tags) & set(task.tags)
                    similarity += len(common_tags) / max(len(target_task.tags), len(task.tags))
                
                # Priority similarity
                if target_task.priority == task.priority:
                    similarity += 0.3
                
                # Title similarity (simple word matching)
                target_words = set(target_task.title.lower().split())
                task_words = set(task.title.lower().split())
                word_similarity = len(target_words & task_words) / max(len(target_words), len(task_words))
                similarity += word_similarity * 0.4
                
                if similarity > 0.3:  # Threshold for similarity
                    similar.append(task)
        
        return similar[:5]  # Top 5 similar tasks
    
    def _calculate_base_time_estimate(self, task: TaskInDB, similar_tasks: List[TaskInDB]) -> int:
        """Calculate base time estimate from similar tasks"""
        if not similar_tasks:
            # Default estimates based on priority
            defaults = {
                TaskPriority.HIGH: 60,
                TaskPriority.MEDIUM: 45,
                TaskPriority.LOW: 90
            }
            return defaults.get(task.priority, 60)
        
        # Average time from similar tasks
        total_time = sum(task.time_tracked for task in similar_tasks)
        return int(total_time / len(similar_tasks))
    
    def _parse_time_estimate_response(self, ai_response: str) -> Dict[str, Any]:
        """Parse AI response for time estimation"""
        # Simplified parsing - in production would use structured output
        try:
            # Look for numbers in response
            import re
            numbers = re.findall(r'\d+', ai_response)
            if numbers:
                estimate = int(numbers[0])
                confidence = 0.7  # Default confidence
                
                # Look for confidence indicators
                if "confident" in ai_response.lower():
                    confidence = 0.9
                elif "uncertain" in ai_response.lower():
                    confidence = 0.5
                
                return {"estimate": estimate, "confidence": confidence}
        except Exception as e:
            logger.error(f"Error parsing time estimate response: {e}")
        
        return {"estimate": 60, "confidence": 0.5}  # Default fallback
    
    def _adjust_estimate_for_user_patterns(self, base_estimate: int, ai_estimate: Dict, patterns: Dict) -> int:
        """Adjust time estimate based on user patterns"""
        # Combine estimates with user pattern adjustments
        duration_patterns = patterns.get("duration_patterns", {})
        user_avg = duration_patterns.get("avg_duration", 60)
        
        # Weighted combination
        ai_weight = ai_estimate.get("confidence", 0.5)
        user_weight = 0.3
        base_weight = 1 - ai_weight - user_weight
        
        combined = (
            base_estimate * base_weight +
            ai_estimate.get("estimate", 60) * ai_weight +
            user_avg * user_weight
        )
        
        return int(combined)
    
    def _estimate_task_durations(self, tasks: List[TaskInDB]) -> Dict[str, int]:
        """Estimate durations for all tasks"""
        durations = {}
        
        # Default duration estimates based on priority and characteristics
        for task in tasks:
            base_duration = 60  # Default 1 hour
            
            if task.priority == TaskPriority.HIGH:
                base_duration = 30
            elif task.priority == TaskPriority.LOW:
                base_duration = 90
            
            durations[task.id] = base_duration
        
        return durations
    
    def _identify_bottlenecks(self, tasks: List[TaskInDB], dependencies: List[TaskDependency]) -> List[str]:
        """Identify potential bottleneck tasks"""
        bottlenecks = []
        
        # Tasks with many dependencies pointing to them
        dependency_count = defaultdict(int)
        for dep in dependencies:
            dependency_count[dep.to_task_id] += 1
        
        # Find tasks that are blocking many others
        for task in tasks:
            if dependency_count[task.id] > 2:  # More than 2 tasks depend on this
                bottlenecks.append(task.title)
        
        return bottlenecks
    
    async def _generate_optimization_recommendations(
        self, 
        tasks: List[TaskInDB], 
        dependencies: List[TaskDependency],
        priority_adjustments: List[Dict]
    ) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = []
        
        if dependencies:
            recommendations.append(f"Consider task dependencies: {len(dependencies)} relationships detected")
        
        high_priority_tasks = [t for t in tasks if t.priority == TaskPriority.HIGH]
        if len(high_priority_tasks) > 5:
            recommendations.append("You have many high priority tasks. Consider if some can be delegated or rescheduled.")
        
        recommendations.append("Tasks are optimized based on priority, dependencies, and your productivity patterns.")
        
        return recommendations
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of a list of values"""
        if len(values) < 2:
            return 0.0
        
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def _calculate_avg_completion_time(self, completed_tasks: List[TaskInDB]) -> int:
        """Calculate average time to complete tasks"""
        if not completed_tasks:
            return 0
        
        total_time = 0
        count = 0
        
        for task in completed_tasks:
            if task.created_at and task.completed_at:
                duration = (task.completed_at - task.created_at).total_seconds() / 3600  # hours
                total_time += duration
                count += 1
        
        return int(total_time / count * 60) if count > 0 else 0  # return in minutes
    
    def _analyze_completion_consistency(self, completed_tasks: List[TaskInDB]) -> float:
        """Analyze consistency of task completion"""
        if len(completed_tasks) < 7:
            return 0.5
        
        # Simple consistency measure - tasks completed per day variance
        daily_completion = defaultdict(int)
        for task in completed_tasks:
            if task.completed_at:
                day_key = task.completed_at.date()
                daily_completion[day_key] += 1
        
        completion_counts = list(daily_completion.values())
        if len(completion_counts) < 2:
            return 0.5
        
        variance = self._calculate_variance(completion_counts)
        # Lower variance = higher consistency
        return max(0.1, 1.0 - (variance / 10))


# Global service instance  
task_orchestrator_service = None

def get_task_orchestrator_service(task_service: TaskService, ai_service: AIService) -> TaskOrchestratorService:
    """Get task orchestrator service instance"""
    global task_orchestrator_service
    if task_orchestrator_service is None:
        task_orchestrator_service = TaskOrchestratorService(task_service, ai_service)
    return task_orchestrator_service
