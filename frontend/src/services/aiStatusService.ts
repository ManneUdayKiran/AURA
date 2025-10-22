import api from "./api";

export interface AIStatus {
  ai_services: {
    groq: {
      available: boolean;
      model: string | null;
      description: string;
    };
    openai: {
      available: boolean;
      model: string | null;
      description: string;
    };
    fallback: {
      available: boolean;
      model: string;
      description: string;
    };
  };
  current_mode: string;
  capabilities: string[];
  features: {
    conversational_ai: boolean;
    local_assistance: boolean;
    task_guidance: boolean;
    productivity_coaching: boolean;
  };
}

export interface AITestResults {
  groq: {
    configured: boolean;
    status: string;
  };
  openai: {
    configured: boolean;
    status: string;
  };
  fallback: {
    configured: boolean;
    status: string;
  };
}

class AIStatusService {
  async getStatus(): Promise<AIStatus> {
    try {
      const response = await api.get("/ai/status");
      return response.data;
    } catch (error) {
      console.error("Error fetching AI status:", error);
      // Return fallback status
      return {
        ai_services: {
          groq: {
            available: false,
            model: null,
            description:
              "Ultra-fast AI with GPT OSS 20B via Groq - Lightning speed responses",
          },
          openai: {
            available: false,
            model: null,
            description: "Fast and reliable AI with GPT-3.5-turbo",
          },
          fallback: {
            available: true,
            model: "local-assistant",
            description:
              "Intelligent local assistant with productivity guidance",
          },
        },
        current_mode: "local_assistant",
        capabilities: [
          "Task management guidance",
          "Productivity tips and strategies",
          "Schedule planning assistance",
          "Goal setting and tracking",
        ],
        features: {
          conversational_ai: false,
          local_assistance: true,
          task_guidance: true,
          productivity_coaching: true,
        },
      };
    }
  }

  async testServices(): Promise<AITestResults> {
    try {
      const response = await api.get("/ai/test");
      return response.data;
    } catch (error) {
      console.error("Error testing AI services:", error);
      throw error;
    }
  }

  getModeDescription(mode: string): {
    title: string;
    description: string;
    icon: string;
  } {
    switch (mode) {
      case "advanced_ai":
        return {
          title: "🚀 Advanced AI Mode (Groq)",
          description:
            "Powered by Llama 3.1 70B - Ultra-fast responses with advanced reasoning",
          icon: "⚡",
        };
      case "standard_ai":
        return {
          title: "🤖 Standard AI Mode",
          description:
            "Powered by GPT-3.5-turbo - Fast and reliable AI assistance",
          icon: "⚡",
        };
      case "local_assistant":
        return {
          title: "🧠 Local Assistant Mode",
          description:
            "Intelligent productivity guidance and task management assistance",
          icon: "💡",
        };
      default:
        return {
          title: "🤖 AI Assistant",
          description: "Ready to help with your productivity needs",
          icon: "🎯",
        };
    }
  }

  getCapabilityIcons(
    capabilities: string[]
  ): Array<{ capability: string; icon: string }> {
    const iconMap: Record<string, string> = {
      "Task management guidance": "📋",
      "Productivity tips and strategies": "💡",
      "Schedule planning assistance": "📅",
      "Goal setting and tracking": "🎯",
      "Workflow optimization suggestions": "⚡",
      "Time management advice": "⏰",
      "Ultra-fast AI responses (Groq speed)": "🚀",
      "Advanced natural language understanding": "🧠",
      "Complex reasoning and problem solving": "🔍",
      "Creative assistance and brainstorming": "💭",
      "Detailed explanations and analysis": "📊",
      "Natural language conversations": "💬",
      "Question answering and explanations": "❓",
      "Basic reasoning and assistance": "🤔",
    };

    return capabilities.map((cap) => ({
      capability: cap,
      icon: iconMap[cap] || "✨",
    }));
  }
}

export default new AIStatusService();
