"""
Predictive Analytics Service for AURA
Provides ML-powered insights for productivity forecasting, burnout detection, and performance analysis
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import logging
from pathlib import Path

from app.services.task_service import TaskService
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)

@dataclass
class ProductivityForecast:
    """Productivity forecast data structure"""
    date: datetime
    predicted_tasks_completed: int
    predicted_productivity_score: float
    confidence_interval: Tuple[float, float]
    factors: Dict[str, float]

@dataclass
class BurnoutRisk:
    """Burnout risk assessment data structure"""
    risk_level: str  # "low", "medium", "high", "critical"
    risk_score: float  # 0.0 to 1.0
    contributing_factors: List[Dict[str, Any]]
    recommendations: List[str]
    trend: str  # "improving", "stable", "declining"

@dataclass
class PerformanceAnomaly:
    """Performance anomaly detection result"""
    date: datetime
    anomaly_score: float
    is_anomaly: bool
    anomaly_type: str  # "productivity_drop", "overwork", "unusual_pattern"
    description: str
    severity: str  # "low", "medium", "high"

@dataclass
class TrendAnalysis:
    """Long-term trend analysis"""
    timeframe: str
    productivity_trend: float  # slope of trend line
    completion_rate_trend: float
    workload_trend: float
    stress_level_trend: float
    key_insights: List[str]
    seasonal_patterns: Dict[str, Any]

@dataclass
class GoalPrediction:
    """Goal achievement prediction"""
    goal_id: str
    achievement_probability: float
    estimated_completion_date: datetime
    required_daily_progress: float
    risk_factors: List[str]
    success_factors: List[str]

class PredictiveAnalyticsService:
    """Advanced ML-powered analytics service"""
    
    def __init__(self, task_service: TaskService, ai_service: AIService):
        self.task_service = task_service
        self.ai_service = ai_service
        self.models = {}
        self.scalers = {}
        self.model_path = Path("models")
        self.model_path.mkdir(exist_ok=True)
        
        # Initialize ML models
        self._initialize_models()
    
    def _initialize_models(self) -> None:
        """Initialize ML models for predictions"""
        try:
            # Productivity forecasting model
            self.models['productivity'] = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            
            # Burnout detection model
            self.models['burnout'] = RandomForestRegressor(
                n_estimators=50,
                random_state=42
            )
            
            # Anomaly detection model
            self.models['anomaly'] = IsolationForest(
                contamination=0.1,
                random_state=42
            )
            
            # Goal achievement model
            self.models['goal_prediction'] = RandomForestRegressor(
                n_estimators=75,
                random_state=42
            )
            
            # Initialize scalers
            for model_name in ['productivity', 'burnout', 'goal_prediction']:
                self.scalers[model_name] = StandardScaler()
            
            logger.info("ML models initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ML models: {e}")
            raise
    
    async def generate_productivity_forecast(
        self, 
        user_id: str, 
        days_ahead: int = 7
    ) -> List[ProductivityForecast]:
        """Generate productivity forecast for upcoming days"""
        try:
            # Get historical data
            historical_data = await self._get_historical_productivity_data(user_id)
            
            if len(historical_data) < 14:  # Need at least 2 weeks of data
                return await self._generate_baseline_forecast(user_id, days_ahead)
            
            # Prepare features and train model
            X, y = self._prepare_productivity_features(historical_data)
            
            if len(X) > 0:
                # Split and train
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42
                )
                
                # Scale features
                X_train_scaled = self.scalers['productivity'].fit_transform(X_train)
                X_test_scaled = self.scalers['productivity'].transform(X_test)
                
                # Train model
                self.models['productivity'].fit(X_train_scaled, y_train)
                
                # Generate predictions
                forecasts = []
                base_date = datetime.now()
                
                for i in range(days_ahead):
                    pred_date = base_date + timedelta(days=i+1)
                    features = await self._extract_forecast_features(user_id, pred_date)
                    
                    if features is not None:
                        features_scaled = self.scalers['productivity'].transform([features])
                        prediction = self.models['productivity'].predict(features_scaled)[0]
                        
                        # Calculate confidence interval
                        confidence = self._calculate_confidence_interval(
                            X_test_scaled, y_test, features_scaled[0]
                        )
                        
                        forecast = ProductivityForecast(
                            date=pred_date,
                            predicted_tasks_completed=max(0, int(prediction * 10)),  # Scale to tasks
                            predicted_productivity_score=min(100, max(0, prediction * 100)),
                            confidence_interval=confidence,
                            factors=self._analyze_prediction_factors(features)
                        )
                        forecasts.append(forecast)
                
                return forecasts
            
            return await self._generate_baseline_forecast(user_id, days_ahead)
            
        except Exception as e:
            logger.error(f"Failed to generate productivity forecast: {e}")
            return await self._generate_baseline_forecast(user_id, days_ahead)
    
    async def assess_burnout_risk(self, user_id: str) -> BurnoutRisk:
        """Assess user's burnout risk using ML analysis"""
        try:
            # Get comprehensive user data
            user_metrics = await self._get_burnout_metrics(user_id)
            
            if not user_metrics:
                return BurnoutRisk(
                    risk_level="unknown",
                    risk_score=0.0,
                    contributing_factors=[],
                    recommendations=["Insufficient data for analysis"],
                    trend="stable"
                )
            
            # Prepare features for burnout detection
            features = self._prepare_burnout_features(user_metrics)
            
            if len(features) > 0:
                # Scale features
                features_scaled = self.scalers['burnout'].fit_transform([features])
                
                # Predict burnout risk (0.0 to 1.0)
                risk_score = min(1.0, max(0.0, 
                    self.models['burnout'].predict(features_scaled)[0]
                ))
                
                # Determine risk level
                if risk_score < 0.3:
                    risk_level = "low"
                elif risk_score < 0.6:
                    risk_level = "medium"
                elif risk_score < 0.8:
                    risk_level = "high"
                else:
                    risk_level = "critical"
                
                # Analyze contributing factors
                factors = self._analyze_burnout_factors(user_metrics, features)
                
                # Generate recommendations
                recommendations = self._generate_burnout_recommendations(
                    risk_level, factors
                )
                
                # Determine trend
                trend = await self._analyze_burnout_trend(user_id)
                
                return BurnoutRisk(
                    risk_level=risk_level,
                    risk_score=risk_score,
                    contributing_factors=factors,
                    recommendations=recommendations,
                    trend=trend
                )
            
            return await self._generate_baseline_burnout_assessment(user_id)
            
        except Exception as e:
            logger.error(f"Failed to assess burnout risk: {e}")
            return await self._generate_baseline_burnout_assessment(user_id)
    
    async def detect_performance_anomalies(
        self, 
        user_id: str, 
        days_back: int = 30
    ) -> List[PerformanceAnomaly]:
        """Detect unusual patterns in user performance"""
        try:
            # Get performance data
            performance_data = await self._get_performance_data(user_id, days_back)
            
            if len(performance_data) < 7:  # Need at least a week of data
                return []
            
            # Prepare features for anomaly detection
            features = self._prepare_anomaly_features(performance_data)
            
            if len(features) > 0:
                # Fit anomaly detection model
                self.models['anomaly'].fit(features)
                
                # Detect anomalies
                anomaly_scores = self.models['anomaly'].decision_function(features)
                anomaly_predictions = self.models['anomaly'].predict(features)
                
                anomalies = []
                for i, (score, is_anomaly) in enumerate(zip(anomaly_scores, anomaly_predictions)):
                    if is_anomaly == -1:  # Anomaly detected
                        date = performance_data[i]['date']
                        
                        # Classify anomaly type
                        anomaly_type = self._classify_anomaly_type(
                            performance_data[i], features[i]
                        )
                        
                        # Determine severity
                        severity = "high" if score < -0.5 else "medium" if score < -0.2 else "low"
                        
                        anomaly = PerformanceAnomaly(
                            date=date,
                            anomaly_score=abs(score),
                            is_anomaly=True,
                            anomaly_type=anomaly_type,
                            description=self._generate_anomaly_description(anomaly_type, performance_data[i]),
                            severity=severity
                        )
                        anomalies.append(anomaly)
                
                return sorted(anomalies, key=lambda x: x.date, reverse=True)
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to detect performance anomalies: {e}")
            return []
    
    async def analyze_trends(self, user_id: str, timeframe: str = "month") -> TrendAnalysis:
        """Analyze long-term productivity and performance trends"""
        try:
            # Get trend data based on timeframe
            days_back = {"week": 7, "month": 30, "quarter": 90, "year": 365}.get(timeframe, 30)
            trend_data = await self._get_trend_data(user_id, days_back)
            
            if len(trend_data) < 5:  # Need minimum data points
                return TrendAnalysis(
                    timeframe=timeframe,
                    productivity_trend=0.0,
                    completion_rate_trend=0.0,
                    workload_trend=0.0,
                    stress_level_trend=0.0,
                    key_insights=["Insufficient data for trend analysis"],
                    seasonal_patterns={}
                )
            
            # Calculate trend slopes using linear regression
            dates = [data['date_numeric'] for data in trend_data]
            productivity_scores = [data['productivity_score'] for data in trend_data]
            completion_rates = [data['completion_rate'] for data in trend_data]
            workloads = [data['workload'] for data in trend_data]
            stress_levels = [data['stress_level'] for data in trend_data]
            
            # Fit linear regression models
            lr = LinearRegression()
            
            X = np.array(dates).reshape(-1, 1)
            
            lr.fit(X, productivity_scores)
            productivity_trend = lr.coef_[0]
            
            lr.fit(X, completion_rates)
            completion_rate_trend = lr.coef_[0]
            
            lr.fit(X, workloads)
            workload_trend = lr.coef_[0]
            
            lr.fit(X, stress_levels)
            stress_level_trend = lr.coef_[0]
            
            # Generate insights
            insights = self._generate_trend_insights(
                productivity_trend, completion_rate_trend, 
                workload_trend, stress_level_trend, timeframe
            )
            
            # Detect seasonal patterns
            seasonal_patterns = self._detect_seasonal_patterns(trend_data)
            
            return TrendAnalysis(
                timeframe=timeframe,
                productivity_trend=productivity_trend,
                completion_rate_trend=completion_rate_trend,
                workload_trend=workload_trend,
                stress_level_trend=stress_level_trend,
                key_insights=insights,
                seasonal_patterns=seasonal_patterns
            )
            
        except Exception as e:
            logger.error(f"Failed to analyze trends: {e}")
            return TrendAnalysis(
                timeframe=timeframe,
                productivity_trend=0.0,
                completion_rate_trend=0.0,
                workload_trend=0.0,
                stress_level_trend=0.0,
                key_insights=[f"Error analyzing trends: {str(e)}"],
                seasonal_patterns={}
            )
    
    async def predict_goal_achievement(
        self, 
        user_id: str, 
        goal_id: str
    ) -> GoalPrediction:
        """Predict likelihood of achieving a specific goal"""
        try:
            # Get goal and progress data
            goal_data = await self._get_goal_data(user_id, goal_id)
            
            if not goal_data:
                raise ValueError(f"Goal {goal_id} not found")
            
            # Get historical performance data
            performance_data = await self._get_performance_data(user_id, 60)  # 2 months
            
            # Prepare features for goal prediction
            features = self._prepare_goal_features(goal_data, performance_data)
            
            if len(features) > 0:
                # Scale features
                features_scaled = self.scalers['goal_prediction'].fit_transform([features])
                
                # Predict achievement probability
                achievement_prob = min(1.0, max(0.0,
                    self.models['goal_prediction'].predict(features_scaled)[0]
                ))
                
                # Estimate completion date
                estimated_date = self._estimate_completion_date(goal_data, achievement_prob)
                
                # Calculate required daily progress
                required_progress = self._calculate_required_progress(goal_data)
                
                # Identify risk and success factors
                risk_factors, success_factors = self._analyze_goal_factors(
                    goal_data, performance_data, achievement_prob
                )
                
                return GoalPrediction(
                    goal_id=goal_id,
                    achievement_probability=achievement_prob,
                    estimated_completion_date=estimated_date,
                    required_daily_progress=required_progress,
                    risk_factors=risk_factors,
                    success_factors=success_factors
                )
            
            return await self._generate_baseline_goal_prediction(goal_id)
            
        except Exception as e:
            logger.error(f"Failed to predict goal achievement: {e}")
            return await self._generate_baseline_goal_prediction(goal_id)
    
    # Helper methods for data preparation and feature engineering
    
    async def _get_historical_productivity_data(self, user_id: str) -> List[Dict]:
        """Get historical productivity data for ML training"""
        # This would typically query your database
        # For now, return mock data structure
        return []
    
    async def _get_burnout_metrics(self, user_id: str) -> Dict:
        """Get comprehensive metrics for burnout assessment"""
        # Mock implementation - would get real user metrics
        return {}
    
    async def _get_performance_data(self, user_id: str, days_back: int) -> List[Dict]:
        """Get performance data for anomaly detection"""
        # Mock implementation
        return []
    
    async def _get_trend_data(self, user_id: str, days_back: int) -> List[Dict]:
        """Get trend analysis data"""
        # Mock implementation
        return []
    
    async def _get_goal_data(self, user_id: str, goal_id: str) -> Optional[Dict]:
        """Get goal and progress data"""
        # Mock implementation
        return None
    
    def _prepare_productivity_features(self, data: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features for productivity forecasting"""
        # Mock implementation
        return np.array([]), np.array([])
    
    def _prepare_burnout_features(self, metrics: Dict) -> List[float]:
        """Prepare features for burnout detection"""
        # Mock implementation
        return []
    
    def _prepare_anomaly_features(self, data: List[Dict]) -> np.ndarray:
        """Prepare features for anomaly detection"""
        # Mock implementation
        return np.array([])
    
    def _prepare_goal_features(self, goal_data: Dict, performance_data: List[Dict]) -> List[float]:
        """Prepare features for goal achievement prediction"""
        # Mock implementation
        return []
    
    async def _extract_forecast_features(self, user_id: str, date: datetime) -> Optional[List[float]]:
        """Extract features for forecasting a specific date"""
        # Mock implementation
        return None
    
    def _calculate_confidence_interval(self, X_test: np.ndarray, y_test: np.ndarray, features: np.ndarray) -> Tuple[float, float]:
        """Calculate prediction confidence interval"""
        # Mock implementation
        return (0.0, 0.0)
    
    def _analyze_prediction_factors(self, features: List[float]) -> Dict[str, float]:
        """Analyze factors contributing to prediction"""
        # Mock implementation
        return {}
    
    def _analyze_burnout_factors(self, metrics: Dict, features: List[float]) -> List[Dict[str, Any]]:
        """Analyze factors contributing to burnout risk"""
        # Mock implementation
        return []
    
    def _generate_burnout_recommendations(self, risk_level: str, factors: List[Dict]) -> List[str]:
        """Generate burnout prevention recommendations"""
        recommendations = {
            "low": [
                "Maintain current work-life balance",
                "Continue regular breaks and exercise",
                "Monitor stress levels periodically"
            ],
            "medium": [
                "Consider reducing workload temporarily",
                "Implement stress management techniques",
                "Ensure adequate sleep and rest",
                "Schedule regular downtime"
            ],
            "high": [
                "Take immediate steps to reduce stress",
                "Consider taking time off",
                "Seek support from colleagues or supervisor",
                "Implement daily mindfulness practices"
            ],
            "critical": [
                "Immediate intervention required",
                "Consider professional counseling",
                "Take extended time off if possible",
                "Reassess work responsibilities and priorities"
            ]
        }
        return recommendations.get(risk_level, [])
    
    async def _analyze_burnout_trend(self, user_id: str) -> str:
        """Analyze burnout risk trend over time"""
        # Mock implementation
        return "stable"
    
    def _classify_anomaly_type(self, day_data: Dict, features: np.ndarray) -> str:
        """Classify type of performance anomaly"""
        # Mock implementation
        return "productivity_drop"
    
    def _generate_anomaly_description(self, anomaly_type: str, day_data: Dict) -> str:
        """Generate human-readable anomaly description"""
        descriptions = {
            "productivity_drop": "Significant decrease in task completion rate",
            "overwork": "Unusually high workload detected",
            "unusual_pattern": "Atypical work pattern identified"
        }
        return descriptions.get(anomaly_type, "Performance anomaly detected")
    
    def _generate_trend_insights(self, prod_trend: float, comp_trend: float, 
                               work_trend: float, stress_trend: float, timeframe: str) -> List[str]:
        """Generate insights from trend analysis"""
        insights = []
        
        if prod_trend > 0.01:
            insights.append(f"Productivity is trending upward over the {timeframe}")
        elif prod_trend < -0.01:
            insights.append(f"Productivity shows declining trend over the {timeframe}")
        
        if stress_trend > 0.01:
            insights.append("Stress levels are increasing - consider workload management")
        elif stress_trend < -0.01:
            insights.append("Stress levels are improving - current strategies are effective")
        
        return insights or ["No significant trends detected in the selected timeframe"]
    
    def _detect_seasonal_patterns(self, data: List[Dict]) -> Dict[str, Any]:
        """Detect seasonal patterns in productivity data"""
        # Mock implementation
        return {}
    
    def _estimate_completion_date(self, goal_data: Dict, achievement_prob: float) -> datetime:
        """Estimate goal completion date based on current progress"""
        # Mock implementation
        return datetime.now() + timedelta(days=30)
    
    def _calculate_required_progress(self, goal_data: Dict) -> float:
        """Calculate required daily progress to meet goal"""
        # Mock implementation
        return 0.0
    
    def _analyze_goal_factors(self, goal_data: Dict, performance_data: List[Dict], 
                            achievement_prob: float) -> Tuple[List[str], List[str]]:
        """Analyze risk and success factors for goal achievement"""
        risk_factors = []
        success_factors = []
        
        if achievement_prob < 0.5:
            risk_factors.extend([
                "Current progress rate below target",
                "Historical completion patterns suggest challenges"
            ])
        else:
            success_factors.extend([
                "Strong progress momentum",
                "Consistent performance history"
            ])
        
        return risk_factors, success_factors
    
    # Baseline/fallback methods
    
    async def _generate_baseline_forecast(self, user_id: str, days_ahead: int) -> List[ProductivityForecast]:
        """Generate baseline forecast when insufficient data"""
        forecasts = []
        base_date = datetime.now()
        
        for i in range(days_ahead):
            forecast = ProductivityForecast(
                date=base_date + timedelta(days=i+1),
                predicted_tasks_completed=5,  # Conservative estimate
                predicted_productivity_score=70.0,
                confidence_interval=(60.0, 80.0),
                factors={"baseline": 1.0}
            )
            forecasts.append(forecast)
        
        return forecasts
    
    async def _generate_baseline_burnout_assessment(self, user_id: str) -> BurnoutRisk:
        """Generate baseline burnout assessment"""
        return BurnoutRisk(
            risk_level="low",
            risk_score=0.2,
            contributing_factors=[],
            recommendations=["Monitor work-life balance regularly"],
            trend="stable"
        )
    
    async def _generate_baseline_goal_prediction(self, goal_id: str) -> GoalPrediction:
        """Generate baseline goal prediction"""
        return GoalPrediction(
            goal_id=goal_id,
            achievement_probability=0.7,
            estimated_completion_date=datetime.now() + timedelta(days=30),
            required_daily_progress=0.1,
            risk_factors=["Insufficient historical data"],
            success_factors=["Goal tracking in place"]
        )
    
    async def save_models(self) -> None:
        """Save trained models to disk"""
        try:
            for model_name, model in self.models.items():
                model_file = self.model_path / f"{model_name}_model.joblib"
                joblib.dump(model, model_file)
                
                if model_name in self.scalers:
                    scaler_file = self.model_path / f"{model_name}_scaler.joblib"
                    joblib.dump(self.scalers[model_name], scaler_file)
            
            logger.info("Models saved successfully")
        except Exception as e:
            logger.error(f"Failed to save models: {e}")
    
    async def load_models(self) -> None:
        """Load trained models from disk"""
        try:
            for model_name in ['productivity', 'burnout', 'anomaly', 'goal_prediction']:
                model_file = self.model_path / f"{model_name}_model.joblib"
                if model_file.exists():
                    self.models[model_name] = joblib.load(model_file)
                
                if model_name != 'anomaly':  # Anomaly detection doesn't use scaler
                    scaler_file = self.model_path / f"{model_name}_scaler.joblib"
                    if scaler_file.exists():
                        self.scalers[model_name] = joblib.load(scaler_file)
            
            logger.info("Models loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load models: {e}")


# Singleton instance
_predictive_analytics_service: Optional[PredictiveAnalyticsService] = None

def get_predictive_analytics_service(
    task_service: TaskService = None, 
    ai_service: AIService = None
) -> PredictiveAnalyticsService:
    """Get or create the predictive analytics service instance"""
    global _predictive_analytics_service
    if _predictive_analytics_service is None:
        if task_service is None or ai_service is None:
            raise ValueError("task_service and ai_service required for first initialization")
        _predictive_analytics_service = PredictiveAnalyticsService(task_service, ai_service)
    return _predictive_analytics_service