import api from "./api";

export interface TaskDependency {
  id: string;
  task_id: string;
  depends_on_task_id: string;
  dependency_type: "blocks" | "related" | "prerequisite";
  strength: number;
}

export interface OptimizedSchedule {
  date: string;
  time_blocks: Array<{
    start_time: string;
    end_time: string;
    task_id: string;
    task_title: string;
    estimated_duration: number;
    energy_level: "high" | "medium" | "low";
    complexity: "simple" | "moderate" | "complex";
  }>;
  energy_distribution: {
    high_energy_tasks: number;
    medium_energy_tasks: number;
    low_energy_tasks: number;
  };
  completion_probability: number;
}

export interface TaskBatch {
  batch_id: string;
  tasks: Array<{
    id: string;
    title: string;
    estimated_duration: number;
    complexity: string;
    priority: number;
  }>;
  batch_type: "context_switching" | "similar_tasks" | "energy_level";
  total_duration: number;
  recommended_order: string[];
}

export interface OrchestratorInsights {
  productivity_patterns: {
    peak_hours: string[];
    low_energy_periods: string[];
    most_productive_days: string[];
  };
  task_completion_trends: {
    average_completion_rate: number;
    tasks_per_day: number;
    common_delay_reasons: string[];
  };
  recommendations: {
    schedule_optimization: string[];
    workflow_improvements: string[];
    energy_management: string[];
  };
}

class TaskOrchestratorService {
  // Optimize daily schedule
  async optimizeSchedule(
    userId: string,
    date: string,
    options?: {
      startHour?: number;
      endHour?: number;
      maxFocusDuration?: number;
      breakFrequency?: number;
    }
  ): Promise<OptimizedSchedule> {
    try {
      const params = new URLSearchParams({
        user_id: userId,
        date: date,
        start_hour: (options?.startHour || 9).toString(),
        end_hour: (options?.endHour || 17).toString(),
        max_focus_duration: (options?.maxFocusDuration || 90).toString(),
        break_frequency: (options?.breakFrequency || 25).toString(),
      });

      const response = await api.post(
        `/task-orchestrator/optimize-schedule?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to optimize schedule:", error);
      throw error;
    }
  }

  // Get task dependencies
  async getTaskDependencies(userId: string): Promise<TaskDependency[]> {
    try {
      const params = new URLSearchParams({ user_id: userId });
      const response = await api.get(
        `/task-orchestrator/dependencies?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get task dependencies:", error);
      throw error;
    }
  }

  // Get task prioritization
  async getTaskPrioritization(userId: string): Promise<any> {
    try {
      const params = new URLSearchParams({ user_id: userId });
      const response = await api.get(
        `/task-orchestrator/prioritization?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get task prioritization:", error);
      throw error;
    }
  }

  // Get task batching suggestions
  async getBatchingSuggestions(userId: string): Promise<any> {
    try {
      const params = new URLSearchParams({ user_id: userId });
      const response = await api.get(
        `/task-orchestrator/batch-tasks?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get batching suggestions:", error);
      throw error;
    }
  }

  // Predict task completion time
  async predictCompletionTime(userId: string, taskId: string): Promise<any> {
    try {
      const params = new URLSearchParams({ user_id: userId });
      const response = await api.get(
        `/task-orchestrator/predict-completion-time/${taskId}?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to predict completion time:", error);
      throw error;
    }
  }

  // Get orchestrator insights
  async getInsights(userId: string, days: number = 30): Promise<any> {
    try {
      const params = new URLSearchParams({
        user_id: userId,
        days: days.toString(),
      });
      const response = await api.get(
        `/task-orchestrator/optimization-insights?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get orchestrator insights:", error);
      throw error;
    }
  }

  // Apply optimization suggestions
  async applyOptimizations(
    userId: string,
    options: { applyPrioritization?: boolean; applyBatching?: boolean } = {}
  ): Promise<any> {
    try {
      const params = new URLSearchParams({
        user_id: userId,
        apply_prioritization: (options.applyPrioritization ?? true).toString(),
        apply_batching: (options.applyBatching ?? true).toString(),
      });
      const response = await api.post(
        `/task-orchestrator/apply-optimization?${params}`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to apply optimizations:", error);
      throw error;
    }
  }

  // Get optimization settings
  async getOptimizationSettings(): Promise<any> {
    try {
      const response = await api.get(
        "/task-orchestrator/config/optimization-settings"
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get optimization settings:", error);
      throw error;
    }
  }

  // Create or update task dependency
  async updateDependency(
    dependency: Partial<TaskDependency>
  ): Promise<TaskDependency> {
    try {
      const response = await api.post(
        "/task-orchestrator/dependencies",
        dependency
      );
      return response.data;
    } catch (error) {
      console.error("Failed to update dependency:", error);
      throw error;
    }
  }

  // Delete task dependency
  async deleteDependency(dependencyId: string): Promise<void> {
    try {
      await api.delete(`/task-orchestrator/dependencies/${dependencyId}`);
    } catch (error) {
      console.error("Failed to delete dependency:", error);
      throw error;
    }
  }

  // Get schedule for date range
  async getScheduleRange(
    startDate: string,
    endDate: string
  ): Promise<OptimizedSchedule[]> {
    try {
      const response = await api.get("/task-orchestrator/schedule-range", {
        params: { start_date: startDate, end_date: endDate },
      });
      return response.data;
    } catch (error) {
      console.error("Failed to get schedule range:", error);
      throw error;
    }
  }

  // Update task completion
  async updateTaskCompletion(
    taskId: string,
    completed: boolean,
    actualDuration?: number
  ): Promise<void> {
    try {
      await api.post(`/task-orchestrator/tasks/${taskId}/completion`, {
        completed,
        actual_duration: actualDuration,
      });
    } catch (error) {
      console.error("Failed to update task completion:", error);
      throw error;
    }
  }

  // Get energy level recommendations
  async getEnergyRecommendations(): Promise<any> {
    try {
      const response = await api.get(
        "/task-orchestrator/energy-recommendations"
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get energy recommendations:", error);
      throw error;
    }
  }
}

export const taskOrchestratorService = new TaskOrchestratorService();
export default taskOrchestratorService;
