"""
Productivity Heatmaps API endpoints.
Provides visual analytics and pattern recognition for productivity tracking.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from datetime import datetime, timedelta

from app.services.task_service import TaskService
from app.services.productivity_heatmaps_service import (
    get_productivity_heatmaps_service,
    ProductivityHeatmapsService,
    HeatmapConfig
)
from app.database.mongodb import get_database

router = APIRouter(prefix="/productivity-heatmaps", tags=["Productivity Heatmaps"])

def get_task_service() -> TaskService:
    """Get task service instance with database"""
    database = get_database()
    return TaskService(database)

def get_heatmaps_service(task_service: TaskService = Depends(get_task_service)) -> ProductivityHeatmapsService:
    """Get productivity heatmaps service instance"""
    return get_productivity_heatmaps_service(task_service)

@router.get("/heatmap", response_model=List[dict])
async def generate_productivity_heatmap(
    user_id: str = Query(..., description="User ID"),
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    metric_type: str = Query("score", description="Metric type: tasks, time, score, efficiency"),
    granularity: str = Query("daily", description="Granularity: daily, weekly, monthly"),
    include_weekends: bool = Query(True, description="Include weekends in heatmap"),
    color_scheme: str = Query("green", description="Color scheme: green, blue, thermal, custom"),
    heatmaps_service: ProductivityHeatmapsService = Depends(get_heatmaps_service)
):
    """
    Generate a productivity heatmap for visual analytics.
    
    Returns heatmap data with intensity values, productivity scores,
    and contextual information for each time period.
    """
    try:
        # Parse dates
        start_dt = datetime.fromisoformat(start_date)
        end_dt = datetime.fromisoformat(end_date)
        
        # Validate date range
        if start_dt >= end_dt:
            raise HTTPException(status_code=400, detail="Start date must be before end date")
        
        if (end_dt - start_dt).days > 365:
            raise HTTPException(status_code=400, detail="Date range cannot exceed 365 days")
        
        # Create heatmap configuration
        config = HeatmapConfig(
            start_date=start_dt,
            end_date=end_dt,
            granularity=granularity,
            metric_type=metric_type,
            include_weekends=include_weekends,
            color_scheme=color_scheme,
            show_empty_days=True
        )
        
        # Generate heatmap
        heatmap_cells = await heatmaps_service.generate_heatmap(user_id, config)
        
        # Convert to serializable format
        heatmap_data = []
        for cell in heatmap_cells:
            cell_dict = {
                "date": cell.date,
                "value": cell.value,
                "intensity": cell.intensity,
                "tasks_completed": cell.tasks_completed,
                "total_tasks": cell.total_tasks,
                "productivity_score": cell.productivity_score,
                "focus_time": cell.focus_time,
                "break_time": cell.break_time,
                "context": cell.context
            }
            heatmap_data.append(cell_dict)
        
        return heatmap_data
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate heatmap: {str(e)}")

@router.get("/periods", response_model=List[dict])
async def get_productivity_periods(
    user_id: str = Query(..., description="User ID"),
    period_type: str = Query("monthly", description="Period type: weekly, monthly"),
    heatmaps_service: ProductivityHeatmapsService = Depends(get_heatmaps_service)
):
    """
    Get productivity statistics for different time periods.
    
    Returns detailed analytics for weekly or monthly periods including
    completion rates, peak performance times, and category breakdowns.
    """
    try:
        if period_type not in ["weekly", "monthly"]:
            raise HTTPException(status_code=400, detail="Period type must be 'weekly' or 'monthly'")
        
        periods = await heatmaps_service.get_productivity_periods(user_id, period_type)
        
        # Convert to serializable format
        periods_data = []
        for period in periods:
            period_dict = {
                "period": period.period,
                "start_date": period.start_date,
                "end_date": period.end_date,
                "total_tasks": period.total_tasks,
                "completed_tasks": period.completed_tasks,
                "completion_rate": period.completion_rate,
                "avg_daily_productivity": period.avg_daily_productivity,
                "peak_productivity_day": period.peak_productivity_day,
                "low_productivity_day": period.low_productivity_day,
                "most_productive_hour": period.most_productive_hour,
                "least_productive_hour": period.least_productive_hour,
                "weekly_pattern": period.weekly_pattern,
                "category_breakdown": period.category_breakdown,
                "priority_distribution": period.priority_distribution
            }
            periods_data.append(period_dict)
        
        return periods_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get productivity periods: {str(e)}")

@router.get("/insights", response_model=List[dict])
async def get_productivity_insights(
    user_id: str = Query(..., description="User ID"),
    days: int = Query(30, description="Number of days to analyze", ge=7, le=365),
    heatmaps_service: ProductivityHeatmapsService = Depends(get_heatmaps_service)
):
    """
    Get AI-powered productivity insights and recommendations.
    
    Returns intelligent analysis of productivity patterns, behavioral insights,
    achievements, and actionable recommendations for improvement.
    """
    try:
        insights = await heatmaps_service.generate_insights(user_id, days)
        
        # Convert to serializable format
        insights_data = []
        for insight in insights:
            insight_dict = {
                "type": insight.type,
                "title": insight.title,
                "description": insight.description,
                "confidence": insight.confidence,
                "actionable_tips": insight.actionable_tips,
                "data_source": insight.data_source
            }
            insights_data.append(insight_dict)
        
        return insights_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")

@router.get("/focus-analysis", response_model=dict)
async def get_focus_time_analysis(
    user_id: str = Query(..., description="User ID"),
    days: int = Query(30, description="Number of days to analyze", ge=7, le=365),
    heatmaps_service: ProductivityHeatmapsService = Depends(get_heatmaps_service)
):
    """
    Get detailed focus time analysis and efficiency metrics.
    
    Returns focus session patterns, peak productivity hours, efficiency ratings,
    and recommendations for optimizing focus and concentration.
    """
    try:
        focus_analysis = await heatmaps_service.get_focus_time_analysis(user_id, days)
        
        if not focus_analysis:
            return {
                "message": "No focus time data available for analysis",
                "recommendations": [
                    "Start tracking time on your tasks",
                    "Use time-blocking techniques",
                    "Set focus session goals"
                ]
            }
        
        return focus_analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze focus time: {str(e)}")

@router.get("/trends", response_model=dict)
async def get_productivity_trends(
    user_id: str = Query(..., description="User ID"),
    days: int = Query(90, description="Number of days to analyze", ge=14, le=365),
    heatmaps_service: ProductivityHeatmapsService = Depends(get_heatmaps_service)
):
    """
    Get productivity trends and forecasting analysis.
    
    Returns trend analysis, performance trajectories, streak tracking,
    and predictive insights for future productivity patterns.
    """
    try:
        trends = await heatmaps_service.get_productivity_trends(user_id, days)
        
        if not trends:
            return {
                "message": "Insufficient data for trend analysis",
                "minimum_days_required": 14,
                "recommendations": [
                    "Continue using AURA for at least 2 weeks",
                    "Maintain consistent task tracking",
                    "Complete tasks to generate meaningful trends"
                ]
            }
        
        return trends
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze trends: {str(e)}")

@router.get("/summary", response_model=dict)
async def get_productivity_summary(
    user_id: str = Query(..., description="User ID"),
    period: str = Query("week", description="Summary period: week, month, year"),
    heatmaps_service: ProductivityHeatmapsService = Depends(get_heatmaps_service)
):
    """
    Get a comprehensive productivity summary for quick overview.
    
    Returns key metrics, highlights, achievements, and areas for improvement
    in a consolidated format perfect for dashboard displays.
    """
    try:
        # Determine date range based on period
        now = datetime.utcnow()
        if period == "week":
            start_date = now - timedelta(days=7)
            period_name = "This Week"
        elif period == "month":
            start_date = now - timedelta(days=30)
            period_name = "This Month"
        elif period == "year":
            start_date = now - timedelta(days=365)
            period_name = "This Year"
        else:
            raise HTTPException(status_code=400, detail="Period must be 'week', 'month', or 'year'")
        
        # Get comprehensive data
        config = HeatmapConfig(
            start_date=start_date,
            end_date=now,
            granularity="daily",
            metric_type="score",
            include_weekends=True,
            color_scheme="green",
            show_empty_days=True
        )
        
        heatmap_data = await heatmaps_service.generate_heatmap(user_id, config)
        insights = await heatmaps_service.generate_insights(user_id, (now - start_date).days)
        focus_analysis = await heatmaps_service.get_focus_time_analysis(user_id, (now - start_date).days)
        
        # Calculate summary metrics
        total_days = len(heatmap_data)
        productive_days = len([cell for cell in heatmap_data if cell.productivity_score > 0])
        avg_productivity = sum(cell.productivity_score for cell in heatmap_data) / total_days if total_days > 0 else 0
        total_tasks = sum(cell.total_tasks for cell in heatmap_data)
        completed_tasks = sum(cell.tasks_completed for cell in heatmap_data)
        completion_rate = completed_tasks / total_tasks if total_tasks > 0 else 0
        
        # Find best day
        if heatmap_data:
            best_day = max(heatmap_data, key=lambda x: x.productivity_score)
        else:
            best_day = None
        
        # Categorize insights
        achievements = [insight for insight in insights if insight.type == "achievement"]
        recommendations = [insight for insight in insights if insight.type == "recommendation"]
        patterns = [insight for insight in insights if insight.type == "pattern"]
        
        summary = {
            "period": period_name,
            "date_range": {
                "start": start_date.isoformat(),
                "end": now.isoformat(),
                "days": total_days
            },
            "key_metrics": {
                "avg_productivity_score": round(avg_productivity, 2),
                "completion_rate": round(completion_rate, 2),
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "productive_days": productive_days,
                "productivity_percentage": round(productive_days / total_days * 100, 1) if total_days > 0 else 0
            },
            "highlights": {
                "best_day": {
                    "date": best_day.date if best_day else None,
                    "score": round(best_day.productivity_score, 2) if best_day else 0,
                    "tasks_completed": best_day.tasks_completed if best_day else 0
                } if best_day else None,
                "total_focus_time": focus_analysis.get("total_focus_time", 0),
                "longest_streak": focus_analysis.get("longest_session", 0),
                "peak_hour": focus_analysis.get("peak_focus_hours", [10])[0] if focus_analysis.get("peak_focus_hours") else 10
            },
            "achievements": [
                {
                    "title": achievement.title,
                    "description": achievement.description,
                    "confidence": achievement.confidence
                }
                for achievement in achievements[:3]  # Top 3 achievements
            ],
            "recommendations": [
                {
                    "title": rec.title,
                    "description": rec.description,
                    "tips": rec.actionable_tips[:2]  # Top 2 tips per recommendation
                }
                for rec in recommendations[:3]  # Top 3 recommendations
            ],
            "patterns": [
                {
                    "title": pattern.title,
                    "description": pattern.description
                }
                for pattern in patterns[:2]  # Top 2 patterns
            ],
            "productivity_grade": _calculate_productivity_grade(avg_productivity, completion_rate),
            "generated_at": now.isoformat()
        }
        
        return summary
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate productivity summary: {str(e)}")

def _calculate_productivity_grade(avg_productivity: float, completion_rate: float) -> dict:
    """Calculate overall productivity grade"""
    # Combine productivity score and completion rate
    combined_score = (avg_productivity * 0.6 + completion_rate * 0.4)
    
    if combined_score >= 0.9:
        grade = "A+"
        description = "Outstanding productivity! You're performing at an exceptional level."
    elif combined_score >= 0.8:
        grade = "A"
        description = "Excellent productivity! Keep up the great work."
    elif combined_score >= 0.7:
        grade = "B+"
        description = "Very good productivity with room for optimization."
    elif combined_score >= 0.6:
        grade = "B"
        description = "Good productivity. Consider focusing on consistency."
    elif combined_score >= 0.5:
        grade = "C+"
        description = "Moderate productivity. There's significant room for improvement."
    elif combined_score >= 0.4:
        grade = "C"
        description = "Below average productivity. Consider reviewing your approach."
    else:
        grade = "D"
        description = "Low productivity detected. Time to implement some changes!"
    
    return {
        "grade": grade,
        "score": round(combined_score * 100, 1),
        "description": description,
        "improvement_potential": round((1 - combined_score) * 100, 1)
    }

@router.get("/config/options", response_model=dict)
async def get_heatmap_configuration_options():
    """
    Get available configuration options for heatmap customization.
    
    Returns all available options for metric types, color schemes,
    granularities, and other customization parameters.
    """
    return {
        "metric_types": [
            {
                "value": "tasks",
                "label": "Task Count",
                "description": "Number of completed tasks per day"
            },
            {
                "value": "time", 
                "label": "Focus Time",
                "description": "Total focused work time in minutes"
            },
            {
                "value": "score",
                "label": "Productivity Score", 
                "description": "Weighted productivity score (0-100)"
            },
            {
                "value": "efficiency",
                "label": "Efficiency Rating",
                "description": "Task completion efficiency (0-1)"
            }
        ],
        "granularities": [
            {
                "value": "daily",
                "label": "Daily",
                "description": "One cell per day"
            },
            {
                "value": "weekly", 
                "label": "Weekly",
                "description": "One cell per week"
            },
            {
                "value": "monthly",
                "label": "Monthly", 
                "description": "One cell per month"
            }
        ],
        "color_schemes": [
            {
                "value": "green",
                "label": "GitHub Green",
                "description": "Classic green gradient similar to GitHub contributions"
            },
            {
                "value": "blue",
                "label": "Ocean Blue", 
                "description": "Cool blue gradient for a calming effect"
            },
            {
                "value": "thermal",
                "label": "Thermal",
                "description": "Heat map style from cool to warm colors"
            },
            {
                "value": "custom",
                "label": "Custom",
                "description": "User-defined color scheme"
            }
        ],
        "period_types": ["weekly", "monthly"],
        "default_config": {
            "metric_type": "score",
            "granularity": "daily",
            "include_weekends": True,
            "color_scheme": "green",
            "show_empty_days": True
        }
    }