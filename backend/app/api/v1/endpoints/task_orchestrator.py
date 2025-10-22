"""
Task Orchestrator API endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid

router = APIRouter()

class BatchTask(BaseModel):
    id: str
    title: str
    description: str
    estimated_duration: int  # minutes
    priority: str
    dependencies: List[str]
    tags: List[str]
    batch_id: Optional[str] = None

class TaskDependency(BaseModel):
    task_id: str
    depends_on: str
    dependency_type: str  # "blocks", "enables", "related"
    strength: float  # 0.0 to 1.0

class OptimizationInsight(BaseModel):
    type: str
    title: str
    description: str
    impact: str  # "high", "medium", "low" 
    action_items: List[str]
    estimated_time_savings: int  # minutes per week

# Mock data storage
batch_tasks = {}
task_dependencies = []
optimization_insights = []

@router.get("/batch-tasks")
async def get_batch_tasks(user_id: str):
    """Get tasks that can be batched together"""
    try:
        # Mock batch task suggestions
        mock_batches = [
            {
                "batch_id": "email_batch_1",
                "batch_type": "communication",
                "title": "Email Processing Batch",
                "description": "Process all pending emails in one focused session",
                "estimated_time_saving": 25,  # minutes
                "tasks": [
                    {
                        "id": "task_1",
                        "title": "Respond to client emails",
                        "estimated_duration": 15,
                        "priority": "high"
                    },
                    {
                        "id": "task_2", 
                        "title": "Review team updates",
                        "estimated_duration": 10,
                        "priority": "medium"
                    },
                    {
                        "id": "task_3",
                        "title": "Send project status report",
                        "estimated_duration": 20,
                        "priority": "high"
                    }
                ],
                "suggested_time_slot": "09:00-10:00",
                "reasoning": "Similar context switching overhead, all communication-based"
            },
            {
                "batch_id": "planning_batch_1", 
                "batch_type": "planning",
                "title": "Weekly Planning Batch",
                "description": "Complete all planning activities together",
                "estimated_time_saving": 15,
                "tasks": [
                    {
                        "id": "task_4",
                        "title": "Review weekly goals",
                        "estimated_duration": 10,
                        "priority": "medium"
                    },
                    {
                        "id": "task_5",
                        "title": "Plan next week's priorities", 
                        "estimated_duration": 20,
                        "priority": "high"
                    },
                    {
                        "id": "task_6",
                        "title": "Update project timeline",
                        "estimated_duration": 15,
                        "priority": "medium"
                    }
                ],
                "suggested_time_slot": "16:00-17:00", 
                "reasoning": "Strategic thinking tasks benefit from dedicated focus time"
            }
        ]
        
        return {
            "batch_suggestions": mock_batches,
            "total_potential_savings": sum(b["estimated_time_saving"] for b in mock_batches),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting batch tasks: {str(e)}")

@router.post("/create-batch")
async def create_task_batch(batch_data: Dict[str, Any]):
    """Create a new task batch"""
    try:
        batch_id = str(uuid.uuid4())
        
        batch = {
            "id": batch_id,
            "title": batch_data.get("title", "New Task Batch"),
            "description": batch_data.get("description", ""),
            "task_ids": batch_data.get("task_ids", []),
            "scheduled_time": batch_data.get("scheduled_time"),
            "estimated_duration": batch_data.get("estimated_duration", 60),
            "created_at": datetime.now().isoformat(),
            "status": "scheduled"
        }
        
        batch_tasks[batch_id] = batch
        
        return {
            "message": "Task batch created successfully",
            "batch": batch
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating batch: {str(e)}")

@router.get("/dependencies")
async def get_task_dependencies(user_id: str):
    """Get task dependencies and blocking relationships"""
    try:
        # Mock dependency data
        dependencies = [
            TaskDependency(
                task_id="task_a",
                depends_on="task_b",
                dependency_type="blocks",
                strength=0.9
            ),
            TaskDependency(
                task_id="task_c", 
                depends_on="task_a",
                dependency_type="enables",
                strength=0.7
            ),
            TaskDependency(
                task_id="task_d",
                depends_on="task_c",
                dependency_type="related",
                strength=0.5
            )
        ]
        
        # Dependency analysis
        analysis = {
            "total_dependencies": len(dependencies),
            "blocking_dependencies": len([d for d in dependencies if d.dependency_type == "blocks"]),
            "critical_path_tasks": ["task_b", "task_a", "task_c"],
            "bottleneck_tasks": ["task_b"],
            "parallel_opportunities": [
                {
                    "tasks": ["task_e", "task_f"],
                    "estimated_time_saving": 30,
                    "reasoning": "These tasks have no dependencies and can run in parallel"
                }
            ],
            "recommendations": [
                "Focus on completing task_b first to unblock dependent tasks",
                "Consider breaking down task_b into smaller, parallelizable subtasks",
                "Schedule task_e and task_f simultaneously to save time"
            ]
        }
        
        return {
            "dependencies": dependencies,
            "analysis": analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dependencies: {str(e)}")

@router.get("/optimization-insights") 
async def get_optimization_insights(
    user_id: str,
    days: int = Query(default=30, ge=7, le=90)
):
    """Get AI-powered task optimization insights"""
    try:
        insights = [
            OptimizationInsight(
                type="scheduling",
                title="Optimize Deep Work Blocks",
                description="Your productivity is 40% higher during 9-11 AM. Schedule complex tasks during this window.",
                impact="high",
                action_items=[
                    "Move coding/writing tasks to 9-11 AM slot",
                    "Schedule meetings outside of peak focus time",
                    "Use 9-11 AM for single-task focus (no multitasking)"
                ],
                estimated_time_savings=120  # 2 hours per week
            ),
            OptimizationInsight(
                type="batching",
                title="Batch Similar Tasks",
                description="You switch between task types 15 times per day, losing 3 minutes per switch.",
                impact="medium", 
                action_items=[
                    "Group all email tasks into 2-3 dedicated time blocks",
                    "Batch administrative tasks on specific days",
                    "Create themed work blocks (e.g., 'Communication Tuesday mornings')"
                ],
                estimated_time_savings=45
            ),
            OptimizationInsight(
                type="delegation",
                title="Delegation Opportunities",
                description="30% of your tasks could be delegated or automated, freeing up 8 hours per week.",
                impact="high",
                action_items=[
                    "Identify routine tasks suitable for delegation",
                    "Create templates and processes for recurring work",
                    "Consider automation tools for data entry tasks"
                ],
                estimated_time_savings=480  # 8 hours
            ),
            OptimizationInsight(
                type="prioritization",
                title="Priority Alignment Issues",
                description="Low-priority tasks consume 25% of your time. Realigning priorities could boost effectiveness.",
                impact="medium",
                action_items=[
                    "Review and update task priorities weekly",
                    "Use the Eisenhower Matrix for priority classification",
                    "Set daily 'top 3' priorities and protect that time"
                ],
                estimated_time_savings=90
            ),
            OptimizationInsight(
                type="energy_management",
                title="Energy-Task Matching",
                description="Misalignment between energy levels and task complexity reduces efficiency by 30%.",
                impact="medium",
                action_items=[
                    "Track energy levels throughout the day",
                    "Schedule high-cognitive tasks during energy peaks",
                    "Reserve low-energy periods for routine tasks"
                ],
                estimated_time_savings=75
            )
        ]
        
        # Calculate total potential impact
        total_time_savings = sum(insight.estimated_time_savings for insight in insights)
        high_impact_count = len([i for i in insights if i.impact == "high"])
        
        return {
            "insights": insights,
            "summary": {
                "total_insights": len(insights),
                "high_impact_insights": high_impact_count,
                "total_potential_time_savings": total_time_savings,
                "weekly_hours_recovered": round(total_time_savings / 60, 1)
            },
            "top_recommendation": insights[0] if insights else None,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting insights: {str(e)}")

@router.post("/optimize-schedule")
async def optimize_task_schedule(schedule_data: Dict[str, Any]):
    """Optimize task schedule based on constraints and preferences"""
    try:
        user_id = schedule_data.get("user_id")
        tasks = schedule_data.get("tasks", [])
        constraints = schedule_data.get("constraints", {})
        
        # Mock optimization results
        optimized_schedule = {
            "schedule_id": str(uuid.uuid4()),
            "optimization_score": 85.5,
            "improvements": [
                "Moved high-complexity tasks to morning peak focus time",
                "Batched similar tasks to reduce context switching",
                "Balanced workload across available time slots",
                "Respected dependencies and deadline constraints"
            ],
            "time_blocks": [
                {
                    "start_time": "09:00",
                    "end_time": "11:00", 
                    "task_ids": ["task_1", "task_2"],
                    "focus_type": "deep_work",
                    "energy_requirement": "high"
                },
                {
                    "start_time": "11:00",
                    "end_time": "12:00",
                    "task_ids": ["task_3", "task_4"],
                    "focus_type": "communication", 
                    "energy_requirement": "medium"
                },
                {
                    "start_time": "14:00",
                    "end_time": "16:00",
                    "task_ids": ["task_5"],
                    "focus_type": "creative",
                    "energy_requirement": "medium"
                }
            ],
            "estimated_completion_time": "16:30",
            "buffer_time": 30,  # minutes
            "optimization_metrics": {
                "context_switches": 3,
                "energy_alignment_score": 90,
                "priority_alignment_score": 85,
                "deadline_compliance": 100
            }
        }
        
        return {
            "optimized_schedule": optimized_schedule,
            "original_duration": schedule_data.get("original_duration", 480),
            "optimized_duration": 450,
            "time_saved": 30,
            "confidence": 0.87
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing schedule: {str(e)}")

@router.get("/workload-balance")
async def get_workload_balance(
    user_id: str,
    period: str = Query(default="week", regex="^(day|week|month)$")
):
    """Analyze workload balance and distribution"""
    try:
        # Mock workload analysis
        analysis = {
            "period": period,
            "total_tasks": 28,
            "total_estimated_hours": 45.5,
            "average_daily_hours": 6.5,
            "peak_workload_day": "Wednesday", 
            "lightest_workload_day": "Friday",
            "workload_distribution": {
                "Monday": {"tasks": 6, "hours": 8.5, "load_percentage": 125},
                "Tuesday": {"tasks": 5, "hours": 7.0, "load_percentage": 100},
                "Wednesday": {"tasks": 8, "hours": 9.5, "load_percentage": 140},
                "Thursday": {"tasks": 4, "hours": 6.0, "load_percentage": 85},
                "Friday": {"tasks": 3, "hours": 4.5, "load_percentage": 65},
                "Saturday": {"tasks": 1, "hours": 5.0, "load_percentage": 70},
                "Sunday": {"tasks": 1, "hours": 5.0, "load_percentage": 70}
            },
            "balance_score": 72,  # 0-100, higher is better balanced
            "bottlenecks": [
                {
                    "day": "Wednesday",
                    "issue": "Overloaded with 40% above capacity",
                    "suggestion": "Move 2 tasks to Tuesday or Thursday"
                }
            ],
            "recommendations": [
                "Redistribute Wednesday's workload to achieve better balance",
                "Consider batching similar tasks on less busy days",
                "Use Friday's lighter load for planning and preparation",
                "Maintain weekend tasks as optional/flexible"
            ],
            "stress_indicators": {
                "consecutive_heavy_days": 2,
                "peak_load_ratio": 1.4,
                "recovery_time_available": True
            }
        }
        
        return analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing workload: {str(e)}")

@router.post("/apply-insight")
async def apply_optimization_insight(insight_data: Dict[str, Any]):
    """Apply an optimization insight to the user's workflow"""
    try:
        insight_id = insight_data.get("insight_id")
        user_id = insight_data.get("user_id")
        
        # Mock application result
        application_result = {
            "insight_id": insight_id,
            "applied_at": datetime.now().isoformat(),
            "changes_made": [
                "Created morning deep work block (9-11 AM)",
                "Moved 3 complex tasks to peak focus time",
                "Scheduled administrative tasks for afternoon",
                "Added 15-minute buffers between task blocks"
            ],
            "expected_benefits": [
                "20% reduction in task completion time",
                "Improved focus and concentration",
                "Better energy alignment with task complexity",
                "Reduced context switching overhead"
            ],
            "monitoring_period": 7,  # days to monitor effectiveness
            "success_metrics": [
                "Task completion rate",
                "Self-reported focus quality",
                "Time-to-completion for complex tasks",
                "Overall productivity score"
            ],
            "rollback_available": True
        }
        
        return {
            "message": "Optimization insight applied successfully",
            "result": application_result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error applying insight: {str(e)}")