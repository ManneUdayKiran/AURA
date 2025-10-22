import { taskService, type Task } from "./taskService";
import type { SuggestedAction } from "./multiModalService";

// Enhanced task creation with multi-modal context
export interface MultiModalTaskData {
  title: string;
  description?: string;
  priority: "low" | "medium" | "high";
  dueDate?: string;
  category?: string;
  source: "multimodal" | "voice" | "image" | "manual";
  extractedFrom?: string; // Original text/context
  confidence?: number;
  tags?: string[];
  reminders?: {
    time: string;
    message: string;
  }[];
}

export interface AutoCreationResult {
  success: boolean;
  created: Task[];
  failed: Array<{
    data: any;
    error: string;
  }>;
  summary: string;
}

export class TaskAutoCreationService {
  // Create tasks from suggested actions
  static async createTasksFromActions(
    actions: SuggestedAction[]
  ): Promise<AutoCreationResult> {
    const created: Task[] = [];
    const failed: Array<{ data: any; error: string }> = [];

    for (const action of actions) {
      try {
        switch (action.type) {
          case "create_task":
            const task = await this.createSingleTask(action.data);
            if (task) created.push(task);
            break;

          case "create_event":
            // Convert event to task if needed
            const eventTask = await this.convertEventToTask(action.data);
            if (eventTask) created.push(eventTask);
            break;

          case "set_reminder":
            const reminderTask = await this.convertReminderToTask(action.data);
            if (reminderTask) created.push(reminderTask);
            break;

          default:
            // Handle other action types as generic tasks
            const genericTask = await this.createGenericTask(action);
            if (genericTask) created.push(genericTask);
            break;
        }
      } catch (error) {
        failed.push({
          data: action.data,
          error: error instanceof Error ? error.message : "Unknown error",
        });
      }
    }

    return {
      success: failed.length === 0,
      created,
      failed,
      summary: this.generateSummary(created, failed),
    };
  }

  // Create a single task
  private static async createSingleTask(
    taskData: MultiModalTaskData
  ): Promise<Task | null> {
    try {
      const task: Partial<Task> = {
        title: taskData.title || "Untitled Task",
        description: taskData.description || "",
        priority: taskData.priority || "medium",
        status: "pending",
        dueDate: taskData.dueDate || this.getDefaultDueDate(),
      };

      const createdTask = await taskService.createTask(task);

      // Add multimodal metadata
      this.addMultiModalMetadata(createdTask, taskData);

      return createdTask;
    } catch (error) {
      console.error("Failed to create task:", error);
      return null;
    }
  }

  // Convert event data to task
  private static async convertEventToTask(
    eventData: any
  ): Promise<Task | null> {
    try {
      const task: Partial<Task> = {
        title: eventData.title || "Event Task",
        description: `Event: ${eventData.description || ""}\nDate: ${
          eventData.date || ""
        }\nTime: ${eventData.time || ""}${
          eventData.attendees
            ? `\nAttendees: ${eventData.attendees.join(", ")}`
            : ""
        }`,
        priority: "medium",
        status: "pending",
        dueDate: eventData.date || this.getDefaultDueDate(),
      };

      return await taskService.createTask(task);
    } catch (error) {
      console.error("Failed to create event task:", error);
      return null;
    }
  }

  // Convert reminder data to task
  private static async convertReminderToTask(
    reminderData: any
  ): Promise<Task | null> {
    try {
      const task: Partial<Task> = {
        title: reminderData.title || "Reminder",
        description: `Reminder: ${
          reminderData.message || reminderData.description || ""
        }`,
        priority: reminderData.priority || "low",
        status: "pending",
        dueDate:
          reminderData.reminderDate ||
          reminderData.date ||
          this.getDefaultDueDate(),
      };

      return await taskService.createTask(task);
    } catch (error) {
      console.error("Failed to create reminder task:", error);
      return null;
    }
  }

  // Create generic task from any action
  private static async createGenericTask(
    action: SuggestedAction
  ): Promise<Task | null> {
    try {
      const task: Partial<Task> = {
        title: action.title || "Generated Task",
        description: action.description || "",
        priority: this.determinePriority(action),
        status: "pending",
        dueDate: this.getDefaultDueDate(),
      };

      return await taskService.createTask(task);
    } catch (error) {
      console.error("Failed to create generic task:", error);
      return null;
    }
  }

  // Smart task parsing from text
  static parseTasksFromText(
    text: string,
    source: string = "manual"
  ): MultiModalTaskData[] {
    const tasks: MultiModalTaskData[] = [];

    // Common task patterns
    const taskPatterns = [
      // "Complete assignment by Friday"
      /(?:complete|finish|do|submit|prepare)\s+([^.!?\n]+?)(?:\s+by\s+(\w+(?:\s+\d{1,2})?(?:\s+\w+)?))?\s*[.!?\n]/gi,

      // "Assignment due March 15"
      /([^.!?\n]*?assignment[^.!?\n]*?)(?:\s+due\s+([^.!?\n]+?))?[.!?\n]/gi,

      // "Meeting with John tomorrow at 2pm"
      /(meeting\s+with\s+[^.!?\n]+?)(?:\s+(tomorrow|today|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d{1,2}\/\d{1,2}))?(?:\s+at\s+([^.!?\n]+?))?[.!?\n]/gi,

      // "Call Dr. Smith"
      /(call\s+[^.!?\n]+?)[.!?\n]/gi,

      // "Email team about project"
      /(email\s+[^.!?\n]+?)[.!?\n]/gi,

      // "Review documents"
      /(review\s+[^.!?\n]+?)[.!?\n]/gi,
    ];

    taskPatterns.forEach((pattern) => {
      let match;
      while ((match = pattern.exec(text)) !== null) {
        const fullMatch = match[1]?.trim();
        const dueDate = match[2]?.trim();

        if (fullMatch && fullMatch.length > 3) {
          tasks.push({
            title: this.cleanTaskTitle(fullMatch),
            description: `Extracted from ${source}: "${match[0].trim()}"`,
            priority: this.determinePriorityFromText(fullMatch),
            dueDate: this.parseDateString(dueDate),
            source: "multimodal",
            extractedFrom: match[0].trim(),
            confidence: 0.8,
            tags: this.extractTags(fullMatch),
          });
        }
      }
    });

    return tasks;
  }

  // Smart event parsing from text
  static parseEventsFromText(text: string): Array<{
    type: "create_event" | "schedule_meeting";
    title: string;
    data: any;
  }> {
    const events: Array<{
      type: "create_event" | "schedule_meeting";
      title: string;
      data: any;
    }> = [];

    // Meeting patterns
    const meetingPattern =
      /meeting\s+(?:with\s+([^,\n]+?))?(?:\s+on\s+([^,\n]+?))?(?:\s+at\s+([^,\n]+?))?(?:\s+about\s+([^.\n]+?))?[.\n]/gi;

    let match;
    while ((match = meetingPattern.exec(text)) !== null) {
      const attendees =
        match[1]?.split(/\s+and\s+|\s*,\s*/).filter(Boolean) || [];
      const date = match[2];
      const time = match[3];
      const topic = match[4];

      events.push({
        type: "schedule_meeting",
        title: `Schedule Meeting${topic ? ` - ${topic}` : ""}`,
        data: {
          title: `Meeting${topic ? ` - ${topic}` : ""}`,
          date: this.parseDateString(date),
          time: time || "09:00",
          attendees,
          description: match[0].trim(),
        },
      });
    }

    return events;
  }

  // Helper methods
  private static addMultiModalMetadata(
    task: Task,
    taskData: MultiModalTaskData
  ) {
    // In a real implementation, you might store this in a metadata field
    // For now, we'll add it to the description
    if (taskData.extractedFrom) {
      task.description += `\n\n[Auto-generated from: ${taskData.extractedFrom}]`;
    }
    if (taskData.confidence) {
      task.description += `\n[Confidence: ${Math.round(
        taskData.confidence * 100
      )}%]`;
    }
  }

  private static cleanTaskTitle(title: string): string {
    return title
      .replace(/^(complete|finish|do|submit|prepare|call|email|review)\s+/i, "")
      .replace(/\s+by\s+\w+.*$/i, "")
      .trim()
      .replace(/^[a-z]/, (c) => c.toUpperCase());
  }

  private static determinePriority(
    action: SuggestedAction
  ): "low" | "medium" | "high" {
    if (action.confidence > 0.8) return "high";
    if (action.confidence > 0.6) return "medium";
    return "low";
  }

  private static determinePriorityFromText(
    text: string
  ): "low" | "medium" | "high" {
    const urgentWords = [
      "urgent",
      "asap",
      "immediately",
      "critical",
      "emergency",
    ];
    const highWords = [
      "important",
      "deadline",
      "due",
      "exam",
      "assignment",
      "meeting",
    ];

    const lowerText = text.toLowerCase();

    if (urgentWords.some((word) => lowerText.includes(word))) return "high";
    if (highWords.some((word) => lowerText.includes(word))) return "medium";
    return "low";
  }

  private static parseDateString(dateStr?: string): string {
    if (!dateStr) return this.getDefaultDueDate();

    const today = new Date();
    const lowerDate = dateStr.toLowerCase();

    // Handle relative dates
    if (lowerDate.includes("today")) {
      return today.toISOString().split("T")[0];
    }

    if (lowerDate.includes("tomorrow")) {
      const tomorrow = new Date(today);
      tomorrow.setDate(tomorrow.getDate() + 1);
      return tomorrow.toISOString().split("T")[0];
    }

    // Handle day names
    const dayNames = [
      "sunday",
      "monday",
      "tuesday",
      "wednesday",
      "thursday",
      "friday",
      "saturday",
    ];
    const dayIndex = dayNames.findIndex((day) => lowerDate.includes(day));

    if (dayIndex !== -1) {
      const targetDate = new Date(today);
      const currentDay = targetDate.getDay();
      const daysUntilTarget = (dayIndex - currentDay + 7) % 7 || 7;
      targetDate.setDate(targetDate.getDate() + daysUntilTarget);
      return targetDate.toISOString().split("T")[0];
    }

    // Try to parse as regular date
    try {
      const parsed = new Date(dateStr);
      if (!isNaN(parsed.getTime())) {
        return parsed.toISOString().split("T")[0];
      }
    } catch (error) {
      // Ignore parsing errors
    }

    return this.getDefaultDueDate();
  }

  private static extractTags(text: string): string[] {
    const tags: string[] = [];
    const lowerText = text.toLowerCase();

    // Category tags
    if (lowerText.includes("assignment") || lowerText.includes("homework"))
      tags.push("assignment");
    if (lowerText.includes("meeting") || lowerText.includes("call"))
      tags.push("meeting");
    if (lowerText.includes("email") || lowerText.includes("message"))
      tags.push("communication");
    if (lowerText.includes("review") || lowerText.includes("check"))
      tags.push("review");
    if (lowerText.includes("project")) tags.push("project");
    if (lowerText.includes("exam") || lowerText.includes("test"))
      tags.push("exam");

    // Auto-generated tag
    tags.push("auto-generated");

    return tags;
  }

  private static getDefaultDueDate(): string {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    return tomorrow.toISOString().split("T")[0];
  }

  private static generateSummary(
    created: Task[],
    failed: Array<{ data: any; error: string }>
  ): string {
    let summary = "";

    if (created.length > 0) {
      summary += `✅ Successfully created ${created.length} task${
        created.length === 1 ? "" : "s"
      }:\n`;
      created.forEach((task, index) => {
        summary += `${index + 1}. ${task.title}\n`;
      });
    }

    if (failed.length > 0) {
      summary += `\n❌ Failed to create ${failed.length} task${
        failed.length === 1 ? "" : "s"
      }:\n`;
      failed.forEach((failure, index) => {
        summary += `${index + 1}. ${failure.error}\n`;
      });
    }

    if (created.length === 0 && failed.length === 0) {
      summary = "No tasks were created.";
    }

    return summary;
  }

  // Batch task creation with progress
  static async createTasksBatch(
    taskDataList: MultiModalTaskData[],
    onProgress?: (progress: number, current: string) => void
  ): Promise<AutoCreationResult> {
    const created: Task[] = [];
    const failed: Array<{ data: any; error: string }> = [];

    for (let i = 0; i < taskDataList.length; i++) {
      const taskData = taskDataList[i];

      onProgress?.(((i + 1) / taskDataList.length) * 100, taskData.title);

      try {
        const task = await this.createSingleTask(taskData);
        if (task) {
          created.push(task);
        } else {
          failed.push({
            data: taskData,
            error: "Task creation returned null",
          });
        }
      } catch (error) {
        failed.push({
          data: taskData,
          error: error instanceof Error ? error.message : "Unknown error",
        });
      }

      // Small delay to prevent overwhelming the API
      await new Promise((resolve) => setTimeout(resolve, 100));
    }

    return {
      success: failed.length === 0,
      created,
      failed,
      summary: this.generateSummary(created, failed),
    };
  }
}

export default TaskAutoCreationService;
