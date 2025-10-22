import api from "./api";

export interface ProductivityForecast {
  date: string;
  predicted_tasks_completed: number;
  predicted_productivity_score: number;
  confidence_interval: [number, number];
  factors: Record<string, number>;
}

export interface BurnoutRisk {
  risk_level: string;
  risk_score: number;
  contributing_factors: Array<{
    factor: string;
    impact: number;
    description: string;
  }>;
  recommendations: string[];
  trend: string;
}

export interface PerformanceAnomaly {
  date: string;
  anomaly_score: number;
  is_anomaly: boolean;
  anomaly_type: string;
  description: string;
  severity: string;
}

export interface TrendAnalysis {
  timeframe: string;
  productivity_trend: number;
  completion_rate_trend: number;
  workload_trend: number;
  stress_level_trend: number;
  key_insights: string[];
  seasonal_patterns: Record<string, any>;
}

export interface GoalPrediction {
  goal_id: string;
  achievement_probability: number;
  estimated_completion_date: string;
  required_daily_progress: number;
  risk_factors: string[];
  success_factors: string[];
}

export interface AnalyticsSummary {
  productivity_forecast: ProductivityForecast[];
  burnout_assessment: {
    risk_level: string;
    risk_score: number;
    top_recommendations: string[];
  };
  recent_anomalies: number;
  trend_summary: {
    productivity_direction: string;
    key_insight: string;
  };
  alerts: string[];
  recommendations: string[];
  overall_health_score: number;
}

export interface ModelPerformance {
  productivity_forecasting: {
    accuracy: number;
    mean_absolute_error: number;
    last_trained: string;
    training_samples: number;
  };
  burnout_detection: {
    accuracy: number;
    precision: number;
    recall: number;
    last_trained: string;
    training_samples: number;
  };
  anomaly_detection: {
    detection_rate: number;
    false_positive_rate: number;
    last_trained: string;
    training_samples: number;
  };
  goal_prediction: {
    accuracy: number;
    prediction_horizon: string;
    last_trained: string;
    training_samples: number;
  };
}

class PredictiveAnalyticsService {
  // Get productivity forecast
  async getProductivityForecast(
    daysAhead: number = 7
  ): Promise<ProductivityForecast[]> {
    try {
      const response = await api.get(
        "/predictive-analytics/productivity-forecast",
        {
          params: { days_ahead: daysAhead },
        }
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get productivity forecast:", error);
      throw error;
    }
  }

  // Get burnout risk assessment
  async getBurnoutAssessment(): Promise<BurnoutRisk> {
    try {
      const response = await api.get(
        "/predictive-analytics/burnout-assessment"
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get burnout assessment:", error);
      throw error;
    }
  }

  // Get performance anomalies
  async getPerformanceAnomalies(
    daysBack: number = 30
  ): Promise<PerformanceAnomaly[]> {
    try {
      const response = await api.get(
        "/predictive-analytics/performance-anomalies",
        {
          params: { days_back: daysBack },
        }
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get performance anomalies:", error);
      throw error;
    }
  }

  // Get trend analysis
  async getTrendAnalysis(timeframe: string = "month"): Promise<TrendAnalysis> {
    try {
      const response = await api.get("/predictive-analytics/trend-analysis", {
        params: { timeframe },
      });
      return response.data;
    } catch (error) {
      console.error("Failed to get trend analysis:", error);
      throw error;
    }
  }

  // Get goal achievement prediction
  async getGoalPrediction(goalId: string): Promise<GoalPrediction> {
    try {
      const response = await api.get(
        `/predictive-analytics/goal-prediction/${goalId}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get goal prediction:", error);
      throw error;
    }
  }

  // Get comprehensive analytics summary
  async getAnalyticsSummary(): Promise<AnalyticsSummary> {
    try {
      const response = await api.get("/predictive-analytics/insights/summary");
      return response.data;
    } catch (error) {
      console.error("Failed to get analytics summary:", error);
      throw error;
    }
  }

  // Retrain ML models
  async retrainModels(): Promise<{
    message: string;
    timestamp: string;
    user_id: string;
  }> {
    try {
      const response = await api.post("/predictive-analytics/retrain-models");
      return response.data;
    } catch (error) {
      console.error("Failed to retrain models:", error);
      throw error;
    }
  }

  // Get model performance metrics
  async getModelPerformance(): Promise<ModelPerformance> {
    try {
      const response = await api.get("/predictive-analytics/model-performance");
      return response.data;
    } catch (error) {
      console.error("Failed to get model performance:", error);
      throw error;
    }
  }

  // Mock data generators for development/demo purposes
  async getMockProductivityForecast(
    daysAhead: number = 7
  ): Promise<ProductivityForecast[]> {
    const baseDate = new Date();
    const forecasts: ProductivityForecast[] = [];

    for (let i = 1; i <= daysAhead; i++) {
      const date = new Date(baseDate.getTime() + i * 24 * 60 * 60 * 1000);
      const baseScore = 70 + Math.random() * 25; // 70-95 range

      forecasts.push({
        date: date.toISOString(),
        predicted_tasks_completed: Math.floor(3 + Math.random() * 8), // 3-10 tasks
        predicted_productivity_score: Math.round(baseScore),
        confidence_interval: [
          Math.round(baseScore - 10),
          Math.round(baseScore + 10),
        ] as [number, number],
        factors: {
          energy_level: Math.random(),
          workload: Math.random(),
          focus_time: Math.random(),
          stress_level: Math.random(),
        },
      });
    }

    return forecasts;
  }

  async getMockBurnoutAssessment(): Promise<BurnoutRisk> {
    const riskLevels = ["low", "medium", "high", "critical"];
    const riskLevel = riskLevels[Math.floor(Math.random() * riskLevels.length)];
    const riskScore =
      {
        low: 0.1 + Math.random() * 0.2,
        medium: 0.3 + Math.random() * 0.3,
        high: 0.6 + Math.random() * 0.2,
        critical: 0.8 + Math.random() * 0.2,
      }[riskLevel] || 0.1;

    return {
      risk_level: riskLevel,
      risk_score: riskScore,
      contributing_factors: [
        {
          factor: "Workload",
          impact: 0.7,
          description: "High task volume detected",
        },
        {
          factor: "Work-life balance",
          impact: 0.5,
          description: "Extended working hours",
        },
        {
          factor: "Stress indicators",
          impact: 0.3,
          description: "Increased task switching",
        },
      ],
      recommendations: [
        "Take regular breaks throughout the day",
        "Consider reducing workload temporarily",
        "Practice stress management techniques",
        "Ensure adequate sleep and rest",
        "Seek support if needed",
      ],
      trend: Math.random() > 0.5 ? "improving" : "stable",
    };
  }

  async getMockPerformanceAnomalies(
    daysBack: number = 30
  ): Promise<PerformanceAnomaly[]> {
    const anomalies: PerformanceAnomaly[] = [];
    const baseDate = new Date();
    const anomalyTypes = ["productivity_drop", "overwork", "unusual_pattern"];
    const severities = ["low", "medium", "high"];

    // Generate 3-7 random anomalies
    const count = 3 + Math.floor(Math.random() * 5);

    for (let i = 0; i < count; i++) {
      const daysAgo = Math.floor(Math.random() * daysBack);
      const date = new Date(baseDate.getTime() - daysAgo * 24 * 60 * 60 * 1000);
      const anomalyType =
        anomalyTypes[Math.floor(Math.random() * anomalyTypes.length)];
      const severity =
        severities[Math.floor(Math.random() * severities.length)];

      anomalies.push({
        date: date.toISOString(),
        anomaly_score: 0.3 + Math.random() * 0.7,
        is_anomaly: true,
        anomaly_type: anomalyType,
        description: this.getAnomalyDescription(anomalyType),
        severity: severity,
      });
    }

    return anomalies.sort(
      (a, b) => new Date(b.date).getTime() - new Date(a.date).getTime()
    );
  }

  async getMockTrendAnalysis(
    timeframe: string = "month"
  ): Promise<TrendAnalysis> {
    return {
      timeframe,
      productivity_trend: (Math.random() - 0.5) * 0.1, // -0.05 to 0.05
      completion_rate_trend: (Math.random() - 0.5) * 0.08,
      workload_trend: (Math.random() - 0.5) * 0.06,
      stress_level_trend: (Math.random() - 0.5) * 0.04,
      key_insights: [
        "Productivity shows upward trend in morning hours",
        "Task completion rate has improved by 15% this month",
        "Stress levels are within healthy range",
        "Work-life balance shows positive indicators",
      ],
      seasonal_patterns: {
        peak_productivity_hours: ["9:00", "10:00", "11:00", "14:00", "15:00"],
        low_energy_periods: ["13:00", "16:00", "17:00"],
        best_days: ["Tuesday", "Wednesday", "Thursday"],
      },
    };
  }

  async getMockAnalyticsSummary(): Promise<AnalyticsSummary> {
    const forecast = await this.getMockProductivityForecast(3);
    const burnout = await this.getMockBurnoutAssessment();

    return {
      productivity_forecast: forecast,
      burnout_assessment: {
        risk_level: burnout.risk_level,
        risk_score: burnout.risk_score,
        top_recommendations: burnout.recommendations.slice(0, 3),
      },
      recent_anomalies: Math.floor(Math.random() * 5),
      trend_summary: {
        productivity_direction: Math.random() > 0.5 ? "improving" : "stable",
        key_insight: "Overall productivity trends are positive",
      },
      alerts: this.generateMockAlerts(burnout.risk_level),
      recommendations: burnout.recommendations.slice(0, 5),
      overall_health_score: Math.round(60 + Math.random() * 35), // 60-95 range
    };
  }

  private getAnomalyDescription(type: string): string {
    const descriptions = {
      productivity_drop:
        "Significant decrease in task completion rate detected",
      overwork: "Unusually high workload and extended hours identified",
      unusual_pattern:
        "Atypical work pattern - different from historical behavior",
    };
    return (
      descriptions[type as keyof typeof descriptions] ||
      "Performance anomaly detected"
    );
  }

  private generateMockAlerts(riskLevel: string): string[] {
    const alerts: string[] = [];

    if (riskLevel === "high" || riskLevel === "critical") {
      alerts.push(
        `⚠️ ${riskLevel} burnout risk detected - immediate attention needed`
      );
    }

    if (Math.random() > 0.7) {
      alerts.push(
        "📉 Productivity dip predicted for tomorrow - consider light workload"
      );
    }

    if (Math.random() > 0.8) {
      alerts.push("🚨 Multiple performance anomalies detected this week");
    }

    return alerts;
  }
}

export const predictiveAnalyticsService = new PredictiveAnalyticsService();
export default predictiveAnalyticsService;
