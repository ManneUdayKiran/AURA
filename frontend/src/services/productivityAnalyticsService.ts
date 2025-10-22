/**
 * Productivity Analytics Service - Tracks user activity and generates insights
 */

import api from "./api";

export interface ProductivityMetrics {
  date: string;
  tasksCompleted: number;
  tasksPlanned: number;
  completionRate: number;
  totalFocusTime: number; // in minutes
  distractionEvents: number;
  productivityScore: number; // 0-100
  topTimeWasters: Array<{
    activity: string;
    timeSpent: number;
    category: string;
  }>;
  achievements: string[];
  focusSessions: Array<{
    startTime: string;
    duration: number;
    task: string;
    efficiency: number;
  }>;
}

export interface WeeklyReport {
  weekStart: string;
  weekEnd: string;
  totalProductiveHours: number;
  avgDailyCompletionRate: number;
  bestDay: {
    date: string;
    score: number;
    reason: string;
  };
  worstDay: {
    date: string;
    score: number;
    reason: string;
  };
  trends: {
    productivity: "improving" | "declining" | "stable";
    focusTime: "increasing" | "decreasing" | "stable";
    efficiency: "up" | "down" | "consistent";
  };
  recommendations: string[];
}

export interface FocusSession {
  id: string;
  taskId?: string;
  startTime: Date;
  endTime?: Date;
  duration: number;
  interruptions: number;
  focusScore: number; // 0-100
  activityType: string;
  notes?: string;
}

export interface DistractionEvent {
  timestamp: Date;
  type: "social_media" | "notification" | "website" | "phone" | "other";
  source: string;
  duration: number;
  impact: "low" | "medium" | "high";
}

export interface GoalProgress {
  id: string;
  title: string;
  description: string;
  targetValue: number;
  currentValue: number;
  unit: string;
  deadline: Date;
  category: "productivity" | "learning" | "health" | "career";
  progress: number; // 0-100
  onTrack: boolean;
  dailyTarget: number;
}

class ProductivityAnalyticsService {
  private baseUrl = "/api/analytics";

  /**
   * Get daily productivity metrics
   */
  async getDailyMetrics(date?: string): Promise<ProductivityMetrics> {
    try {
      const params = date ? { date } : {};
      const response = await api.get(`${this.baseUrl}/daily`, { params });
      return response.data;
    } catch (error) {
      console.error("Failed to get daily metrics:", error);
      throw new Error("Failed to get daily productivity metrics");
    }
  }

  /**
   * Get weekly productivity report
   */
  async getWeeklyReport(weekStart?: string): Promise<WeeklyReport> {
    try {
      const params = weekStart ? { weekStart } : {};
      const response = await api.get(`${this.baseUrl}/weekly`, { params });
      return response.data;
    } catch (error) {
      console.error("Failed to get weekly report:", error);
      throw new Error("Failed to get weekly productivity report");
    }
  }

  /**
   * Start a focus session
   */
  async startFocusSession(
    taskId?: string,
    activityType?: string
  ): Promise<FocusSession> {
    try {
      const response = await api.post(`${this.baseUrl}/focus/start`, {
        taskId,
        activityType: activityType || "work",
      });

      return {
        ...response.data,
        startTime: new Date(response.data.startTime),
      };
    } catch (error) {
      console.error("Failed to start focus session:", error);
      throw new Error("Failed to start focus session");
    }
  }

  /**
   * End a focus session
   */
  async endFocusSession(
    sessionId: string,
    notes?: string
  ): Promise<FocusSession> {
    try {
      const response = await api.post(
        `${this.baseUrl}/focus/${sessionId}/end`,
        {
          notes,
        }
      );

      return {
        ...response.data,
        startTime: new Date(response.data.startTime),
        endTime: new Date(response.data.endTime),
      };
    } catch (error) {
      console.error("Failed to end focus session:", error);
      throw new Error("Failed to end focus session");
    }
  }

  /**
   * Log a distraction event
   */
  async logDistraction(
    distraction: Omit<DistractionEvent, "timestamp">
  ): Promise<void> {
    try {
      await api.post(`${this.baseUrl}/distraction`, {
        ...distraction,
        timestamp: new Date().toISOString(),
      });
    } catch (error) {
      console.error("Failed to log distraction:", error);
      throw new Error("Failed to log distraction");
    }
  }

  /**
   * Get focus session history
   */
  async getFocusHistory(days?: number): Promise<FocusSession[]> {
    try {
      const params = days ? { days } : {};
      const response = await api.get(`${this.baseUrl}/focus/history`, {
        params,
      });

      return response.data.map((session: any) => ({
        ...session,
        startTime: new Date(session.startTime),
        endTime: session.endTime ? new Date(session.endTime) : undefined,
      }));
    } catch (error) {
      console.error("Failed to get focus history:", error);
      throw new Error("Failed to get focus history");
    }
  }

  /**
   * Generate productivity insights
   */
  async generateInsights(
    timeframe: "day" | "week" | "month" = "week"
  ): Promise<{
    insights: Array<{
      type: "achievement" | "improvement" | "warning" | "suggestion";
      title: string;
      description: string;
      data?: any;
      actionable: boolean;
      priority: "low" | "medium" | "high";
    }>;
    overallScore: number;
    trending: "up" | "down" | "stable";
    nextGoals: string[];
  }> {
    try {
      const response = await api.get(`${this.baseUrl}/insights`, {
        params: { timeframe },
      });
      return response.data;
    } catch (error) {
      console.error("Failed to generate insights:", error);
      throw new Error("Failed to generate productivity insights");
    }
  }

  /**
   * Track goal progress
   */
  async updateGoalProgress(
    goalId: string,
    value: number,
    notes?: string
  ): Promise<GoalProgress> {
    try {
      const response = await api.post(
        `${this.baseUrl}/goals/${goalId}/progress`,
        {
          value,
          notes,
          timestamp: new Date().toISOString(),
        }
      );

      return {
        ...response.data,
        deadline: new Date(response.data.deadline),
      };
    } catch (error) {
      console.error("Failed to update goal progress:", error);
      throw new Error("Failed to update goal progress");
    }
  }

  /**
   * Get all active goals
   */
  async getActiveGoals(): Promise<GoalProgress[]> {
    try {
      const response = await api.get(`${this.baseUrl}/goals`);
      return response.data.map((goal: any) => ({
        ...goal,
        deadline: new Date(goal.deadline),
      }));
    } catch (error) {
      console.error("Failed to get active goals:", error);
      throw new Error("Failed to get active goals");
    }
  }

  /**
   * Create a new productivity goal
   */
  async createGoal(
    goal: Omit<GoalProgress, "id" | "currentValue" | "progress" | "onTrack">
  ): Promise<GoalProgress> {
    try {
      const response = await api.post(`${this.baseUrl}/goals`, {
        ...goal,
        deadline: goal.deadline.toISOString(),
      });

      return {
        ...response.data,
        deadline: new Date(response.data.deadline),
      };
    } catch (error) {
      console.error("Failed to create goal:", error);
      throw new Error("Failed to create productivity goal");
    }
  }

  /**
   * Get time tracking data
   */
  async getTimeTracking(
    startDate?: string,
    endDate?: string
  ): Promise<{
    totalTime: number;
    categoryBreakdown: Array<{
      category: string;
      time: number;
      percentage: number;
    }>;
    dailyBreakdown: Array<{
      date: string;
      productiveTime: number;
      distractedTime: number;
      efficiency: number;
    }>;
    topActivities: Array<{
      activity: string;
      time: number;
      frequency: number;
    }>;
  }> {
    try {
      const params: any = {};
      if (startDate) params.startDate = startDate;
      if (endDate) params.endDate = endDate;

      const response = await api.get(`${this.baseUrl}/time-tracking`, {
        params,
      });
      return response.data;
    } catch (error) {
      console.error("Failed to get time tracking data:", error);
      throw new Error("Failed to get time tracking data");
    }
  }

  /**
   * Generate personalized productivity tips
   */
  async getProductivityTips(): Promise<
    Array<{
      tip: string;
      category: string;
      difficulty: "easy" | "medium" | "hard";
      estimatedImpact: "low" | "medium" | "high";
      personalized: boolean;
      source: string;
    }>
  > {
    try {
      const response = await api.get(`${this.baseUrl}/tips`);
      return response.data;
    } catch (error) {
      console.error("Failed to get productivity tips:", error);
      throw new Error("Failed to get productivity tips");
    }
  }

  /**
   * Export productivity data
   */
  async exportData(
    format: "csv" | "json" | "pdf",
    timeRange: {
      startDate: string;
      endDate: string;
    }
  ): Promise<{
    downloadUrl: string;
    expiresAt: string;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/export`, {
        format,
        timeRange,
      });
      return response.data;
    } catch (error) {
      console.error("Failed to export data:", error);
      throw new Error("Failed to export productivity data");
    }
  }
}

export default new ProductivityAnalyticsService();
