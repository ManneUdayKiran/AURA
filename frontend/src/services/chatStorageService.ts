/**
 * Chat Storage Service - Handles persistent storage of chat messages and conversations
 */

interface StoredMessage {
  id: string;
  type: "user" | "assistant";
  content: string;
  timestamp: string; // ISO string for serialization
  intent?: string;
  confidence?: number;
  entities?: any;
  suggestedActions?: Array<{
    type: string;
    label: string;
    data?: any;
  }>;
  followUpQuestions?: string[];
  requiresClarification?: boolean;
}

interface StoredConversation {
  id: string;
  title: string;
  messages: StoredMessage[];
  createdAt: string;
  updatedAt: string;
  isActive?: boolean;
}

class ChatStorageService {
  private static readonly STORAGE_KEYS = {
    MESSAGES: "aura_chat_messages",
    CONVERSATIONS: "aura_conversations",
    ACTIVE_CONVERSATION: "aura_active_conversation_id",
    CHAT_SETTINGS: "aura_chat_settings",
  };

  private static readonly WELCOME_MESSAGE: StoredMessage = {
    id: "welcome",
    type: "assistant",
    content:
      "👋 Hello! I'm AURA, your advanced AI assistant. I can help you with task management, scheduling, productivity insights, and much more. What would you like to do today?",
    timestamp: new Date().toISOString(),
    suggestedActions: [
      { type: "create_task", label: "Create Task" },
      { type: "view_schedule", label: "View Schedule" },
      { type: "get_insights", label: "Get Insights" },
    ],
  };

  /**
   * Save messages to localStorage
   */
  static saveMessages(messages: StoredMessage[]): void {
    try {
      const dataString = JSON.stringify(messages);
      const dataSize = dataString.length;

      // Check if data is too large (localStorage limit is usually 5-10MB)
      if (dataSize > 5 * 1024 * 1024) {
        console.warn(
          `⚠️ Chat data is large (${(dataSize / 1024 / 1024).toFixed(
            1
          )}MB). Consider cleaning up old messages.`
        );
      }

      localStorage.setItem(this.STORAGE_KEYS.MESSAGES, dataString);
      console.log(
        `💾 Successfully saved ${messages.length} messages (${(
          dataSize / 1024
        ).toFixed(1)}KB)`
      );
    } catch (error) {
      console.error("❌ Failed to save messages to localStorage:", error);

      // If quota exceeded, try to clean up old messages
      if (error instanceof DOMException && error.code === 22) {
        console.log("🧹 Storage quota exceeded, attempting cleanup...");
        try {
          // Keep only last 50 messages
          const trimmedMessages = messages.slice(-50);
          localStorage.setItem(
            this.STORAGE_KEYS.MESSAGES,
            JSON.stringify(trimmedMessages)
          );
          console.log(
            `✅ Saved ${trimmedMessages.length} messages after cleanup`
          );
        } catch (cleanupError) {
          console.error("❌ Cleanup also failed:", cleanupError);
        }
      }

      throw error; // Re-throw to let caller handle
    }
  }

  /**
   * Load messages from localStorage
   */
  static loadMessages(): StoredMessage[] {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEYS.MESSAGES);
      if (stored && stored.trim()) {
        const messages = JSON.parse(stored) as StoredMessage[];
        console.log(`📥 Loaded ${messages.length} messages from localStorage`);

        // Validate message structure
        const validMessages = messages.filter(
          (msg) =>
            msg && typeof msg === "object" && msg.id && msg.type && msg.content
        );

        if (validMessages.length !== messages.length) {
          console.warn(
            `⚠️ Found ${
              messages.length - validMessages.length
            } invalid messages, filtering them out`
          );
        }

        // Convert all timestamps to ISO strings to ensure serializability
        const normalizedMessages = validMessages.map((msg) => ({
          ...msg,
          timestamp:
            typeof msg.timestamp === "string"
              ? msg.timestamp
              : msg.timestamp instanceof Date
              ? msg.timestamp.toISOString()
              : String(msg.timestamp),
        }));

        // Ensure we always have the welcome message
        if (
          normalizedMessages.length === 0 ||
          normalizedMessages[0].id !== "welcome"
        ) {
          console.log("📝 Adding welcome message to loaded messages");
          return [this.WELCOME_MESSAGE, ...normalizedMessages];
        }
        return normalizedMessages;
      } else {
        console.log(
          "📭 No messages found in localStorage, returning welcome message"
        );
      }
    } catch (error) {
      console.error("❌ Failed to load messages from localStorage:", error);

      // Try to recover by clearing corrupted data
      try {
        localStorage.removeItem(this.STORAGE_KEYS.MESSAGES);
        console.log("🔧 Cleared corrupted message data");
      } catch (clearError) {
        console.error("Failed to clear corrupted data:", clearError);
      }
    }

    // Return default welcome message if nothing stored or error occurred
    console.log("🆕 Returning default welcome message");
    return [this.WELCOME_MESSAGE];
  }

  /**
   * Add a new message and save to storage
   */
  static addMessage(message: StoredMessage): StoredMessage[] {
    const messages = this.loadMessages();
    const newMessages = [...messages, message];
    this.saveMessages(newMessages);
    return newMessages;
  }

  /**
   * Update an existing message
   */
  static updateMessage(
    messageId: string,
    updates: Partial<StoredMessage>
  ): StoredMessage[] {
    const messages = this.loadMessages();
    const updatedMessages = messages.map((msg) =>
      msg.id === messageId ? { ...msg, ...updates } : msg
    );
    this.saveMessages(updatedMessages);
    return updatedMessages;
  }

  /**
   * Delete a message
   */
  static deleteMessage(messageId: string): StoredMessage[] {
    // Don't allow deleting the welcome message
    if (messageId === "welcome") {
      return this.loadMessages();
    }

    const messages = this.loadMessages();
    const filteredMessages = messages.filter((msg) => msg.id !== messageId);
    this.saveMessages(filteredMessages);
    return filteredMessages;
  }

  /**
   * Clear all messages (keeping welcome message)
   */
  static clearMessages(): StoredMessage[] {
    const welcomeOnly = [this.WELCOME_MESSAGE];
    this.saveMessages(welcomeOnly);
    return welcomeOnly;
  }

  /**
   * Convert stored message to component message format
   */
  static toComponentMessage(stored: StoredMessage): any {
    return {
      ...stored,
      timestamp: new Date(stored.timestamp),
    };
  }

  /**
   * Convert component message to stored message format
   */
  static toStoredMessage(message: any): StoredMessage {
    return {
      ...message,
      timestamp:
        message.timestamp instanceof Date
          ? message.timestamp.toISOString()
          : message.timestamp,
    };
  }

  /**
   * Save conversation
   */
  static saveConversation(conversation: StoredConversation): void {
    try {
      const conversations = this.loadConversations();
      const existingIndex = conversations.findIndex(
        (c) => c.id === conversation.id
      );

      if (existingIndex >= 0) {
        conversations[existingIndex] = {
          ...conversation,
          updatedAt: new Date().toISOString(),
        };
      } else {
        conversations.push(conversation);
      }

      localStorage.setItem(
        this.STORAGE_KEYS.CONVERSATIONS,
        JSON.stringify(conversations)
      );
    } catch (error) {
      console.error("Failed to save conversation:", error);
    }
  }

  /**
   * Load conversations from localStorage
   */
  static loadConversations(): StoredConversation[] {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEYS.CONVERSATIONS);
      return stored ? JSON.parse(stored) : [];
    } catch (error) {
      console.error("Failed to load conversations:", error);
      return [];
    }
  }

  /**
   * Set active conversation ID
   */
  static setActiveConversation(conversationId: string | null): void {
    try {
      if (conversationId) {
        localStorage.setItem(
          this.STORAGE_KEYS.ACTIVE_CONVERSATION,
          conversationId
        );
      } else {
        localStorage.removeItem(this.STORAGE_KEYS.ACTIVE_CONVERSATION);
      }
    } catch (error) {
      console.error("Failed to set active conversation:", error);
    }
  }

  /**
   * Get active conversation ID
   */
  static getActiveConversationId(): string | null {
    try {
      return localStorage.getItem(this.STORAGE_KEYS.ACTIVE_CONVERSATION);
    } catch (error) {
      console.error("Failed to get active conversation:", error);
      return null;
    }
  }

  /**
   * Create a new conversation from current messages
   */
  static createConversationFromMessages(
    messages: StoredMessage[],
    title?: string
  ): StoredConversation {
    const now = new Date().toISOString();
    const conversationId = `conv_${Date.now()}`;

    // Generate title from first user message if not provided
    const firstUserMessage = messages.find((m) => m.type === "user");
    const autoTitle = firstUserMessage
      ? firstUserMessage.content.substring(0, 50) +
        (firstUserMessage.content.length > 50 ? "..." : "")
      : "New Conversation";

    return {
      id: conversationId,
      title: title || autoTitle,
      messages: messages.filter((m) => m.id !== "welcome"), // Don't duplicate welcome in conversations
      createdAt: now,
      updatedAt: now,
      isActive: true,
    };
  }

  /**
   * Export chat data for backup
   */
  static exportChatData(): {
    messages: StoredMessage[];
    conversations: StoredConversation[];
  } {
    return {
      messages: this.loadMessages(),
      conversations: this.loadConversations(),
    };
  }

  /**
   * Import chat data from backup
   */
  static importChatData(data: {
    messages?: StoredMessage[];
    conversations?: StoredConversation[];
  }): void {
    try {
      if (data.messages) {
        this.saveMessages(data.messages);
      }
      if (data.conversations) {
        localStorage.setItem(
          this.STORAGE_KEYS.CONVERSATIONS,
          JSON.stringify(data.conversations)
        );
      }
    } catch (error) {
      console.error("Failed to import chat data:", error);
    }
  }

  /**
   * Get storage usage statistics
   */
  static getStorageStats(): {
    messages: number;
    conversations: number;
    totalSize: number;
  } {
    try {
      const messagesSize = (
        localStorage.getItem(this.STORAGE_KEYS.MESSAGES) || ""
      ).length;
      const conversationsSize = (
        localStorage.getItem(this.STORAGE_KEYS.CONVERSATIONS) || ""
      ).length;

      return {
        messages: this.loadMessages().length,
        conversations: this.loadConversations().length,
        totalSize: messagesSize + conversationsSize,
      };
    } catch (error) {
      console.error("Failed to get storage stats:", error);
      return { messages: 0, conversations: 0, totalSize: 0 };
    }
  }
}

export default ChatStorageService;
export type { StoredMessage, StoredConversation };
