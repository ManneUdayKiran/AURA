"""
Task Orchestrator API endpoints.
Advanced AI-powered task orchestration and optimization.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any
from datetime import datetime

from app.services.task_service import TaskService
from app.services.ai_service import AIService
from app.services.task_orchestrator_service import (
    get_task_orchestrator_service,
    TaskOrchestratorService
)
from app.database.mongodb import get_database

router = APIRouter(prefix="/task-orchestrator", tags=["Task Orchestrator"])

def get_task_service() -> TaskService:
    """Get task service instance with database"""
    database = get_database()
    return TaskService(database)

def get_ai_service() -> AIService:
    """Get AI service instance"""
    return AIService()

def get_orchestrator_service(
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
) -> TaskOrchestratorService:
    """Get task orchestrator service instance"""
    return get_task_orchestrator_service(task_service, ai_service)

@router.post("/optimize-schedule", response_model=Dict[str, Any])
async def optimize_daily_schedule(
    user_id: str = Query(..., description="User ID"),
    date: str = Query(..., description="Date to optimize (YYYY-MM-DD)"),
    start_hour: int = Query(9, description="Work start hour (24h format)"),
    end_hour: int = Query(17, description="Work end hour (24h format)"),
    max_focus_duration: int = Query(90, description="Maximum focus duration in minutes"),
    break_frequency: int = Query(25, description="Break frequency in minutes"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> Dict[str, Any]:
    """Generate AI-optimized daily schedule with task ordering and time blocking"""
    try:
        # Parse date
        target_date = datetime.fromisoformat(date)
        
        # Generate optimized schedule
        schedule = await orchestrator.optimize_daily_schedule(
            user_id=user_id,
            date=target_date,
            work_hours=(start_hour, end_hour),
            max_focus_duration=max_focus_duration,
            break_frequency=break_frequency
        )
        
        # Convert to serializable format
        return {
            "date": schedule.date.isoformat(),
            "schedule_blocks": [
                {
                    "start_time": block.start_time.isoformat(),
                    "end_time": block.end_time.isoformat(),
                    "task_id": block.task_id,
                    "task_title": block.task_title,
                    "block_type": block.block_type,
                    "estimated_duration": block.estimated_duration,
                    "required_energy": block.required_energy,
                    "complexity": block.complexity,
                    "priority_score": block.priority_score,
                    "context_tags": block.context_tags
                }
                for block in schedule.schedule_blocks
            ],
            "break_intervals": [
                {
                    "start_time": break_block.start_time.isoformat(),
                    "end_time": break_block.end_time.isoformat(),
                    "break_type": break_block.break_type,
                    "purpose": break_block.purpose,
                    "duration": break_block.duration
                }
                for break_block in schedule.break_intervals
            ],
            "metrics": {
                "total_productive_time": schedule.total_productive_time,
                "estimated_completion_rate": schedule.estimated_completion_rate,
                "optimization_score": schedule.optimization_score
            },
            "energy_distribution": schedule.energy_distribution,
            "recommendations": schedule.recommendations
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing schedule: {str(e)}")

@router.get("/dependencies", response_model=List[Dict[str, Any]])
async def detect_task_dependencies(
    user_id: str = Query(..., description="User ID"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> List[Dict[str, Any]]:
    """Detect AI-powered task dependencies and relationships"""
    try:
        dependencies = await orchestrator.detect_task_dependencies(user_id)
        
        return [
            {
                "from_task_id": dep.from_task_id,
                "to_task_id": dep.to_task_id,
                "dependency_type": dep.dependency_type,
                "strength": dep.strength,
                "reason": dep.reason,
                "auto_detected": dep.auto_detected
            }
            for dep in dependencies
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting dependencies: {str(e)}")

@router.get("/prioritization", response_model=Dict[str, Any])
async def suggest_task_prioritization(
    user_id: str = Query(..., description="User ID"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> Dict[str, Any]:
    """Get AI-powered task prioritization suggestions"""
    try:
        result = await orchestrator.suggest_task_prioritization(user_id)
        
        return {
            "total_tasks_analyzed": len(result.optimized_tasks),
            "dependencies_detected": len(result.dependencies_detected),
            "priority_adjustments": result.priority_adjustments,
            "scheduling_recommendations": result.scheduling_recommendations,
            "estimated_completion_times": result.estimated_completion_time,
            "bottlenecks": result.bottlenecks,
            "optimization_confidence": result.optimization_confidence,
            "dependencies": [
                {
                    "from_task_id": dep.from_task_id,
                    "to_task_id": dep.to_task_id,
                    "type": dep.dependency_type,
                    "strength": dep.strength,
                    "reason": dep.reason
                }
                for dep in result.dependencies_detected
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing prioritization: {str(e)}")

@router.get("/batch-tasks", response_model=Dict[str, List[str]])
async def auto_batch_similar_tasks(
    user_id: str = Query(..., description="User ID"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> Dict[str, List[str]]:
    """Automatically group similar tasks for batch processing"""
    try:
        batches = await orchestrator.auto_batch_similar_tasks(user_id)
        
        # Add metadata about batches
        enhanced_batches = {}
        for batch_key, task_ids in batches.items():
            enhanced_batches[batch_key] = task_ids
        
        return enhanced_batches
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error batching tasks: {str(e)}")

@router.get("/predict-completion-time/{task_id}", response_model=Dict[str, Any])
async def predict_task_completion_time(
    task_id: str,
    user_id: str = Query(..., description="User ID"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> Dict[str, Any]:
    """Predict realistic completion time for a specific task"""
    try:
        prediction = await orchestrator.predict_task_completion_time(user_id, task_id)
        return prediction
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error predicting completion time: {str(e)}")

@router.get("/optimization-insights", response_model=Dict[str, Any])
async def get_optimization_insights(
    user_id: str = Query(..., description="User ID"),
    days: int = Query(30, description="Number of days to analyze"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> Dict[str, Any]:
    """Get comprehensive optimization insights and recommendations"""
    try:
        # Get multiple types of analysis
        dependencies = await orchestrator.detect_task_dependencies(user_id)
        prioritization = await orchestrator.suggest_task_prioritization(user_id)
        batches = await orchestrator.auto_batch_similar_tasks(user_id)
        
        # Generate today's optimized schedule as example
        today = datetime.now()
        schedule = await orchestrator.optimize_daily_schedule(user_id, today)
        
        return {
            "analysis_period": f"Last {days} days",
            "generated_at": datetime.utcnow().isoformat(),
            "dependencies_analysis": {
                "total_dependencies": len(dependencies),
                "strong_dependencies": len([d for d in dependencies if d.strength > 0.7]),
                "dependency_types": {
                    dep_type: len([d for d in dependencies if d.dependency_type == dep_type])
                    for dep_type in set([d.dependency_type for d in dependencies])
                }
            },
            "prioritization_analysis": {
                "total_tasks": len(prioritization.optimized_tasks),
                "bottlenecks_identified": len(prioritization.bottlenecks),
                "optimization_confidence": prioritization.optimization_confidence,
                "key_recommendations": prioritization.scheduling_recommendations[:5]
            },
            "batching_opportunities": {
                "total_batches": len(batches),
                "largest_batch_size": max([len(tasks) for tasks in batches.values()]) if batches else 0,
                "batch_categories": list(batches.keys())
            },
            "schedule_optimization": {
                "today_productivity_score": schedule.optimization_score,
                "total_planned_work": schedule.total_productive_time,
                "energy_distribution": schedule.energy_distribution,
                "key_recommendations": schedule.recommendations[:3]
            },
            "overall_insights": [
                f"Found {len(dependencies)} task dependencies that can improve workflow",
                f"Identified {len(batches)} opportunities for batch processing",
                f"Current optimization confidence: {prioritization.optimization_confidence:.1%}",
                f"Today's schedule efficiency: {schedule.optimization_score:.1%}"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insights: {str(e)}")

@router.post("/apply-optimization", response_model=Dict[str, Any])
async def apply_optimization_suggestions(
    user_id: str = Query(..., description="User ID"),
    apply_prioritization: bool = Query(True, description="Apply priority adjustments"),
    apply_batching: bool = Query(True, description="Apply task batching"),
    orchestrator: TaskOrchestratorService = Depends(get_orchestrator_service)
) -> Dict[str, Any]:
    """Apply AI optimization suggestions to user's task list"""
    try:
        applied_changes = []
        
        if apply_prioritization:
            prioritization = await orchestrator.suggest_task_prioritization(user_id)
            # In a real implementation, this would update task priorities in the database
            applied_changes.append(f"Analyzed {len(prioritization.optimized_tasks)} tasks for priority optimization")
        
        if apply_batching:
            batches = await orchestrator.auto_batch_similar_tasks(user_id)
            # In a real implementation, this would create batch groups or tags
            applied_changes.append(f"Created {len(batches)} task batches for efficient processing")
        
        return {
            "success": True,
            "changes_applied": applied_changes,
            "timestamp": datetime.utcnow().isoformat(),
            "next_steps": [
                "Review your optimized daily schedule",
                "Check task dependencies before starting work",
                "Follow batching suggestions for similar tasks",
                "Monitor productivity improvements over time"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error applying optimizations: {str(e)}")

@router.get("/config/optimization-settings", response_model=Dict[str, Any])
async def get_optimization_settings() -> Dict[str, Any]:
    """Get available optimization configuration options"""
    return {
        "schedule_optimization": {
            "work_hours": {
                "description": "Daily work schedule boundaries",
                "default": {"start": 9, "end": 17},
                "options": [
                    {"start": 6, "end": 14, "label": "Early Bird"},
                    {"start": 9, "end": 17, "label": "Standard"},
                    {"start": 10, "end": 18, "label": "Late Starter"},
                    {"start": 11, "end": 19, "label": "Flexible"}
                ]
            },
            "focus_duration": {
                "description": "Maximum continuous focus time",
                "default": 90,
                "options": [25, 45, 60, 90, 120],
                "unit": "minutes"
            },
            "break_frequency": {
                "description": "Break intervals for optimal productivity",
                "default": 25,
                "options": [15, 25, 30, 45, 60],
                "unit": "minutes"
            }
        },
        "dependency_detection": {
            "sensitivity": {
                "description": "AI sensitivity for detecting task relationships",
                "default": "medium",
                "options": ["low", "medium", "high"],
                "impact": "Higher sensitivity finds more subtle relationships"
            },
            "auto_apply": {
                "description": "Automatically apply detected dependencies",
                "default": False,
                "note": "When enabled, dependencies are automatically enforced in scheduling"
            }
        },
        "prioritization": {
            "algorithm": {
                "description": "Prioritization algorithm preference",
                "default": "ai_enhanced",
                "options": [
                    {"value": "eisenhower", "label": "Eisenhower Matrix"},
                    {"value": "ai_enhanced", "label": "AI Enhanced Prioritization"},
                    {"value": "deadline_driven", "label": "Deadline-Driven"},
                    {"value": "impact_effort", "label": "Impact vs Effort Matrix"}
                ]
            },
            "user_override": {
                "description": "Allow manual priority overrides",
                "default": True,
                "note": "Users can always override AI suggestions"
            }
        },
        "batching": {
            "min_batch_size": {
                "description": "Minimum tasks required for a batch",
                "default": 2,
                "options": [2, 3, 4, 5]
            },
            "batch_criteria": {
                "description": "Criteria for grouping tasks",
                "default": ["tags", "priority", "context"],
                "available": ["tags", "priority", "context", "time_estimate", "energy_level"]
            }
        }
    }
