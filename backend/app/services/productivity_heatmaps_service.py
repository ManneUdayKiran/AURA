"""
Productivity Heatmaps service for visual analytics and pattern recognition.
Generates comprehensive productivity insights with time-based performance tracking.
"""
import logging
from datetime import datetime, timedelta, date
from typing import Dict, List, Any
from dataclasses import dataclass
from collections import defaultdict
import calendar

from app.models.task import TaskInDB, TaskStatus
from app.services.task_service import TaskService

logger = logging.getLogger(__name__)

@dataclass
class HeatmapCell:
    """Individual cell in the heatmap"""
    date: str
    value: float
    intensity: int  # 0-4 scale for visual intensity
    tasks_completed: int
    total_tasks: int
    productivity_score: float
    focus_time: int  # minutes of focused work
    break_time: int  # minutes of breaks
    context: Dict[str, Any]

@dataclass 
class ProductivityPeriod:
    """Productivity statistics for a time period"""
    period: str
    start_date: str
    end_date: str
    total_tasks: int
    completed_tasks: int
    completion_rate: float
    avg_daily_productivity: float
    peak_productivity_day: str
    low_productivity_day: str
    most_productive_hour: int
    least_productive_hour: int
    weekly_pattern: Dict[str, float]  # day of week -> productivity score
    category_breakdown: Dict[str, int]
    priority_distribution: Dict[str, int]

@dataclass
class ProductivityInsight:
    """AI-generated productivity insight"""
    type: str  # "pattern", "recommendation", "achievement", "warning"
    title: str
    description: str
    confidence: float
    actionable_tips: List[str]
    data_source: str

@dataclass
class HeatmapConfig:
    """Heatmap display configuration"""
    start_date: datetime
    end_date: datetime
    granularity: str  # "daily", "weekly", "monthly"
    metric_type: str  # "tasks", "time", "score", "efficiency"
    include_weekends: bool
    color_scheme: str  # "green", "blue", "thermal", "custom"
    show_empty_days: bool

class ProductivityHeatmapsService:
    """Service for generating productivity heatmaps and analytics"""
    
    def __init__(self, task_service: TaskService):
        self.task_service = task_service

    async def generate_heatmap(self, user_id: str, config: HeatmapConfig) -> List[HeatmapCell]:
        """Generate productivity heatmap data"""
        try:
            # Get tasks for the specified period
            tasks = await self._get_tasks_for_period(user_id, config.start_date, config.end_date)
            
            # Group tasks by date
            tasks_by_date = self._group_tasks_by_date(tasks)
            
            # Generate heatmap cells
            heatmap_cells = []
            current_date = config.start_date.date()
            end_date = config.end_date.date()
            
            while current_date <= end_date:
                # Skip weekends if not included
                if not config.include_weekends and current_date.weekday() >= 5:
                    current_date += timedelta(days=1)
                    continue
                
                date_str = current_date.isoformat()
                day_tasks = tasks_by_date.get(date_str, [])
                
                # Calculate productivity metrics for this day
                cell = await self._calculate_day_productivity(
                    current_date, day_tasks, config.metric_type
                )
                
                heatmap_cells.append(cell)
                current_date += timedelta(days=1)
            
            # Normalize intensity values across all cells
            self._normalize_intensities(heatmap_cells)
            
            logger.info(f"Generated heatmap with {len(heatmap_cells)} cells for user {user_id}")
            return heatmap_cells
            
        except Exception as e:
            logger.error(f"Error generating heatmap for user {user_id}: {e}")
            return []

    async def get_productivity_periods(self, user_id: str, period_type: str = "monthly") -> List[ProductivityPeriod]:
        """Get productivity statistics for different time periods"""
        try:
            now = datetime.utcnow()
            periods = []
            
            if period_type == "monthly":
                # Last 6 months
                for i in range(6):
                    start_date = (now - timedelta(days=30 * (i + 1))).replace(day=1)
                    if i == 0:
                        end_date = now
                    else:
                        end_date = (now - timedelta(days=30 * i)).replace(day=1) - timedelta(days=1)
                    
                    period = await self._calculate_period_stats(
                        user_id, start_date, end_date, f"{start_date.strftime('%B %Y')}"
                    )
                    periods.append(period)
            
            elif period_type == "weekly":
                # Last 12 weeks
                for i in range(12):
                    start_date = now - timedelta(weeks=(i + 1))
                    start_date = start_date - timedelta(days=start_date.weekday())  # Start of week
                    end_date = start_date + timedelta(days=6)  # End of week
                    
                    period = await self._calculate_period_stats(
                        user_id, start_date, end_date, f"Week of {start_date.strftime('%b %d')}"
                    )
                    periods.append(period)
            
            return periods[::-1]  # Reverse to get chronological order
            
        except Exception as e:
            logger.error(f"Error getting productivity periods for user {user_id}: {e}")
            return []

    async def generate_insights(self, user_id: str, days: int = 30) -> List[ProductivityInsight]:
        """Generate AI-powered productivity insights"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            tasks = await self._get_tasks_for_period(user_id, start_date, end_date)
            
            insights = []
            
            # Pattern analysis insights
            pattern_insights = await self._analyze_patterns(tasks, start_date, end_date)
            insights.extend(pattern_insights)
            
            # Performance insights
            performance_insights = await self._analyze_performance(tasks)
            insights.extend(performance_insights)
            
            # Behavioral insights
            behavioral_insights = await self._analyze_behavior(tasks)
            insights.extend(behavioral_insights)
            
            # Achievement insights
            achievement_insights = await self._analyze_achievements(tasks)
            insights.extend(achievement_insights)
            
            # Sort by confidence and limit to top insights
            insights.sort(key=lambda x: x.confidence, reverse=True)
            
            logger.info(f"Generated {len(insights)} productivity insights for user {user_id}")
            return insights[:10]  # Return top 10 insights
            
        except Exception as e:
            logger.error(f"Error generating insights for user {user_id}: {e}")
            return []

    async def get_focus_time_analysis(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Analyze focus time patterns and efficiency"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            tasks = await self._get_tasks_for_period(user_id, start_date, end_date)
            
            # Analyze work sessions and focus patterns
            focus_analysis = {
                "total_focus_time": 0,
                "average_session_length": 0,
                "longest_session": 0,
                "sessions_per_day": 0,
                "peak_focus_hours": [],
                "focus_efficiency": 0.0,
                "distraction_rate": 0.0,
                "optimal_work_blocks": [],
                "focus_score_trend": [],
                "recommendations": []
            }
            
            # Calculate focus metrics from task data
            total_time = 0
            session_count = 0
            hourly_productivity = defaultdict(int)
            
            for task in tasks:
                if task.time_tracked > 0:
                    total_time += task.time_tracked
                    session_count += 1
                    
                    # Analyze work hours if we have timestamps
                    if task.started_at:
                        hour = task.started_at.hour
                        hourly_productivity[hour] += task.time_tracked
            
            if session_count > 0:
                focus_analysis["total_focus_time"] = total_time
                focus_analysis["average_session_length"] = total_time / session_count
                focus_analysis["sessions_per_day"] = session_count / days
                
                # Find peak hours
                if hourly_productivity:
                    sorted_hours = sorted(hourly_productivity.items(), key=lambda x: x[1], reverse=True)
                    focus_analysis["peak_focus_hours"] = [h[0] for h in sorted_hours[:3]]
                
                # Calculate efficiency based on completion rate
                completed_tasks = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
                focus_analysis["focus_efficiency"] = completed_tasks / len(tasks) if tasks else 0
            
            # Generate recommendations
            recommendations = []
            if focus_analysis["average_session_length"] < 25:
                recommendations.append("Try longer focus sessions (25-90 minutes) for better deep work")
            if focus_analysis["sessions_per_day"] > 8:
                recommendations.append("Consider consolidating work into fewer, longer sessions")
            if focus_analysis["peak_focus_hours"]:
                peak_hour = focus_analysis["peak_focus_hours"][0]
                recommendations.append(f"Schedule important tasks around {peak_hour}:00 when you're most productive")
            
            focus_analysis["recommendations"] = recommendations
            
            return focus_analysis
            
        except Exception as e:
            logger.error(f"Error analyzing focus time for user {user_id}: {e}")
            return {}

    async def get_productivity_trends(self, user_id: str, days: int = 90) -> Dict[str, Any]:
        """Get productivity trends and forecasting"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            tasks = await self._get_tasks_for_period(user_id, start_date, end_date)
            
            # Group tasks by week for trending
            weekly_stats = {}
            current_week = start_date
            
            while current_week <= end_date:
                week_end = current_week + timedelta(days=6)
                week_key = current_week.strftime("%Y-W%U")
                
                week_tasks = [
                    t for t in tasks 
                    if current_week <= t.created_at <= week_end
                ]
                
                completed_tasks = len([t for t in week_tasks if t.status == TaskStatus.COMPLETED])
                total_tasks = len(week_tasks)
                
                weekly_stats[week_key] = {
                    "completed": completed_tasks,
                    "total": total_tasks,
                    "completion_rate": completed_tasks / total_tasks if total_tasks > 0 else 0,
                    "productivity_score": self._calculate_weekly_score(week_tasks)
                }
                
                current_week += timedelta(weeks=1)
            
            # Calculate trends
            completion_rates = [stats["completion_rate"] for stats in weekly_stats.values()]
            productivity_scores = [stats["productivity_score"] for stats in weekly_stats.values()]
            
            trends = {
                "weekly_stats": weekly_stats,
                "completion_rate_trend": self._calculate_trend(completion_rates),
                "productivity_trend": self._calculate_trend(productivity_scores),
                "current_streak": self._calculate_current_streak(tasks),
                "best_week": max(weekly_stats.items(), key=lambda x: x[1]["productivity_score"]) if weekly_stats else None,
                "improvement_areas": self._identify_improvement_areas(weekly_stats),
                "forecast": self._generate_forecast(productivity_scores)
            }
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting productivity trends for user {user_id}: {e}")
            return {}

    # Helper methods
    
    async def _get_tasks_for_period(self, user_id: str, start_date: datetime, end_date: datetime) -> List[TaskInDB]:
        """Get tasks for a specific time period"""
        all_tasks = await self.task_service.get_user_tasks(user_id, limit=1000)
        
        return [
            task for task in all_tasks
            if task.created_at and start_date <= task.created_at <= end_date
        ]

    def _group_tasks_by_date(self, tasks: List[TaskInDB]) -> Dict[str, List[TaskInDB]]:
        """Group tasks by date string"""
        grouped = defaultdict(list)
        
        for task in tasks:
            if task.created_at:
                date_key = task.created_at.date().isoformat()
                grouped[date_key].append(task)
        
        return dict(grouped)

    async def _calculate_day_productivity(self, date: date, tasks: List[TaskInDB], metric_type: str) -> HeatmapCell:
        """Calculate productivity metrics for a single day"""
        completed_tasks = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
        total_tasks = len(tasks)
        
        # Base productivity score
        if total_tasks == 0:
            productivity_score = 0.0
        else:
            completion_rate = completed_tasks / total_tasks
            
            # Weight by priority
            priority_weights = {"urgent": 3, "high": 2, "medium": 1.5, "low": 1}
            weighted_completed = sum(
                priority_weights.get(t.priority, 1) 
                for t in tasks if t.status == TaskStatus.COMPLETED
            )
            weighted_total = sum(priority_weights.get(t.priority, 1) for t in tasks)
            
            productivity_score = (weighted_completed / weighted_total) if weighted_total > 0 else 0
        
        # Calculate focus and break time
        focus_time = sum(t.time_tracked or 0 for t in tasks)
        break_time = 0  # This would be calculated from actual break tracking
        
        # Determine value based on metric type
        if metric_type == "tasks":
            value = completed_tasks
        elif metric_type == "time":
            value = focus_time
        elif metric_type == "efficiency":
            value = productivity_score
        else:  # score
            value = productivity_score * 100
        
        return HeatmapCell(
            date=date.isoformat(),
            value=value,
            intensity=0,  # Will be set in normalization
            tasks_completed=completed_tasks,
            total_tasks=total_tasks,
            productivity_score=productivity_score,
            focus_time=focus_time,
            break_time=break_time,
            context={
                "day_of_week": calendar.day_name[date.weekday()],
                "is_weekend": date.weekday() >= 5,
                "high_priority_tasks": len([t for t in tasks if t.priority in ["high", "urgent"]]),
                "categories": list(set([tag for t in tasks for tag in t.tags]))
            }
        )

    def _normalize_intensities(self, cells: List[HeatmapCell]) -> None:
        """Normalize intensity values to 0-4 scale"""
        if not cells:
            return
        
        values = [cell.value for cell in cells]
        min_val = min(values)
        max_val = max(values)
        
        if max_val == min_val:
            # All values are the same
            for cell in cells:
                cell.intensity = 2 if cell.value > 0 else 0
        else:
            # Normalize to 0-4 scale
            for cell in cells:
                normalized = (cell.value - min_val) / (max_val - min_val)
                cell.intensity = int(normalized * 4)

    async def _calculate_period_stats(self, user_id: str, start_date: datetime, end_date: datetime, period_name: str) -> ProductivityPeriod:
        """Calculate productivity statistics for a time period"""
        tasks = await self._get_tasks_for_period(user_id, start_date, end_date)
        
        completed_tasks = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
        total_tasks = len(tasks)
        completion_rate = completed_tasks / total_tasks if total_tasks > 0 else 0
        
        # Daily productivity analysis
        tasks_by_date = self._group_tasks_by_date(tasks)
        daily_scores = {}
        
        for date_str, day_tasks in tasks_by_date.items():
            day_completed = len([t for t in day_tasks if t.status == TaskStatus.COMPLETED])
            day_total = len(day_tasks)
            daily_scores[date_str] = day_completed / day_total if day_total > 0 else 0
        
        avg_daily_productivity = sum(daily_scores.values()) / len(daily_scores) if daily_scores else 0
        
        # Find peak and low days
        if daily_scores:
            peak_day = max(daily_scores.items(), key=lambda x: x[1])
            low_day = min(daily_scores.items(), key=lambda x: x[1])
        else:
            peak_day = ("", 0)
            low_day = ("", 0)
        
        # Weekly patterns
        weekly_pattern = defaultdict(list)
        for task in tasks:
            if task.created_at:
                day_name = calendar.day_name[task.created_at.weekday()]
                is_completed = task.status == TaskStatus.COMPLETED
                weekly_pattern[day_name].append(is_completed)
        
        weekly_scores = {}
        for day, completions in weekly_pattern.items():
            weekly_scores[day] = sum(completions) / len(completions) if completions else 0
        
        # Category and priority analysis
        category_breakdown = defaultdict(int)
        priority_distribution = defaultdict(int)
        
        for task in tasks:
            priority_distribution[task.priority] += 1
            for tag in task.tags:
                category_breakdown[tag] += 1
        
        return ProductivityPeriod(
            period=period_name,
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat(),
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            completion_rate=completion_rate,
            avg_daily_productivity=avg_daily_productivity,
            peak_productivity_day=peak_day[0],
            low_productivity_day=low_day[0],
            most_productive_hour=self._find_most_productive_hour(tasks),
            least_productive_hour=self._find_least_productive_hour(tasks),
            weekly_pattern=weekly_scores,
            category_breakdown=dict(category_breakdown),
            priority_distribution=dict(priority_distribution)
        )

    def _find_most_productive_hour(self, tasks: List[TaskInDB]) -> int:
        """Find the most productive hour of the day"""
        hourly_completion = defaultdict(list)
        
        for task in tasks:
            if task.completed_at:
                hour = task.completed_at.hour
                hourly_completion[hour].append(True)
            elif task.started_at:
                hour = task.started_at.hour
                hourly_completion[hour].append(task.status == TaskStatus.COMPLETED)
        
        if not hourly_completion:
            return 10  # Default to 10 AM
        
        hourly_rates = {}
        for hour, completions in hourly_completion.items():
            hourly_rates[hour] = sum(completions) / len(completions)
        
        return max(hourly_rates.items(), key=lambda x: x[1])[0]

    def _find_least_productive_hour(self, tasks: List[TaskInDB]) -> int:
        """Find the least productive hour of the day"""
        hourly_completion = defaultdict(list)
        
        for task in tasks:
            if task.completed_at:
                hour = task.completed_at.hour
                hourly_completion[hour].append(True)
            elif task.started_at:
                hour = task.started_at.hour
                hourly_completion[hour].append(task.status == TaskStatus.COMPLETED)
        
        if not hourly_completion:
            return 15  # Default to 3 PM
        
        hourly_rates = {}
        for hour, completions in hourly_completion.items():
            hourly_rates[hour] = sum(completions) / len(completions)
        
        return min(hourly_rates.items(), key=lambda x: x[1])[0]

    async def _analyze_patterns(self, tasks: List[TaskInDB], start_date: datetime, end_date: datetime) -> List[ProductivityInsight]:
        """Analyze productivity patterns"""
        insights = []
        
        # Weekly pattern analysis
        weekly_completion = defaultdict(list)
        for task in tasks:
            if task.created_at:
                day_name = calendar.day_name[task.created_at.weekday()]
                weekly_completion[day_name].append(task.status == TaskStatus.COMPLETED)
        
        # Find best and worst days
        daily_rates = {}
        for day, completions in weekly_completion.items():
            if completions:
                daily_rates[day] = sum(completions) / len(completions)
        
        if daily_rates:
            best_day = max(daily_rates.items(), key=lambda x: x[1])
            worst_day = min(daily_rates.items(), key=lambda x: x[1])
            
            if best_day[1] - worst_day[1] > 0.3:  # Significant difference
                insights.append(ProductivityInsight(
                    type="pattern",
                    title="Weekly Pattern Identified",
                    description=f"You're most productive on {best_day[0]}s ({best_day[1]:.1%} completion rate) and least productive on {worst_day[0]}s ({worst_day[1]:.1%}).",
                    confidence=0.85,
                    actionable_tips=[
                        f"Schedule important tasks on {best_day[0]}s",
                        f"Use {worst_day[0]}s for planning and less critical work",
                        "Consider what makes your {best_day[0]}s more effective"
                    ],
                    data_source="weekly_task_completion"
                ))
        
        return insights

    async def _analyze_performance(self, tasks: List[TaskInDB]) -> List[ProductivityInsight]:
        """Analyze overall performance metrics"""
        insights = []
        
        if not tasks:
            return insights
        
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED]
        completion_rate = len(completed_tasks) / len(tasks)
        
        # Performance assessment
        if completion_rate >= 0.8:
            insights.append(ProductivityInsight(
                type="achievement",
                title="Excellent Task Completion",
                description=f"You've maintained an impressive {completion_rate:.1%} task completion rate!",
                confidence=0.95,
                actionable_tips=[
                    "Keep up the excellent work",
                    "Consider taking on more challenging projects",
                    "Share your productivity strategies with others"
                ],
                data_source="task_completion_rate"
            ))
        elif completion_rate < 0.5:
            insights.append(ProductivityInsight(
                type="warning",
                title="Low Completion Rate Detected",
                description=f"Your task completion rate is {completion_rate:.1%}. This might indicate overcommitment or unclear priorities.",
                confidence=0.8,
                actionable_tips=[
                    "Review and prioritize your task list",
                    "Break large tasks into smaller, manageable pieces",
                    "Consider using time-blocking techniques",
                    "Remove or delegate low-priority tasks"
                ],
                data_source="task_completion_rate"
            ))
        
        return insights

    async def _analyze_behavior(self, tasks: List[TaskInDB]) -> List[ProductivityInsight]:
        """Analyze behavioral patterns"""
        insights = []
        
        # Task creation patterns
        creation_hours = [t.created_at.hour for t in tasks if t.created_at]
        if creation_hours:
            peak_creation_hour = max(set(creation_hours), key=creation_hours.count)
            
            if 6 <= peak_creation_hour <= 9:
                insights.append(ProductivityInsight(
                    type="pattern",
                    title="Early Bird Behavior",
                    description=f"You tend to create most tasks in the morning around {peak_creation_hour}:00. This suggests good planning habits.",
                    confidence=0.7,
                    actionable_tips=[
                        "Continue your morning planning routine",
                        "Consider doing your most important work in the morning",
                        "Block your peak morning hours for deep work"
                    ],
                    data_source="task_creation_patterns"
                ))
            elif peak_creation_hour >= 22 or peak_creation_hour <= 5:
                insights.append(ProductivityInsight(
                    type="recommendation",
                    title="Late Night Task Planning",
                    description=f"You often create tasks late at night around {peak_creation_hour}:00. Consider moving planning to daytime for better work-life balance.",
                    confidence=0.6,
                    actionable_tips=[
                        "Set a daily planning time during work hours",
                        "Use a notebook for late-night ideas instead of creating tasks",
                        "Establish a wind-down routine to improve sleep quality"
                    ],
                    data_source="task_creation_patterns"
                ))
        
        return insights

    async def _analyze_achievements(self, tasks: List[TaskInDB]) -> List[ProductivityInsight]:
        """Analyze achievements and milestones"""
        insights = []
        
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED]
        high_priority_completed = [t for t in completed_tasks if t.priority in ["high", "urgent"]]
        
        if len(high_priority_completed) >= 5:
            insights.append(ProductivityInsight(
                type="achievement",
                title="High-Impact Task Mastery",
                description=f"You've completed {len(high_priority_completed)} high-priority tasks! You're excellent at tackling important work.",
                confidence=0.9,
                actionable_tips=[
                    "Continue prioritizing high-impact tasks",
                    "Consider mentoring others on prioritization",
                    "Look for opportunities to take on more strategic projects"
                ],
                data_source="priority_task_completion"
            ))
        
        # Streak analysis
        if len(completed_tasks) >= 7:
            # Check for consecutive days with task completion
            completion_dates = [t.completed_at.date() for t in completed_tasks if t.completed_at]
            if completion_dates:
                completion_dates.sort()
                streak_days = []
                current_streak = [completion_dates[0]]
                
                for i in range(1, len(completion_dates)):
                    if completion_dates[i] - completion_dates[i-1] == timedelta(days=1):
                        current_streak.append(completion_dates[i])
                    else:
                        if len(current_streak) >= 3:
                            streak_days.extend(current_streak)
                        current_streak = [completion_dates[i]]
                
                if len(current_streak) >= 3:
                    streak_days.extend(current_streak)
                
                if len(streak_days) >= 7:
                    insights.append(ProductivityInsight(
                        type="achievement",
                        title="Consistency Champion",
                        description=f"You've maintained task completion consistency with streaks totaling {len(streak_days)} days!",
                        confidence=0.85,
                        actionable_tips=[
                            "Your consistency is impressive - keep it up!",
                            "Consider setting even more ambitious goals",
                            "Track your streaks to maintain motivation"
                        ],
                        data_source="completion_streaks"
                    ))
        
        return insights

    def _calculate_weekly_score(self, tasks: List[TaskInDB]) -> float:
        """Calculate productivity score for a week"""
        if not tasks:
            return 0.0
        
        completed = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
        total = len(tasks)
        
        # Base completion rate
        completion_rate = completed / total
        
        # Priority weighting
        priority_weights = {"urgent": 3, "high": 2, "medium": 1.5, "low": 1}
        weighted_completed = sum(
            priority_weights.get(t.priority, 1) 
            for t in tasks if t.status == TaskStatus.COMPLETED
        )
        weighted_total = sum(priority_weights.get(t.priority, 1) for t in tasks)
        
        weighted_rate = weighted_completed / weighted_total if weighted_total > 0 else 0
        
        # Combine rates
        return (completion_rate + weighted_rate) / 2

    def _calculate_trend(self, values: List[float]) -> Dict[str, Any]:
        """Calculate trend direction and strength"""
        if len(values) < 2:
            return {"direction": "stable", "strength": 0, "change": 0}
        
        # Simple linear trend calculation
        n = len(values)
        x_sum = sum(range(n))
        y_sum = sum(values)
        xy_sum = sum(i * values[i] for i in range(n))
        x2_sum = sum(i * i for i in range(n))
        
        slope = (n * xy_sum - x_sum * y_sum) / (n * x2_sum - x_sum * x_sum) if (n * x2_sum - x_sum * x_sum) != 0 else 0
        
        direction = "improving" if slope > 0.01 else "declining" if slope < -0.01 else "stable"
        strength = abs(slope)
        change = (values[-1] - values[0]) / values[0] if values[0] != 0 else 0
        
        return {
            "direction": direction,
            "strength": strength,
            "change": change,
            "slope": slope
        }

    def _calculate_current_streak(self, tasks: List[TaskInDB]) -> int:
        """Calculate current consecutive completion streak"""
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED and t.completed_at]
        if not completed_tasks:
            return 0
        
        # Sort by completion date
        completed_tasks.sort(key=lambda x: x.completed_at, reverse=True)
        
        # Count consecutive days from today backwards
        today = datetime.utcnow().date()
        current_streak = 0
        
        for task in completed_tasks:
            task_date = task.completed_at.date()
            expected_date = today - timedelta(days=current_streak)
            
            if task_date == expected_date:
                current_streak += 1
            else:
                break
        
        return current_streak

    def _identify_improvement_areas(self, weekly_stats: Dict[str, Dict[str, Any]]) -> List[str]:
        """Identify areas for productivity improvement"""
        areas = []
        
        if not weekly_stats:
            return areas
        
        avg_completion = sum(stats["completion_rate"] for stats in weekly_stats.values()) / len(weekly_stats)
        
        if avg_completion < 0.6:
            areas.append("Overall task completion rate needs improvement")
        
        # Check for consistency
        completion_rates = [stats["completion_rate"] for stats in weekly_stats.values()]
        if len(completion_rates) > 1:
            variance = sum((rate - avg_completion) ** 2 for rate in completion_rates) / len(completion_rates)
            if variance > 0.1:
                areas.append("Consistency in weekly performance")
        
        return areas

    def _generate_forecast(self, productivity_scores: List[float]) -> Dict[str, Any]:
        """Generate simple productivity forecast"""
        if len(productivity_scores) < 3:
            return {"forecast": "insufficient_data"}
        
        # Simple moving average forecast
        recent_avg = sum(productivity_scores[-3:]) / 3
        overall_avg = sum(productivity_scores) / len(productivity_scores)
        
        trend = self._calculate_trend(productivity_scores)
        
        if trend["direction"] == "improving":
            forecast = "upward_trend"
            confidence = 0.7
        elif trend["direction"] == "declining":
            forecast = "downward_trend"
            confidence = 0.7
        else:
            forecast = "stable"
            confidence = 0.6
        
        return {
            "forecast": forecast,
            "confidence": confidence,
            "predicted_score": recent_avg + (trend["slope"] * 2),  # 2 weeks ahead
            "recommendation": self._get_forecast_recommendation(forecast, recent_avg, overall_avg)
        }

    def _get_forecast_recommendation(self, forecast: str, recent_avg: float, overall_avg: float) -> str:
        """Get recommendation based on forecast"""
        if forecast == "upward_trend":
            return "Great momentum! Consider taking on more challenging tasks to maintain growth."
        elif forecast == "downward_trend":
            return "Focus on fundamentals and consider reducing task load to improve quality."
        elif recent_avg > overall_avg:
            return "You're performing above your average. Keep up the good work!"
        else:
            return "Consider reviewing your task management approach and identifying areas for improvement."


# Global service instance
productivity_heatmaps_service = None

def get_productivity_heatmaps_service(task_service: TaskService) -> ProductivityHeatmapsService:
    """Get productivity heatmaps service instance"""
    global productivity_heatmaps_service
    if productivity_heatmaps_service is None:
        productivity_heatmaps_service = ProductivityHeatmapsService(task_service)
    return productivity_heatmaps_service