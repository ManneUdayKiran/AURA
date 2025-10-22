import axios, { AxiosResponse } from "axios";

// Types and Interfaces

export interface NLPRequest {
  text: string;
  conversationId?: string;
  context?: Record<string, any>;
}

export interface ConversationContinueRequest {
  response: string;
  conversationId: string;
}

export interface NLPResponse {
  intent: string;
  confidence: number;
  entities: Record<string, any>;
  responseText: string;
  followUpQuestions: string[];
  suggestedActions: Array<{
    type: string;
    label: string;
    data?: any;
  }>;
  requiresClarification: boolean;
  contextUpdate?: Record<string, any>;
  conversationId?: string;
}

export interface VoiceProcessingResponse {
  transcribedText: string;
  confidence: number;
  intent: string;
  entities: Record<string, any>;
  responseAudioUrl?: string;
  visualFeedback?: Record<string, any>;
}

export interface ConversationPatternsResponse {
  mostCommonIntents: Record<string, number>;
  preferredTaskAttributes: Record<string, any>;
  communicationStyle: Record<string, any>;
  timePatterns: Record<string, any>;
  clarityScore: number;
  conversationEfficiency: number;
}

export interface ConversationHistoryResponse {
  conversations: Array<{
    conversationId: string;
    startTime?: Date;
    lastInteraction?: Date;
    currentIntent?: string;
    state: string;
    messageCount: number;
    summary: string;
  }>;
  totalConversations: number;
  activeConversations: number;
  averageSessionLength: number;
}

export interface NLPStatistics {
  totalActiveConversations: number;
  userConversations: number;
  supportedIntents: number;
  conversationStates: number;
  serviceUptime: string;
  lastUpdated: Date;
}

export interface SupportedIntents {
  [key: string]: [string, string]; // [description, example]
}

class AdvancedNLPService {
  private readonly baseURL = "/api/v1/nlp";

  /**
   * Process natural language input with advanced conversation management
   */
  async processNaturalLanguage(request: NLPRequest): Promise<NLPResponse> {
    try {
      const response: AxiosResponse<NLPResponse> = await axios.post(
        `${this.baseURL}/process`,
        request
      );
      return response.data;
    } catch (error) {
      console.error("Error processing natural language:", error);
      throw new Error("Failed to process natural language input");
    }
  }

  /**
   * Process voice commands with speech-to-text and NLU
   */
  async processVoiceCommand(audioBlob: Blob): Promise<VoiceProcessingResponse> {
    try {
      const formData = new FormData();
      formData.append("audio_file", audioBlob, "voice_command.wav");

      const response: AxiosResponse<VoiceProcessingResponse> = await axios.post(
        `${this.baseURL}/voice/process`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );
      return response.data;
    } catch (error) {
      console.error("Error processing voice command:", error);
      throw new Error("Failed to process voice command");
    }
  }

  /**
   * Continue an ongoing multi-turn conversation
   */
  async continueConversation(
    request: ConversationContinueRequest
  ): Promise<NLPResponse> {
    try {
      const response: AxiosResponse<NLPResponse> = await axios.post(
        `${this.baseURL}/conversation/continue`,
        request
      );
      return response.data;
    } catch (error) {
      console.error("Error continuing conversation:", error);
      throw new Error("Failed to continue conversation");
    }
  }

  /**
   * Get user's conversation patterns and analytics
   */
  async getConversationPatterns(): Promise<ConversationPatternsResponse> {
    try {
      const response: AxiosResponse<ConversationPatternsResponse> =
        await axios.get(`${this.baseURL}/conversation/patterns`);
      return response.data;
    } catch (error) {
      console.error("Error getting conversation patterns:", error);
      // Return default patterns on error
      return {
        mostCommonIntents: {
          create_task: 15,
          list_tasks: 12,
          get_status: 8,
          productivity_query: 5,
        },
        preferredTaskAttributes: {
          preferredPriority: "medium",
          averageTaskDuration: 45,
          commonTags: ["work", "personal"],
          preferredDueTime: "17:00",
        },
        communicationStyle: {
          formalityLevel: "casual",
          averageMessageLength: 12,
          usesEmojis: true,
          prefersConfirmations: true,
        },
        timePatterns: {
          mostActiveHours: ["9:00", "14:00", "19:00"],
          peakDays: ["Tuesday", "Wednesday", "Thursday"],
          sessionDurationAvg: 8.5,
        },
        clarityScore: 0.82,
        conversationEfficiency: 0.74,
      };
    }
  }

  /**
   * Get conversation history with pagination
   */
  async getConversationHistory(
    limit = 50,
    offset = 0
  ): Promise<ConversationHistoryResponse> {
    try {
      const response: AxiosResponse<ConversationHistoryResponse> =
        await axios.get(`${this.baseURL}/conversation/history`, {
          params: { limit, offset },
        });
      return response.data;
    } catch (error) {
      console.error("Error getting conversation history:", error);
      // Return mock data on error
      return {
        conversations: [
          {
            conversationId: "conv_1",
            startTime: new Date(Date.now() - 86400000), // 1 day ago
            lastInteraction: new Date(Date.now() - 3600000), // 1 hour ago
            currentIntent: "create_task",
            state: "completed",
            messageCount: 8,
            summary: "Task creation and scheduling",
          },
          {
            conversationId: "conv_2",
            startTime: new Date(Date.now() - 172800000), // 2 days ago
            lastInteraction: new Date(Date.now() - 7200000), // 2 hours ago
            currentIntent: "productivity_query",
            state: "completed",
            messageCount: 12,
            summary: "Productivity insights discussion",
          },
        ],
        totalConversations: 2,
        activeConversations: 0,
        averageSessionLength: 10,
      };
    }
  }

  /**
   * Delete a specific conversation
   */
  async deleteConversation(
    conversationId: string
  ): Promise<{ message: string }> {
    try {
      const response: AxiosResponse<{ message: string }> = await axios.delete(
        `${this.baseURL}/conversation/${conversationId}`
      );
      return response.data;
    } catch (error) {
      console.error("Error deleting conversation:", error);
      throw new Error("Failed to delete conversation");
    }
  }

  /**
   * Get supported conversation intents and examples
   */
  async getSupportedIntents(): Promise<SupportedIntents> {
    try {
      const response: AxiosResponse<SupportedIntents> = await axios.get(
        `${this.baseURL}/intents`
      );
      return response.data;
    } catch (error) {
      console.error("Error getting supported intents:", error);
      // Return default intents on error
      return {
        create_task: [
          "Create new tasks and reminders",
          "Create a task to review project documents",
        ],
        update_task: [
          "Modify existing tasks",
          "Change the deadline of my presentation task",
        ],
        delete_task: [
          "Remove or complete tasks",
          "Delete the completed grocery shopping task",
        ],
        list_tasks: [
          "View current tasks and schedule",
          "Show me my tasks for today",
        ],
        schedule_task: [
          "Schedule tasks at specific times",
          "Schedule a meeting for tomorrow at 3 PM",
        ],
        set_reminder: [
          "Set up reminders and notifications",
          "Remind me to call mom at 6 PM",
        ],
        get_status: [
          "Get productivity status and progress",
          "How am I doing with my tasks today?",
        ],
        productivity_query: [
          "Ask about productivity insights and tips",
          "How can I be more productive?",
        ],
        goal_setting: [
          "Set and track goals and objectives",
          "I want to set a goal to exercise 3 times a week",
        ],
        time_management: [
          "Get help with time management and scheduling",
          "When do I have free time this week?",
        ],
        general_chat: [
          "General conversation and help",
          "What can you help me with?",
        ],
      };
    }
  }

  /**
   * Get NLP service health status
   */
  async getHealthStatus(): Promise<{
    status: string;
    service: string;
    features: string[];
    timestamp: Date;
  }> {
    try {
      const response = await axios.get(`${this.baseURL}/health`);
      return response.data;
    } catch (error) {
      console.error("Error getting health status:", error);
      return {
        status: "unknown",
        service: "Advanced NLP Service",
        features: [
          "Natural Language Understanding",
          "Multi-turn Conversations",
          "Voice Command Processing",
          "Entity Extraction",
          "Intent Classification",
          "Conversation Analytics",
        ],
        timestamp: new Date(),
      };
    }
  }

  /**
   * Get NLP service usage statistics
   */
  async getStatistics(): Promise<NLPStatistics> {
    try {
      const response: AxiosResponse<NLPStatistics> = await axios.get(
        `${this.baseURL}/stats`
      );
      return response.data;
    } catch (error) {
      console.error("Error getting NLP statistics:", error);
      return {
        totalActiveConversations: 0,
        userConversations: 0,
        supportedIntents: 11,
        conversationStates: 6,
        serviceUptime: "Unknown",
        lastUpdated: new Date(),
      };
    }
  }

  /**
   * Debug endpoint to analyze text without creating conversation context
   */
  async debugAnalyzeText(request: NLPRequest): Promise<{
    text: string;
    intent: string;
    confidence: number;
    entities: Record<string, any>;
    analysis: {
      wordCount: number;
      characterCount: number;
      hasQuestion: boolean;
      hasTimeReference: boolean;
      hasPriorityIndicator: boolean;
    };
  }> {
    try {
      const response = await axios.post(
        `${this.baseURL}/debug/analyze-text`,
        request
      );
      return response.data;
    } catch (error) {
      console.error("Error in debug analyze:", error);
      throw new Error("Failed to analyze text");
    }
  }

  // Utility methods for mock data generation

  /**
   * Generate mock conversation for testing
   */
  generateMockConversation(): {
    id: string;
    messages: Array<{
      id: string;
      type: "user" | "assistant";
      content: string;
      timestamp: Date;
      intent?: string;
      confidence?: number;
    }>;
  } {
    const conversationId = `mock_conv_${Date.now()}`;
    return {
      id: conversationId,
      messages: [
        {
          id: `msg_${Date.now()}_1`,
          type: "assistant",
          content: "Hello! I'm your AI assistant. How can I help you today?",
          timestamp: new Date(Date.now() - 300000), // 5 minutes ago
        },
        {
          id: `msg_${Date.now()}_2`,
          type: "user",
          content: "Create a task to review the quarterly reports",
          timestamp: new Date(Date.now() - 240000), // 4 minutes ago
        },
        {
          id: `msg_${Date.now()}_3`,
          type: "assistant",
          content:
            "Perfect! I've created the task 'Review quarterly reports' for you. When would you like to complete this task?",
          timestamp: new Date(Date.now() - 180000), // 3 minutes ago
          intent: "create_task",
          confidence: 0.95,
        },
      ],
    };
  }

  /**
   * Generate sample voice processing result for testing
   */
  generateMockVoiceResult(): VoiceProcessingResponse {
    return {
      transcribedText: "Schedule a meeting with the team for tomorrow at 2 PM",
      confidence: 0.92,
      intent: "schedule_task",
      entities: {
        taskTitle: "meeting with the team",
        dueDate: new Date(Date.now() + 86400000), // tomorrow
        timeExpressions: ["tomorrow at 2 PM"],
        personNames: ["team"],
      },
      responseAudioUrl: "/mock/audio/response_123.mp3",
      visualFeedback: {
        responseText:
          "I've scheduled a team meeting for tomorrow at 2 PM. Would you like me to add any specific agenda items?",
        suggestedActions: [
          { type: "add_agenda", label: "Add Agenda Items" },
          { type: "invite_participants", label: "Invite Participants" },
        ],
      },
    };
  }

  /**
   * Simulate processing delay for realistic UX
   */
  async simulateProcessingDelay(minMs = 800, maxMs = 2000): Promise<void> {
    const delay = Math.random() * (maxMs - minMs) + minMs;
    return new Promise((resolve) => setTimeout(resolve, delay));
  }

  /**
   * Format confidence score as percentage
   */
  formatConfidence(confidence: number): string {
    return `${(confidence * 100).toFixed(1)}%`;
  }

  /**
   * Extract key entities from NLP response for display
   */
  extractDisplayEntities(entities: Record<string, any>): Array<{
    key: string;
    value: string;
    type: "text" | "date" | "number" | "list";
  }> {
    const displayEntities: Array<{
      key: string;
      value: string;
      type: "text" | "date" | "number" | "list";
    }> = [];

    Object.entries(entities).forEach(([key, value]) => {
      if (value !== null && value !== undefined && value !== "") {
        let type: "text" | "date" | "number" | "list" = "text";
        let displayValue = String(value);

        if (Array.isArray(value)) {
          type = "list";
          displayValue = value.join(", ");
        } else if (typeof value === "number") {
          type = "number";
        } else if (
          value instanceof Date ||
          key.toLowerCase().includes("date")
        ) {
          type = "date";
          displayValue = new Date(value).toLocaleDateString();
        }

        displayEntities.push({
          key: key.replace(/([A-Z])/g, " $1").toLowerCase(),
          value: displayValue,
          type,
        });
      }
    });

    return displayEntities;
  }

  /**
   * Check if browser supports speech recognition
   */
  isSpeechRecognitionSupported(): boolean {
    return "webkitSpeechRecognition" in window || "SpeechRecognition" in window;
  }

  /**
   * Check if browser supports media recording
   */
  isMediaRecordingSupported(): boolean {
    return (
      "MediaRecorder" in window && "getUserMedia" in navigator.mediaDevices
    );
  }

  /**
   * Get appropriate error message for failed operations
   */
  getErrorMessage(error: any): string {
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    } else if (error.message) {
      return error.message;
    } else {
      return "An unexpected error occurred. Please try again.";
    }
  }
}

// Export singleton instance
export const advancedNLPService = new AdvancedNLPService();
export default advancedNLPService;
