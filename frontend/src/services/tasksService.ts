import api from "./api";
import { Task } from "../types";

export interface CreateTaskRequest {
  title: string;
  description: string;
  priority: "low" | "medium" | "high";
  status: "pending" | "in-progress" | "completed";
  dueDate: string;
}

export interface UpdateTaskRequest extends Partial<CreateTaskRequest> {
  id: string;
}

class TasksService {
  async getTasks(): Promise<Task[]> {
    try {
      const response = await api.get("/api/v1/tasks");
      return response.data;
    } catch (error) {
      console.error("Error fetching tasks:", error);
      throw error;
    }
  }

  async createTask(task: CreateTaskRequest): Promise<Task> {
    try {
      const response = await api.post("/api/v1/tasks", task);
      return response.data;
    } catch (error) {
      console.error("Error creating task:", error);
      throw error;
    }
  }

  async updateTask(task: UpdateTaskRequest): Promise<Task> {
    try {
      const response = await api.put(`/api/v1/tasks/${task.id}`, task);
      return response.data;
    } catch (error) {
      console.error("Error updating task:", error);
      throw error;
    }
  }

  async deleteTask(taskId: string): Promise<void> {
    try {
      await api.delete(`/api/v1/tasks/${taskId}`);
    } catch (error) {
      console.error("Error deleting task:", error);
      throw error;
    }
  }

  async getTaskById(taskId: string): Promise<Task> {
    try {
      const response = await api.get(`/api/v1/tasks/${taskId}`);
      return response.data;
    } catch (error) {
      console.error("Error fetching task:", error);
      throw error;
    }
  }
}

export default new TasksService();
