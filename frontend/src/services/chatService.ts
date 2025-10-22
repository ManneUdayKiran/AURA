import api from "./api";
import { Message } from "../types";

export interface ChatRequest {
  message: string;
  conversation_id?: string;
  message_type?: "text" | "voice" | "image";
}

export interface ChatResponse {
  message: string;
  conversation_id?: string;
  metadata?: {
    model: string;
    processing_time: number;
    tokens_used?: number;
    user_id: string;
    success: boolean;
    provider?: string;
  };
}

export interface Conversation {
  id: string;
  title?: string;
  summary?: string;
  user_id: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface ConversationMessage {
  id: string;
  user_id: string;
  conversation_id: string;
  content: string;
  message_type: "text" | "voice" | "image" | "system";
  role: "user" | "assistant" | "system";
  created_at: string;
  metadata?: Record<string, any>;
}

class ChatService {
  // Main chat function - send message and get AI response
  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    try {
      const response = await api.post("/chat", request);
      return response.data;
    } catch (error) {
      console.error("Error sending message:", error);
      throw error;
    }
  }

  // Conversation management
  async createConversation(title?: string): Promise<Conversation> {
    try {
      const response = await api.post("/chat/conversations", { title });
      return response.data;
    } catch (error) {
      console.error("Error creating conversation:", error);
      throw error;
    }
  }

  async getConversations(
    skip: number = 0,
    limit: number = 50
  ): Promise<Conversation[]> {
    try {
      const response = await api.get(
        `/chat/conversations?skip=${skip}&limit=${limit}`
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching conversations:", error);
      throw error;
    }
  }

  async getConversation(conversationId: string): Promise<Conversation> {
    try {
      const response = await api.get(`/chat/conversations/${conversationId}`);
      return response.data;
    } catch (error) {
      console.error("Error fetching conversation:", error);
      throw error;
    }
  }

  async getConversationMessages(
    conversationId: string,
    skip: number = 0,
    limit: number = 100
  ): Promise<ConversationMessage[]> {
    try {
      const response = await api.get(
        `/chat/conversations/${conversationId}/messages?skip=${skip}&limit=${limit}`
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching conversation messages:", error);
      throw error;
    }
  }

  async deleteConversation(conversationId: string): Promise<void> {
    try {
      await api.delete(`/chat/conversations/${conversationId}`);
    } catch (error) {
      console.error("Error deleting conversation:", error);
      throw error;
    }
  }

  async deleteMessage(messageId: string): Promise<void> {
    try {
      await api.delete(`/chat/messages/${messageId}`);
    } catch (error) {
      console.error("Error deleting message:", error);
      throw error;
    }
  }

  // Search functionality
  async searchConversations(
    query: string,
    limit: number = 20
  ): Promise<Conversation[]> {
    try {
      const response = await api.get(
        `/chat/conversations/search?q=${encodeURIComponent(
          query
        )}&limit=${limit}`
      );
      return response.data;
    } catch (error) {
      console.error("Error searching conversations:", error);
      throw error;
    }
  }

  async searchMessages(
    query: string,
    conversationId?: string,
    limit: number = 50
  ): Promise<ConversationMessage[]> {
    try {
      const params = new URLSearchParams({ q: query, limit: limit.toString() });
      if (conversationId) params.append("conversation_id", conversationId);

      const response = await api.get(
        `/chat/messages/search?${params.toString()}`
      );
      return response.data;
    } catch (error) {
      console.error("Error searching messages:", error);
      throw error;
    }
  }

  // Statistics
  async getChatStatistics(): Promise<{
    total_conversations: number;
    total_messages: number;
    avg_messages_per_conversation: number;
    message_types: Record<string, number>;
  }> {
    try {
      const response = await api.get("/chat/statistics");
      return response.data;
    } catch (error) {
      console.error("Error fetching chat statistics:", error);
      throw error;
    }
  }

  // Helper method to convert ConversationMessage to Message for UI
  convertToUIMessage(msg: ConversationMessage): Message {
    return {
      id: msg.id,
      type: msg.role as "user" | "assistant",
      content: msg.content,
      timestamp: new Date(msg.created_at),
      attachments: msg.metadata?.attachments,
    };
  }
}

export default new ChatService();
