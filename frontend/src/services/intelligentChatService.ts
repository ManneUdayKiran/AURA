import api from "./api";
import { calendarService, EventExtractionResult } from "./calendarService";

export interface IntelligentChatRequest {
  message: string;
  conversation_id?: string;
  message_type?: "text" | "voice" | "image";
}

export interface IntelligentChatResponse {
  message: string;
  conversation_id?: string;
  metadata?: {
    model: string;
    processing_time: number;
    user_id: string;
    success: boolean;
    provider?: string;
    features_used?: string[];
    task_created?: boolean;
    task_id?: string;
    event_created?: boolean;
    event_id?: string;
  };
}

export interface TaskExtractionResult {
  is_task_request: boolean;
  title?: string;
  description?: string;
  due_date?: string;
  priority?: string;
  tags?: string[];
  needs_clarification: boolean;
  missing_info: string[];
}

class IntelligentChatService {
  /**
   * Send a message to the intelligent AI assistant with task extraction capabilities
   */
  async sendIntelligentMessage(
    request: IntelligentChatRequest
  ): Promise<IntelligentChatResponse> {
    try {
      const response = await api.post("/chat/intelligent", request);
      return response.data;
    } catch (error) {
      console.error("Error sending intelligent message:", error);
      throw error;
    }
  }

  /**
   * Extract task information from a message (for preview/testing)
   */
  async extractTaskInfo(
    message: string,
    conversationId?: string
  ): Promise<TaskExtractionResult> {
    try {
      const response = await api.post("/ai/extract-task", {
        message,
        conversation_id: conversationId,
      });
      return response.data;
    } catch (error) {
      console.error("Error extracting task info:", error);
      // Return fallback result
      return {
        is_task_request: false,
        needs_clarification: false,
        missing_info: [],
      };
    }
  }

  /**
   * Check if a message looks like a task creation request (client-side quick check)
   */
  isLikelyTaskRequest(message: string): boolean {
    const taskIndicators = [
      /create.*task/i,
      /add.*task/i,
      /new task/i,
      /task.*for/i,
      /need to.*do/i,
      /have to.*complete/i,
      /project.*completion/i,
      /reminder.*for/i,
      /schedule.*task/i,
      /plan.*to/i,
      /todo/i,
      /to-do/i,
    ];

    return taskIndicators.some((pattern) => pattern.test(message));
  }

  /**
   * Extract potential task elements from message (client-side preview)
   */
  previewTaskExtraction(message: string): Partial<TaskExtractionResult> {
    const result: Partial<TaskExtractionResult> = {
      is_task_request: this.isLikelyTaskRequest(message),
    };

    if (!result.is_task_request) {
      return result;
    }

    // Try to extract title - enhanced patterns matching backend
    const titlePatterns = [
      /create.*task.*?["']([^"']+)["']/i,
      /task.*?["']([^"']+)["']/i,
      /create.*task.*?for\s+([^.!?]+)/i, // "Create task for X"
      /add.*task.*?for\s+([^.!?]+)/i, // "Add task for X"
      /task.*?for\s+([^.!?]+)/i, // "Task for X"
      /need to ([^.!?]+)/i,
      /have to ([^.!?]+)/i,
    ];

    for (const pattern of titlePatterns) {
      const match = message.match(pattern);
      if (match) {
        let title = match[1].trim();
        // Clean up common words from the end
        title = title.replace(/\s+(due|by|on|with|at).*$/i, "");
        if (title.length > 2 && title.length < 100) {
          result.title = title.replace(/\b\w/g, (l) => l.toUpperCase()); // Title case
          break;
        }
      }
    }

    // Try to extract priority - enhanced to match backend
    const text = message.toLowerCase();
    if (/urgent|asap|critical|emergency/i.test(text)) {
      result.priority = "urgent";
    } else if (/high.*priority|important|high|soon/i.test(text)) {
      result.priority = "high";
    } else if (/low.*priority|low|whenever|eventually/i.test(text)) {
      result.priority = "low";
    } else {
      result.priority = "medium"; // Default like backend
    }

    // Try to extract due date - enhanced patterns
    const datePatterns = [
      /due\s+(?:on\s+|by\s+)?(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})/i,
      /by\s+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})/i,
      /(\d{4}-\d{1,2}-\d{1,2})/i,
      /tomorrow/i,
      /today/i,
      /next week/i,
    ];

    for (const pattern of datePatterns) {
      const match = message.match(pattern);
      if (match) {
        if (pattern.source.includes("tomorrow")) {
          result.due_date = "tomorrow";
        } else if (pattern.source.includes("today")) {
          result.due_date = "today";
        } else if (pattern.source.includes("next week")) {
          result.due_date = "next week";
        } else {
          result.due_date = match[1];
        }
        break;
      }
    }

    return result;
  }

  /**
   * Format task extraction results for display
   */
  formatTaskPreview(extraction: Partial<TaskExtractionResult>): string {
    if (!extraction.is_task_request) {
      return "";
    }

    const parts = [];

    if (extraction.title) {
      parts.push(`📋 Task: ${extraction.title}`);
    }

    if (extraction.priority) {
      const priorityEmoji: Record<string, string> = {
        urgent: "🔴",
        high: "🟡",
        medium: "🟢",
        low: "🔵",
      };
      parts.push(
        `${priorityEmoji[extraction.priority] || "⚪"} Priority: ${
          extraction.priority
        }`
      );
    }

    if (extraction.due_date) {
      parts.push(`📅 Due: ${extraction.due_date}`);
    }

    return parts.length > 0 ? parts.join("\n") : "Task details detected...";
  }

  /**
   * Generate helpful suggestions for task creation
   */
  generateTaskSuggestions(message: string): string[] {
    const suggestions: string[] = [];
    const text = message.toLowerCase();

    if (!this.isLikelyTaskRequest(message)) {
      return suggestions;
    }

    // Suggest missing information
    if (!/due|deadline|by\s+\d|tomorrow|next/i.test(text)) {
      suggestions.push("💡 Consider adding a due date (e.g., 'due by Friday')");
    }

    if (!/urgent|high|low|priority/i.test(text)) {
      suggestions.push("💡 You can specify priority (e.g., 'high priority')");
    }

    if (!/description|details|involves/i.test(text)) {
      suggestions.push("💡 Add more details about what needs to be done");
    }

    return suggestions;
  }

  /**
   * Extract calendar event information from a message (for preview/testing)
   */
  async extractEventInfo(
    message: string,
    conversationId?: string
  ): Promise<EventExtractionResult> {
    try {
      const response = await calendarService.extractEventFromText({
        text: message,
        conversation_id: conversationId,
      });
      return response;
    } catch (error) {
      console.error("Error extracting event info:", error);
      // Return fallback result
      return {
        is_calendar_request: false,
        confidence_score: 0,
        extracted_entities: {},
      };
    }
  }

  /**
   * Check if a message looks like a calendar/event request (client-side quick check)
   */
  isLikelyCalendarRequest(message: string): boolean {
    return calendarService.isCalendarRequest(message);
  }

  /**
   * Extract potential calendar event elements from message (client-side preview)
   */
  previewEventExtraction(message: string): Partial<EventExtractionResult> {
    const result: Partial<EventExtractionResult> = {
      is_calendar_request: this.isLikelyCalendarRequest(message),
      confidence_score: 0,
      extracted_entities: {},
    };

    if (!result.is_calendar_request) {
      return result;
    }

    const text = message.toLowerCase();

    // Try to extract event title
    const titlePatterns = [
      /birthday.*reminder.*for\s+([^.!?]+)/i,
      /birthday.*for\s+([^.!?]+)/i,
      /remind.*me.*about\s+([^.!?]+)/i,
      /schedule.*([^.!?]+)/i,
      /meeting.*with\s+([^.!?]+)/i,
      /appointment.*for\s+([^.!?]+)/i,
    ];

    for (const pattern of titlePatterns) {
      const match = message.match(pattern);
      if (match) {
        result.title = match[1].trim();
        break;
      }
    }

    // Determine event type
    if (/birthday/i.test(text)) {
      result.event_type = "birthday";
    } else if (/meeting/i.test(text)) {
      result.event_type = "meeting";
    } else if (/appointment/i.test(text)) {
      result.event_type = "appointment";
    } else if (/reminder/i.test(text)) {
      result.event_type = "reminder";
    } else {
      result.event_type = "event";
    }

    // Try to extract date
    const datePatterns = [
      /on\s+(\d{1,2}\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4})/i,
      /(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})/i,
      /(\d{4}-\d{1,2}-\d{1,2})/i,
      /tomorrow/i,
      /next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)/i,
    ];

    for (const pattern of datePatterns) {
      const match = message.match(pattern);
      if (match) {
        result.start_date = match[1] || match[0];
        break;
      }
    }

    // Extract person name for birthdays
    if (result.event_type === "birthday") {
      const namePatterns = [
        /birthday.*for\s+([^.!?\s]+)/i,
        /([^.!?\s]+)'s birthday/i,
      ];

      for (const pattern of namePatterns) {
        const match = message.match(pattern);
        if (match) {
          result.person_name = match[1].trim();
          break;
        }
      }
    }

    // Set confidence score based on completeness
    let confidence = 0.3; // Base confidence for being detected as calendar request
    if (result.title) confidence += 0.2;
    if (result.start_date) confidence += 0.3;
    if (result.event_type) confidence += 0.2;

    result.confidence_score = Math.min(confidence, 1.0);

    return result;
  }

  /**
   * Format event extraction results for display
   */
  formatEventPreview(extraction: Partial<EventExtractionResult>): string {
    if (!extraction.is_calendar_request) {
      return "";
    }

    const parts = [];

    if (extraction.title) {
      parts.push(`📅 Event: ${extraction.title}`);
    }

    if (extraction.event_type) {
      const eventEmojis: Record<string, string> = {
        birthday: "🎂",
        meeting: "👥",
        appointment: "📋",
        reminder: "⏰",
        event: "📅",
      };
      parts.push(
        `${eventEmojis[extraction.event_type] || "📅"} Type: ${
          extraction.event_type
        }`
      );
    }

    if (extraction.start_date) {
      parts.push(`🗓️ Date: ${extraction.start_date}`);
    }

    if (extraction.person_name) {
      parts.push(`👤 For: ${extraction.person_name}`);
    }

    return parts.length > 0 ? parts.join("\n") : "Calendar event detected...";
  }

  /**
   * Generate helpful suggestions for calendar event creation
   */
  generateCalendarSuggestions(message: string): string[] {
    const suggestions: string[] = [];
    const text = message.toLowerCase();

    if (!this.isLikelyCalendarRequest(message)) {
      return suggestions;
    }

    // Suggest missing information
    if (
      !/\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}-\d{1,2}-\d{1,2}|tomorrow|next|january|february|march|april|may|june|july|august|september|october|november|december/i.test(
        text
      )
    ) {
      suggestions.push(
        "💡 Consider specifying a date (e.g., 'on October 8, 2025')"
      );
    }

    if (/birthday/i.test(text) && !/for\s+\w+|'s\s+birthday/i.test(text)) {
      suggestions.push("💡 Specify whose birthday (e.g., 'John's birthday')");
    }

    if (!/time|am|pm|\d{1,2}:\d{2}/i.test(text)) {
      suggestions.push("💡 Add a time if needed (e.g., 'at 3:00 PM')");
    }

    return suggestions;
  }

  /**
   * Determine the primary intent of a message (task vs calendar vs general)
   */
  determinePrimaryIntent(message: string): "task" | "calendar" | "general" {
    const isTask = this.isLikelyTaskRequest(message);
    const isCalendar = this.isLikelyCalendarRequest(message);

    if (isTask && isCalendar) {
      // If both are detected, prioritize based on stronger indicators
      const taskScore = this.calculateTaskScore(message);
      const calendarScore = this.calculateCalendarScore(message);
      return taskScore >= calendarScore ? "task" : "calendar";
    }

    if (isTask) return "task";
    if (isCalendar) return "calendar";
    return "general";
  }

  private calculateTaskScore(message: string): number {
    const taskWeights = {
      "create task": 3,
      "add task": 3,
      "new task": 3,
      todo: 2,
      "to-do": 2,
      "need to": 1,
      "have to": 1,
      complete: 1,
      project: 1,
    };

    let score = 0;
    const text = message.toLowerCase();

    for (const [phrase, weight] of Object.entries(taskWeights)) {
      if (text.includes(phrase)) {
        score += weight;
      }
    }

    return score;
  }

  private calculateCalendarScore(message: string): number {
    const calendarWeights = {
      birthday: 3,
      reminder: 2,
      meeting: 2,
      appointment: 2,
      schedule: 2,
      calendar: 3,
      "remind me": 2,
      "on october": 2,
      "on january": 2,
      tomorrow: 1,
      "next week": 1,
    };

    let score = 0;
    const text = message.toLowerCase();

    for (const [phrase, weight] of Object.entries(calendarWeights)) {
      if (text.includes(phrase)) {
        score += weight;
      }
    }

    return score;
  }
}

export default new IntelligentChatService();
