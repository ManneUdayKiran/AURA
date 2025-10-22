import React, {
  createContext,
  useContext,
  useReducer,
  useEffect,
  ReactNode,
} from "react";
import { useAppSelector } from "../hooks";
import ChatStorageService, {
  StoredMessage,
} from "../services/chatStorageService";

// Enhanced message interface for the context
export interface ChatMessage {
  id: string;
  type: "user" | "assistant";
  content: string;
  timestamp: Date;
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

interface ChatState {
  messages: ChatMessage[];
  isLoading: boolean;
  currentConversationId: string | null;
  lastSaved: Date | null;
}

type ChatAction =
  | { type: "SET_MESSAGES"; payload: ChatMessage[] }
  | { type: "ADD_MESSAGE"; payload: ChatMessage }
  | {
      type: "UPDATE_MESSAGE";
      payload: { id: string; updates: Partial<ChatMessage> };
    }
  | { type: "DELETE_MESSAGE"; payload: string }
  | { type: "CLEAR_MESSAGES" }
  | { type: "SET_LOADING"; payload: boolean }
  | { type: "SET_CONVERSATION_ID"; payload: string | null }
  | { type: "LOAD_FROM_STORAGE" };

interface ChatContextValue {
  state: ChatState;
  dispatch: React.Dispatch<ChatAction>;
  addMessage: (message: Omit<ChatMessage, "id" | "timestamp">) => void;
  updateMessage: (id: string, updates: Partial<ChatMessage>) => void;
  deleteMessage: (id: string) => void;
  clearMessages: () => void;
  setLoading: (loading: boolean) => void;
  saveToStorage: () => void;
  loadFromStorage: () => void;
  debugInfo: () => void;
}

const ChatContext = createContext<ChatContextValue | undefined>(undefined);

// Initial state
const initialState: ChatState = {
  messages: [],
  isLoading: false,
  currentConversationId: null,
  lastSaved: null,
};

// Convert between storage and context message formats
const toContextMessage = (stored: StoredMessage): ChatMessage => ({
  ...stored,
  timestamp: new Date(stored.timestamp),
});

const toStorageMessage = (message: ChatMessage): StoredMessage => ({
  ...message,
  timestamp: message.timestamp.toISOString(),
});

// Reducer
function chatReducer(state: ChatState, action: ChatAction): ChatState {
  switch (action.type) {
    case "SET_MESSAGES":
      return { ...state, messages: action.payload, lastSaved: new Date() };

    case "ADD_MESSAGE":
      return {
        ...state,
        messages: [...state.messages, action.payload],
        lastSaved: new Date(),
      };

    case "UPDATE_MESSAGE":
      return {
        ...state,
        messages: state.messages.map((msg) =>
          msg.id === action.payload.id
            ? { ...msg, ...action.payload.updates }
            : msg
        ),
        lastSaved: new Date(),
      };

    case "DELETE_MESSAGE":
      return {
        ...state,
        messages: state.messages.filter((msg) => msg.id !== action.payload),
        lastSaved: new Date(),
      };

    case "CLEAR_MESSAGES":
      // Keep welcome message
      const welcomeMessage: ChatMessage = {
        id: "welcome",
        type: "assistant",
        content:
          "👋 Hello! I'm AURA, your advanced AI assistant. I can help you with task management, scheduling, productivity insights, and much more. What would you like to do today?",
        timestamp: new Date(),
        suggestedActions: [
          { type: "create_task", label: "Create Task" },
          { type: "view_schedule", label: "View Schedule" },
          { type: "get_insights", label: "Get Insights" },
        ],
      };
      return { ...state, messages: [welcomeMessage], lastSaved: new Date() };

    case "SET_LOADING":
      return { ...state, isLoading: action.payload };

    case "SET_CONVERSATION_ID":
      return { ...state, currentConversationId: action.payload };

    case "LOAD_FROM_STORAGE":
      try {
        const storedMessages = ChatStorageService.loadMessages();
        const contextMessages = storedMessages.map(toContextMessage);
        console.log(
          `🔄 Loaded ${contextMessages.length} messages from storage into context`
        );
        return { ...state, messages: contextMessages, lastSaved: new Date() };
      } catch (error) {
        console.error("Failed to load messages from storage:", error);
        return state;
      }

    default:
      return state;
  }
}

// Provider component
interface ChatProviderProps {
  children: ReactNode;
}

export const ChatProvider: React.FC<ChatProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(chatReducer, initialState);
  const { isAuthenticated } = useAppSelector((state) => state.auth);

  // Load messages from storage only when user is authenticated
  useEffect(() => {
    if (isAuthenticated) {
      console.log(
        "🚀 ChatProvider: User authenticated, loading messages from storage"
      );
      dispatch({ type: "LOAD_FROM_STORAGE" });

      // Also reload when window gets focus (user switches back from other tabs)
      const handleFocus = () => {
        if (isAuthenticated) {
          console.log(
            "👁️ Window focused, reloading chat messages from storage"
          );
          dispatch({ type: "LOAD_FROM_STORAGE" });
        }
      };

      window.addEventListener("focus", handleFocus);
      return () => window.removeEventListener("focus", handleFocus);
    } else {
      // Clear messages when user is not authenticated
      console.log("🔒 User not authenticated, clearing chat messages");
      dispatch({ type: "CLEAR_MESSAGES" });
    }
  }, [isAuthenticated]);

  // Save messages to storage whenever they change (only when authenticated)
  useEffect(() => {
    if (isAuthenticated && state.messages.length > 0 && state.lastSaved) {
      try {
        const storageMessages = state.messages.map(toStorageMessage);
        ChatStorageService.saveMessages(storageMessages);
        console.log(
          `💾 Auto-saved ${state.messages.length} messages to storage`
        );
      } catch (error) {
        console.error("Failed to auto-save messages:", error);
      }
    }
  }, [state.messages, state.lastSaved, isAuthenticated]);

  // Helper functions
  const addMessage = (message: Omit<ChatMessage, "id" | "timestamp">) => {
    const newMessage: ChatMessage = {
      ...message,
      id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date(),
    };
    dispatch({ type: "ADD_MESSAGE", payload: newMessage });
  };

  const updateMessage = (id: string, updates: Partial<ChatMessage>) => {
    dispatch({ type: "UPDATE_MESSAGE", payload: { id, updates } });
  };

  const deleteMessage = (id: string) => {
    dispatch({ type: "DELETE_MESSAGE", payload: id });
  };

  const clearMessages = () => {
    dispatch({ type: "CLEAR_MESSAGES" });
  };

  const setLoading = (loading: boolean) => {
    dispatch({ type: "SET_LOADING", payload: loading });
  };

  const saveToStorage = () => {
    try {
      const storageMessages = state.messages.map(toStorageMessage);
      ChatStorageService.saveMessages(storageMessages);
      console.log("💾 Manually saved messages to storage");
    } catch (error) {
      console.error("Failed to save messages:", error);
    }
  };

  const loadFromStorage = () => {
    dispatch({ type: "LOAD_FROM_STORAGE" });
  };

  const debugInfo = () => {
    const stored = ChatStorageService.loadMessages();
    const stats = ChatStorageService.getStorageStats();
    console.log("🐛 Chat Debug Info:");
    console.log("  - Current state messages:", state.messages.length);
    console.log("  - Stored messages:", stored.length);
    console.log("  - Last saved:", state.lastSaved);
    console.log("  - Storage stats:", stats);
    console.log("  - Current messages:", state.messages);
    console.log("  - Stored messages:", stored);
    alert(
      `Debug Info:\nCurrent messages: ${
        state.messages.length
      }\nStored messages: ${stored.length}\nStorage size: ${(
        stats.totalSize / 1024
      ).toFixed(1)}KB\nLast saved: ${state.lastSaved}`
    );
  };

  const contextValue: ChatContextValue = {
    state,
    dispatch,
    addMessage,
    updateMessage,
    deleteMessage,
    clearMessages,
    setLoading,
    saveToStorage,
    loadFromStorage,
    debugInfo,
  };

  return (
    <ChatContext.Provider value={contextValue}>{children}</ChatContext.Provider>
  );
};

// Hook to use the chat context
export const useChat = (): ChatContextValue => {
  const context = useContext(ChatContext);
  if (context === undefined) {
    throw new Error("useChat must be used within a ChatProvider");
  }
  return context;
};

export default ChatContext;
