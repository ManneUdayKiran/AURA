"""
Productivity Heatmaps API endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, date, timedelta
import calendar
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class HeatmapData(BaseModel):
    date: str
    value: float
    color: str
    tooltip: str

class HeatmapResponse(BaseModel):
    data: List[HeatmapData]
    summary: Dict[str, Any]
    color_scale: Dict[str, str]

class TrendData(BaseModel):
    period: str
    average_score: float
    trend_direction: str
    change_percentage: float

class TrendsResponse(BaseModel):
    trends: List[TrendData]
    overall_trend: str
    recommendations: List[str]

@router.get("/heatmap")
async def get_productivity_heatmap(
    user_id: str,
    start_date: str,
    end_date: str,
    metric_type: str = Query(default="score"),
    include_weekends: bool = True,
    color_scheme: str = Query(default="green")
):
    """Get productivity heatmap data for date range"""
    try:
        # Debug logging
        logger.info(f"Heatmap request - user_id: {user_id}, start_date: {start_date}, end_date: {end_date}")
        logger.info(f"metric_type: {metric_type}, include_weekends: {include_weekends}, color_scheme: {color_scheme}")
        
        # Validate parameters
        if metric_type not in ["score", "tasks", "time", "focus"]:
            logger.warning(f"Invalid metric_type: {metric_type}")
            raise HTTPException(status_code=400, detail=f"Invalid metric_type: {metric_type}. Must be one of: score, tasks, time, focus")
        
        if color_scheme not in ["green", "blue", "red", "purple"]:
            logger.warning(f"Invalid color_scheme: {color_scheme}")
            raise HTTPException(status_code=400, detail=f"Invalid color_scheme: {color_scheme}. Must be one of: green, blue, red, purple")
        # Parse dates
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
        
        # Generate mock heatmap data
        heatmap_data = []
        current_date = start
        
        while current_date <= end:
            # Skip weekends if not included
            if not include_weekends and current_date.weekday() >= 5:
                current_date += timedelta(days=1)
                continue
            
            # Generate mock productivity score (0-100)
            import random
            random.seed(current_date.toordinal())  # Consistent random data
            
            base_score = 70
            if current_date.weekday() >= 5:  # Weekend
                base_score = 45
            
            score = max(0, min(100, base_score + random.randint(-30, 30)))
            
            # Color based on score and scheme
            color_maps = {
                "green": {
                    (80, 100): "#22c55e",
                    (60, 79): "#65a30d", 
                    (40, 59): "#facc15",
                    (20, 39): "#f97316",
                    (0, 19): "#dc2626"
                },
                "blue": {
                    (80, 100): "#3b82f6",
                    (60, 79): "#0ea5e9",
                    (40, 59): "#06b6d4",
                    (20, 39): "#8b5cf6",
                    (0, 19): "#ec4899"
                },
                "red": {
                    (80, 100): "#dc2626",
                    (60, 79): "#f97316",
                    (40, 59): "#facc15",
                    (20, 39): "#65a30d",
                    (0, 19): "#22c55e"
                },
                "purple": {
                    (80, 100): "#7c3aed",
                    (60, 79): "#a855f7",
                    (40, 59): "#c084fc",
                    (20, 39): "#ddd6fe",
                    (0, 19): "#f3f4f6"
                }
            }
            
            color_map = color_maps.get(color_scheme, color_maps["green"])
            color = "#d1d5db"  # Default gray
            for (min_val, max_val), hex_color in color_map.items():
                if min_val <= score <= max_val:
                    color = hex_color
                    break
            
            heatmap_data.append(HeatmapData(
                date=current_date.isoformat(),
                value=score,
                color=color,
                tooltip=f"{current_date.strftime('%B %d, %Y')}: {score}% productivity"
            ))
            
            current_date += timedelta(days=1)
        
        # Calculate summary statistics
        scores = [data.value for data in heatmap_data]
        summary = {
            "average_score": round(sum(scores) / len(scores), 1) if scores else 0,
            "max_score": max(scores) if scores else 0,
            "min_score": min(scores) if scores else 0,
            "total_days": len(scores),
            "productive_days": len([s for s in scores if s >= 70]),
            "improvement_needed_days": len([s for s in scores if s < 50])
        }
        
        # Convert color_scale to string keys
        color_scale = {}
        selected_color_map = color_maps.get(color_scheme, color_maps["green"])
        for (min_val, max_val), hex_color in selected_color_map.items():
            color_scale[f"{min_val}-{max_val}"] = hex_color
        
        return HeatmapResponse(
            data=heatmap_data,
            summary=summary,
            color_scale=color_scale
        )
        
    except ValueError as e:
        logger.error(f"Date parsing error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except HTTPException:
        raise  # Re-raise HTTP exceptions as-is
    except Exception as e:
        logger.error(f"Unexpected error in heatmap endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating heatmap: {str(e)}")

@router.get("/trends")
async def get_productivity_trends(
    user_id: str,
    days: int = Query(default=90, ge=7, le=365)
):
    """Get productivity trends over time"""
    try:
        # Generate mock trend data
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        trends = []
        
        # Weekly trends
        current_week = start_date
        week_num = 1
        while current_week <= end_date:
            week_end = min(current_week + timedelta(days=6), end_date)
            
            import random
            random.seed(week_num)
            avg_score = 60 + random.randint(-20, 30)
            change = random.randint(-15, 15)
            
            trends.append(TrendData(
                period=f"Week {week_num} ({current_week.strftime('%m/%d')} - {week_end.strftime('%m/%d')})",
                average_score=avg_score,
                trend_direction="up" if change > 0 else "down" if change < 0 else "stable",
                change_percentage=abs(change)
            ))
            
            current_week = week_end + timedelta(days=1)
            week_num += 1
        
        # Overall trend analysis
        recent_avg = sum(t.average_score for t in trends[-4:]) / min(4, len(trends))
        earlier_avg = sum(t.average_score for t in trends[:4]) / min(4, len(trends))
        
        overall_trend = "improving" if recent_avg > earlier_avg else "declining" if recent_avg < earlier_avg else "stable"
        
        recommendations = [
            "Try to maintain consistent daily routines",
            "Focus on your most productive hours",
            "Take regular breaks to maintain focus"
        ]
        
        if overall_trend == "declining":
            recommendations = [
                "Consider adjusting your work schedule",
                "Evaluate current stress levels and workload",
                "Implement better time management strategies"
            ]
        elif overall_trend == "improving":
            recommendations = [
                "Keep up the great work!",
                "Consider what's been working well recently",
                "Share your successful strategies with others"
            ]
        
        return TrendsResponse(
            trends=trends,
            overall_trend=overall_trend,
            recommendations=recommendations
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating trends: {str(e)}")

@router.get("/periods")
async def get_productivity_periods(
    user_id: str,
    period_type: str = Query(default="daily", regex="^(daily|weekly|monthly)$")
):
    """Get productivity data grouped by periods"""
    try:
        periods = []
        
        if period_type == "monthly":
            for i in range(12):
                month = date.today().replace(day=1) - timedelta(days=30*i)
                import random
                random.seed(month.month)
                
                periods.append({
                    "period": month.strftime("%B %Y"),
                    "average_score": 60 + random.randint(-20, 30),
                    "total_days": calendar.monthrange(month.year, month.month)[1],
                    "productive_days": random.randint(15, 25)
                })
        
        return {"periods": periods[::-1]}  # Reverse to show chronological order
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting periods: {str(e)}")

@router.get("/focus-analysis")
async def get_focus_analysis(
    user_id: str,
    days: int = Query(default=30, ge=1, le=90)
):
    """Analyze focus patterns and productivity"""
    try:
        return {
            "focus_score": 75.5,
            "deep_work_hours": 4.2,
            "distraction_events": 12,
            "peak_focus_times": ["9:00-11:00", "14:00-16:00"],
            "focus_trends": {
                "morning": 85,
                "afternoon": 70,
                "evening": 55
            },
            "recommendations": [
                "Schedule important tasks during 9-11 AM",
                "Minimize notifications during deep work sessions",
                "Take short breaks every 90 minutes"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing focus: {str(e)}")

@router.get("/insights")
async def get_productivity_insights(
    user_id: str,
    days: int = Query(default=30, ge=7, le=90)
):
    """Get AI-generated productivity insights"""
    try:
        return {
            "insights": [
                {
                    "type": "pattern",
                    "title": "Best Productivity Day",
                    "description": "Tuesdays show 23% higher productivity than average",
                    "confidence": 0.87,
                    "action": "Schedule important tasks on Tuesdays"
                },
                {
                    "type": "trend",
                    "title": "Morning Performance",
                    "description": "Productivity increases 40% in morning hours (8-11 AM)",
                    "confidence": 0.92,
                    "action": "Block morning time for deep work"
                },
                {
                    "type": "correlation",
                    "title": "Break Impact",
                    "description": "Taking regular breaks improves afternoon productivity by 15%",
                    "confidence": 0.78,
                    "action": "Schedule 15-minute breaks every 2 hours"
                }
            ],
            "summary": "Your productivity shows strong morning patterns with room for afternoon improvement.",
            "next_steps": [
                "Optimize morning routine",
                "Implement structured break schedule",
                "Review Tuesday workflow for replication"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insights: {str(e)}")

@router.get("/summary")
async def get_productivity_summary(
    user_id: str,
    period: str = Query(default="week", regex="^(week|month|quarter)$")
):
    """Get productivity summary for specified period"""
    try:
        import random
        random.seed(42)  # Consistent data
        
        base_data = {
            "week": {
                "period_name": "This Week",
                "days": 7,
                "avg_score": 72.3,
                "total_tasks": 28,
                "completed_tasks": 23
            },
            "month": {
                "period_name": "This Month", 
                "days": 30,
                "avg_score": 68.7,
                "total_tasks": 145,
                "completed_tasks": 112
            },
            "quarter": {
                "period_name": "This Quarter",
                "days": 90,
                "avg_score": 71.2,
                "total_tasks": 387,
                "completed_tasks": 294
            }
        }
        
        data = base_data[period]
        
        return {
            "period": data["period_name"],
            "average_productivity": data["avg_score"],
            "completion_rate": round((data["completed_tasks"] / data["total_tasks"]) * 100, 1),
            "total_active_days": data["days"],
            "streak_days": random.randint(3, 12),
            "top_achievements": [
                "Maintained 70%+ productivity for 5 consecutive days",
                "Completed 85% of high-priority tasks",
                "Improved morning routine consistency"
            ],
            "areas_for_improvement": [
                "Afternoon productivity dips",
                "Weekend planning could be better",
                "Break timing optimization needed"
            ],
            "comparison_to_previous": {
                "change": "+5.2%",
                "trend": "improving"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")