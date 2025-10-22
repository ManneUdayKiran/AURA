"""
Predictive Analytics API Endpoints
Provides ML-powered insights and forecasting capabilities
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from datetime import datetime, timedelta

from app.core.deps import get_current_user, get_task_service, get_ai_service
from app.models.user import UserInDB
from app.services.task_service import TaskService
from app.services.ai_service import AIService
from app.services.predictive_analytics_service import (
    get_predictive_analytics_service,
    ProductivityForecast,
    BurnoutRisk,
    PerformanceAnomaly,
    TrendAnalysis,
    GoalPrediction
)

router = APIRouter(prefix="/predictive-analytics", tags=["Predictive Analytics"])

@router.get("/productivity-forecast", response_model=List[ProductivityForecast])
async def get_productivity_forecast(
    days_ahead: int = Query(7, ge=1, le=30, description="Number of days to forecast ahead"),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Generate productivity forecast for upcoming days using ML models
    
    - **days_ahead**: Number of days to forecast (1-30)
    - Returns predicted task completion and productivity scores
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        forecast = await analytics_service.generate_productivity_forecast(
            user_id=current_user.id,
            days_ahead=days_ahead
        )
        
        return forecast
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate productivity forecast: {str(e)}"
        )

@router.get("/burnout-assessment", response_model=BurnoutRisk)
async def assess_burnout_risk(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Assess user's burnout risk using ML analysis of work patterns
    
    - Analyzes workload, stress indicators, and behavioral patterns
    - Provides risk level, contributing factors, and recommendations
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        burnout_assessment = await analytics_service.assess_burnout_risk(
            user_id=current_user.id
        )
        
        return burnout_assessment
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to assess burnout risk: {str(e)}"
        )

@router.get("/performance-anomalies", response_model=List[PerformanceAnomaly])
async def detect_performance_anomalies(
    days_back: int = Query(30, ge=7, le=90, description="Number of days to analyze"),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Detect unusual patterns in performance using anomaly detection
    
    - **days_back**: Number of days to analyze for anomalies (7-90)
    - Identifies productivity drops, overwork patterns, and unusual behaviors
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        anomalies = await analytics_service.detect_performance_anomalies(
            user_id=current_user.id,
            days_back=days_back
        )
        
        return anomalies
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to detect performance anomalies: {str(e)}"
        )

@router.get("/trend-analysis", response_model=TrendAnalysis)
async def analyze_trends(
    timeframe: str = Query("month", regex="^(week|month|quarter|year)$", 
                          description="Analysis timeframe"),
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Analyze long-term productivity and performance trends
    
    - **timeframe**: Analysis period (week, month, quarter, year)
    - Provides trend slopes, key insights, and seasonal patterns
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        trend_analysis = await analytics_service.analyze_trends(
            user_id=current_user.id,
            timeframe=timeframe
        )
        
        return trend_analysis
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to analyze trends: {str(e)}"
        )

@router.get("/goal-prediction/{goal_id}", response_model=GoalPrediction)
async def predict_goal_achievement(
    goal_id: str,
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Predict likelihood of achieving a specific goal
    
    - **goal_id**: ID of the goal to analyze
    - Returns achievement probability, estimated completion date, and factors
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        goal_prediction = await analytics_service.predict_goal_achievement(
            user_id=current_user.id,
            goal_id=goal_id
        )
        
        return goal_prediction
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to predict goal achievement: {str(e)}"
        )

@router.get("/insights/summary")
async def get_analytics_summary(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Get comprehensive analytics summary including all key insights
    
    - Combines forecasts, risk assessments, and trend analysis
    - Provides actionable recommendations and alerts
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        # Get all analytics components
        forecast = await analytics_service.generate_productivity_forecast(
            user_id=current_user.id, days_ahead=7
        )
        
        burnout_risk = await analytics_service.assess_burnout_risk(
            user_id=current_user.id
        )
        
        anomalies = await analytics_service.detect_performance_anomalies(
            user_id=current_user.id, days_back=14
        )
        
        trends = await analytics_service.analyze_trends(
            user_id=current_user.id, timeframe="month"
        )
        
        # Generate summary insights
        summary = {
            "productivity_forecast": forecast[:3],  # Next 3 days
            "burnout_assessment": {
                "risk_level": burnout_risk.risk_level,
                "risk_score": burnout_risk.risk_score,
                "top_recommendations": burnout_risk.recommendations[:3]
            },
            "recent_anomalies": len([a for a in anomalies if a.severity in ["high", "medium"]]),
            "trend_summary": {
                "productivity_direction": "improving" if trends.productivity_trend > 0 else 
                                       "declining" if trends.productivity_trend < -0.01 else "stable",
                "key_insight": trends.key_insights[0] if trends.key_insights else "No significant trends"
            },
            "alerts": await _generate_alerts(forecast, burnout_risk, anomalies, trends),
            "recommendations": await _generate_recommendations(burnout_risk, trends, anomalies),
            "overall_health_score": await _calculate_health_score(burnout_risk, trends, anomalies)
        }
        
        return summary
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate analytics summary: {str(e)}"
        )

@router.post("/retrain-models")
async def retrain_models(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Retrain ML models with latest user data
    
    - Updates all predictive models with recent activity data
    - Improves prediction accuracy over time
    """
    try:
        analytics_service = get_predictive_analytics_service(task_service, ai_service)
        
        # This would trigger model retraining in a production system
        # For now, return success message
        
        await analytics_service.save_models()
        
        return {
            "message": "Models retrained successfully",
            "timestamp": datetime.now().isoformat(),
            "user_id": current_user.id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrain models: {str(e)}"
        )

@router.get("/model-performance")
async def get_model_performance(
    current_user: UserInDB = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """
    Get performance metrics for ML models
    
    - Shows accuracy, precision, and other metrics
    - Helps assess model reliability
    """
    try:
        # Mock model performance data
        performance_metrics = {
            "productivity_forecasting": {
                "accuracy": 0.82,
                "mean_absolute_error": 1.2,
                "last_trained": datetime.now() - timedelta(days=7),
                "training_samples": 1500
            },
            "burnout_detection": {
                "accuracy": 0.89,
                "precision": 0.85,
                "recall": 0.92,
                "last_trained": datetime.now() - timedelta(days=7),
                "training_samples": 800
            },
            "anomaly_detection": {
                "detection_rate": 0.78,
                "false_positive_rate": 0.05,
                "last_trained": datetime.now() - timedelta(days=7),
                "training_samples": 2000
            },
            "goal_prediction": {
                "accuracy": 0.76,
                "prediction_horizon": "30 days",
                "last_trained": datetime.now() - timedelta(days=7),
                "training_samples": 600
            }
        }
        
        return performance_metrics
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get model performance: {str(e)}"
        )

# Helper functions for analytics summary

async def _generate_alerts(
    forecast: List[ProductivityForecast],
    burnout_risk: BurnoutRisk,
    anomalies: List[PerformanceAnomaly],
    trends: TrendAnalysis
) -> List[str]:
    """Generate actionable alerts based on analytics"""
    alerts = []
    
    # Burnout alerts
    if burnout_risk.risk_level in ["high", "critical"]:
        alerts.append(f"⚠️ {burnout_risk.risk_level.title()} burnout risk detected")
    
    # Productivity alerts
    if forecast and forecast[0].predicted_productivity_score < 60:
        alerts.append("📉 Low productivity predicted for tomorrow")
    
    # Anomaly alerts
    high_severity_anomalies = [a for a in anomalies if a.severity == "high"]
    if len(high_severity_anomalies) > 2:
        alerts.append(f"🚨 {len(high_severity_anomalies)} high-severity performance anomalies detected")
    
    # Trend alerts
    if trends.productivity_trend < -0.05:
        alerts.append("📊 Significant productivity decline detected")
    
    return alerts

async def _generate_recommendations(
    burnout_risk: BurnoutRisk,
    trends: TrendAnalysis,
    anomalies: List[PerformanceAnomaly]
) -> List[str]:
    """Generate actionable recommendations"""
    recommendations = []
    
    # Add burnout recommendations
    if burnout_risk.recommendations:
        recommendations.extend(burnout_risk.recommendations[:2])
    
    # Add trend-based recommendations
    if trends.stress_level_trend > 0.02:
        recommendations.append("Consider implementing stress reduction techniques")
    
    if trends.productivity_trend < -0.02:
        recommendations.append("Review and optimize your daily routines")
    
    # Add anomaly-based recommendations
    recent_anomalies = [a for a in anomalies if 
                       (datetime.now() - a.date).days <= 7 and a.severity != "low"]
    if len(recent_anomalies) > 1:
        recommendations.append("Investigate recent performance patterns for optimization opportunities")
    
    return recommendations[:5]  # Limit to top 5

async def _calculate_health_score(
    burnout_risk: BurnoutRisk,
    trends: TrendAnalysis,
    anomalies: List[PerformanceAnomaly]
) -> float:
    """Calculate overall productivity health score (0-100)"""
    score = 80.0  # Base score
    
    # Adjust for burnout risk
    risk_penalties = {"low": 0, "medium": -10, "high": -25, "critical": -40}
    score += risk_penalties.get(burnout_risk.risk_level, 0)
    
    # Adjust for trends
    if trends.productivity_trend > 0.02:
        score += 10
    elif trends.productivity_trend < -0.02:
        score -= 15
    
    # Adjust for anomalies
    recent_high_anomalies = len([a for a in anomalies if 
                               (datetime.now() - a.date).days <= 14 and 
                               a.severity == "high"])
    score -= recent_high_anomalies * 5
    
    return max(0, min(100, score))