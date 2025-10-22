import api from "./api";

export interface Task {
  id: string;
  title: string;
  description?: string;
  status: "pending" | "in_progress" | "completed" | "cancelled";
  priority: "low" | "medium" | "high" | "urgent";
  due_date?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  tags: string[];
  time_tracking?: {
    total_time: number;
    sessions: Array<{
      start_time: string;
      end_time?: string;
      duration?: number;
    }>;
  };
  ai_generated: boolean;
  source: "user" | "ai_suggestion" | "recurring";
}

export interface CreateTaskRequest {
  title: string;
  description?: string;
  priority: string;
  due_date?: string;
  tags?: string[];
}

export interface TaskSuggestionRequest {
  user_context: string;
  preferences: {
    focus_areas: string[];
    time_availability: string;
    difficulty_level: string;
  };
  num_suggestions?: number;
  priority_preference?: string;
  time_available?: number;
}

export interface TaskSuggestion {
  title: string;
  description: string;
  priority: string;
  estimated_duration: number;
  tags: string[];
  reasoning: string;
}

export interface TaskSuggestionResponse {
  suggestions: TaskSuggestion[];
  context_analysis: {
    current_focus: string;
    recommended_areas: string[];
    productivity_insights: string[];
  };
}

export interface TaskTrackingAction {
  action: "start" | "pause" | "resume" | "stop";
}

export interface TaskStatistics {
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
  in_progress_tasks: number;
  completion_rate: number;
  average_completion_time: number;
  productivity_score: number;
}

export interface TaskAnalytics {
  patterns: {
    most_productive_hours: string[];
    common_task_types: string[];
    completion_trends: Record<string, number>;
  };
  recommendations: string[];
  productivity_score: number;
}

class TaskService {
  async getTasks(): Promise<Task[]> {
    try {
      const response = await api.get("/tasks/");
      return response.data;
    } catch (error) {
      console.warn("Backend not available, using empty task list");
      return [];
    }
  }

  async getTask(taskId: string): Promise<Task> {
    const response = await api.get(`/tasks/${taskId}`);
    return response.data;
  }

  async createTask(task: CreateTaskRequest): Promise<Task> {
    try {
      const response = await api.post("/tasks/", task);
      return response.data;
    } catch (error) {
      console.warn("Backend not available, task creation failed");
      // Return a mock created task
      return {
        id: Date.now().toString(),
        title: task.title,
        description: task.description || "",
        status: "pending",
        priority: task.priority as any,
        due_date: task.due_date || "",
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        tags: task.tags || [],
        ai_generated: false,
        source: "user",
      };
    }
  }

  async updateTask(taskId: string, updates: Partial<Task>): Promise<Task> {
    const response = await api.put(`/tasks/${taskId}`, updates);
    return response.data;
  }

  async deleteTask(taskId: string): Promise<{ message: string }> {
    const response = await api.delete(`/tasks/${taskId}`);
    return response.data;
  }

  async getTaskSuggestions(
    request: TaskSuggestionRequest
  ): Promise<TaskSuggestionResponse> {
    const response = await api.post("/tasks/suggest", request);
    return response.data;
  }

  async createTaskFromSuggestion(suggestion: TaskSuggestion): Promise<Task> {
    const response = await api.post(
      "/tasks/create-from-suggestion",
      suggestion
    );
    return response.data;
  }

  async trackTask(
    taskId: string,
    action: string
  ): Promise<{ message: string }> {
    const response = await api.post(`/tasks/${taskId}/track`, { action });
    return response.data;
  }

  async getActiveTasks(): Promise<Task[]> {
    const response = await api.get("/tasks/active");
    return response.data;
  }

  async getTasksByStatus(status: string): Promise<Task[]> {
    const response = await api.get(`/tasks/status/${status}`);
    return response.data;
  }

  async getTasksByPriority(priority: string): Promise<Task[]> {
    const response = await api.get(`/tasks/priority/${priority}`);
    return response.data;
  }

  async getOverdueTasks(): Promise<Task[]> {
    const response = await api.get("/tasks/?overdue=true");
    return response.data;
  }

  async getUpcomingTasks(days: number = 7): Promise<Task[]> {
    const response = await api.get(`/tasks/?upcoming_days=${days}`);
    return response.data;
  }

  async getTaskStatistics(): Promise<TaskStatistics> {
    try {
      const response = await api.get("/tasks/statistics");
      return response.data;
    } catch (error) {
      console.warn(
        "Backend not available, using mock data for task statistics"
      );
      // Provide fallback mock data when backend is not available
      return {
        total_tasks: 15,
        completed_tasks: 12,
        pending_tasks: 3,
        in_progress_tasks: 0,
        completion_rate: 80,
        average_completion_time: 2.5,
        productivity_score: 75,
      };
    }
  }

  async getTaskAnalytics(): Promise<TaskAnalytics> {
    try {
      const response = await api.get("/tasks/analytics/patterns");
      return response.data;
    } catch (error) {
      console.warn("Backend not available, using mock data for task analytics");
      // Provide fallback mock data when backend is not available
      return {
        patterns: {
          most_productive_hours: ["09:00", "10:00", "14:00"],
          common_task_types: ["Development", "Meetings", "Research"],
          completion_trends: {
            "2024-10-14": 5,
            "2024-10-13": 3,
            "2024-10-12": 7,
            "2024-10-11": 2,
            "2024-10-10": 4,
            "2024-10-09": 6,
            "2024-10-08": 3,
          },
        },
        recommendations: [
          "Your most productive hours are 9-11 AM",
          "Development tasks have the highest completion rate",
          "Consider breaking down larger research tasks",
          "Afternoon productivity could be improved",
          "Schedule important tasks during your peak hours (9-11 AM)",
          "Take breaks between intensive research sessions",
          "Use time blocking for better focus",
          "Set realistic daily task limits",
        ],
        productivity_score: 75,
      };
    }
  }

  async sendTaskReminder(taskId: string): Promise<{ message: string }> {
    const response = await api.post(`/tasks/${taskId}/remind`);
    return response.data;
  }

  async sendDailySummary(): Promise<{ message: string }> {
    const response = await api.post("/tasks/notifications/daily-summary");
    return response.data;
  }

  // Utility methods
  formatDuration(seconds: number): string {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
      return `${hours}h ${minutes}m`;
    } else if (minutes > 0) {
      return `${minutes}m ${secs}s`;
    } else {
      return `${secs}s`;
    }
  }

  getPriorityColor(priority: string): string {
    switch (priority) {
      case "urgent":
        return "#ff4d4f";
      case "high":
        return "#fa8c16";
      case "medium":
        return "#1890ff";
      case "low":
        return "#52c41a";
      default:
        return "#d9d9d9";
    }
  }

  getStatusColor(status: string): string {
    switch (status) {
      case "pending":
        return "#fa8c16";
      case "in_progress":
        return "#1890ff";
      case "completed":
        return "#52c41a";
      case "cancelled":
        return "#ff4d4f";
      default:
        return "#d9d9d9";
    }
  }

  isOverdue(task: Task): boolean {
    if (!task.due_date || task.status === "completed") {
      return false;
    }
    return new Date(task.due_date) < new Date();
  }

  getDaysUntilDue(task: Task): number | null {
    if (!task.due_date) return null;
    const dueDate = new Date(task.due_date);
    const today = new Date();
    const diffTime = dueDate.getTime() - today.getTime();
    return Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  }

  calculateCompletionRate(tasks: Task[]): number {
    if (tasks.length === 0) return 0;
    const completed = tasks.filter((t) => t.status === "completed").length;
    return Math.round((completed / tasks.length) * 100);
  }

  getTasksGroupedByStatus(tasks: Task[]): Record<string, Task[]> {
    return tasks.reduce((groups, task) => {
      const status = task.status;
      if (!groups[status]) {
        groups[status] = [];
      }
      groups[status].push(task);
      return groups;
    }, {} as Record<string, Task[]>);
  }

  getTasksGroupedByPriority(tasks: Task[]): Record<string, Task[]> {
    return tasks.reduce((groups, task) => {
      const priority = task.priority;
      if (!groups[priority]) {
        groups[priority] = [];
      }
      groups[priority].push(task);
      return groups;
    }, {} as Record<string, Task[]>);
  }

  sortTasksByDueDate(tasks: Task[]): Task[] {
    return [...tasks].sort((a, b) => {
      if (!a.due_date && !b.due_date) return 0;
      if (!a.due_date) return 1;
      if (!b.due_date) return -1;
      return new Date(a.due_date).getTime() - new Date(b.due_date).getTime();
    });
  }

  sortTasksByPriority(tasks: Task[]): Task[] {
    const priorityOrder = { urgent: 4, high: 3, medium: 2, low: 1 };
    return [...tasks].sort((a, b) => {
      return (
        priorityOrder[b.priority as keyof typeof priorityOrder] -
        priorityOrder[a.priority as keyof typeof priorityOrder]
      );
    });
  }

  filterTasksByDateRange(
    tasks: Task[],
    startDate: Date,
    endDate: Date
  ): Task[] {
    return tasks.filter((task) => {
      const taskDate = new Date(task.created_at);
      return taskDate >= startDate && taskDate <= endDate;
    });
  }

  searchTasks(tasks: Task[], query: string): Task[] {
    const lowerQuery = query.toLowerCase();
    return tasks.filter(
      (task) =>
        task.title.toLowerCase().includes(lowerQuery) ||
        (task.description &&
          task.description.toLowerCase().includes(lowerQuery)) ||
        task.tags.some((tag) => tag.toLowerCase().includes(lowerQuery))
    );
  }

  getProductivityMetrics(tasks: Task[]): {
    totalTasks: number;
    completedTasks: number;
    completionRate: number;
    averageCompletionTime: number;
    totalTimeSpent: number;
    tasksPerDay: number;
  } {
    const completed = tasks.filter((t) => t.status === "completed");
    const totalTimeSpent = tasks.reduce(
      (sum, task) => sum + (task.time_tracking?.total_time || 0),
      0
    );

    const completionTimes = completed
      .filter((t) => t.completed_at && t.created_at)
      .map((t) => {
        const created = new Date(t.created_at).getTime();
        const completed = new Date(t.completed_at!).getTime();
        return (completed - created) / (1000 * 60 * 60); // hours
      });

    const averageCompletionTime =
      completionTimes.length > 0
        ? completionTimes.reduce((sum, time) => sum + time, 0) /
          completionTimes.length
        : 0;

    // Calculate tasks per day based on date range
    const dates = tasks.map((t) => new Date(t.created_at));
    const minDate = new Date(Math.min(...dates.map((d) => d.getTime())));
    const maxDate = new Date(Math.max(...dates.map((d) => d.getTime())));
    const daysDiff = Math.max(
      1,
      Math.ceil((maxDate.getTime() - minDate.getTime()) / (1000 * 60 * 60 * 24))
    );
    const tasksPerDay = tasks.length / daysDiff;

    return {
      totalTasks: tasks.length,
      completedTasks: completed.length,
      completionRate: this.calculateCompletionRate(tasks),
      averageCompletionTime,
      totalTimeSpent,
      tasksPerDay,
    };
  }
}

export const taskService = new TaskService();
export default TaskService;
