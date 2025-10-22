import React, { useState, useRef, useEffect } from "react";
import {
  Card,
  Input,
  Button,
  List,
  Avatar,
  Space,
  Upload,
  message,
  Spin,
  Tooltip,
  Modal,
  Typography,
  Tag,
  Progress,
  Tabs,
  Badge,
  Alert,
  Divider,
} from "antd";
import "./AIAssistant.css";
import { useChat, ChatMessage } from "../contexts/ChatContext";
import {
  SendOutlined,
  PictureOutlined,
  UserOutlined,
  RobotOutlined,
  AudioOutlined,
  PlusOutlined,
  DeleteOutlined,
  ClearOutlined,
  QuestionCircleOutlined,
  HistoryOutlined,
  ExperimentOutlined,
  MessageOutlined,
  BulbOutlined,
  ThunderboltOutlined,
  StarOutlined,
  BookOutlined,
  DownloadOutlined,
  UploadOutlined,
} from "@ant-design/icons";
import type { UploadProps } from "antd";
import chatService, {
  ChatRequest,
  Conversation,
} from "../services/chatService";
import intelligentChatService, {
  TaskExtractionResult,
} from "../services/intelligentChatService";
import MultiModalProcessor from "../components/MultiModal/MultiModalProcessor";
import TaskAutoCreationService, {
  type AutoCreationResult,
} from "../services/taskAutoCreationService";
import { taskService } from "../services/taskService";
import type { SuggestedAction } from "../services/multiModalService";
import ChatStorageService, {
  StoredMessage,
} from "../services/chatStorageService";
import aiStatusService, { AIStatus } from "../services/aiStatusService";
import { Message } from "../types";
import { courseService, Course } from "../services/courseService";
import CourseRecommendations from "../components/CourseRecommendations/CourseRecommendations";

const { TextArea } = Input;
const { Title, Text, Paragraph } = Typography;
const { TabPane } = Tabs;

// Enhanced interfaces for AI Assistant features - using ChatMessage from context
type EnhancedMessage = ChatMessage;

interface ConversationPatterns {
  mostCommonIntents: Record<string, number>;
  preferredTaskAttributes: Record<string, any>;
  communicationStyle: Record<string, any>;
  timePatterns: Record<string, any>;
  clarityScore: number;
  conversationEfficiency: number;
}

const AIAssistant: React.FC = () => {
  // Use global chat context for persistent storage
  const {
    state: { messages, isLoading },
    addMessage,
    updateMessage,
    deleteMessage,
    clearMessages,
    setLoading,
    saveToStorage,
    loadFromStorage,
    debugInfo,
  } = useChat();

  const [inputValue, setInputValue] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const [currentConversation, setCurrentConversation] =
    useState<Conversation | null>(null);
  const [conversationPatterns, setConversationPatterns] =
    useState<ConversationPatterns | null>(null);
  const [supportedIntents, setSupportedIntents] = useState<
    Record<string, string[]>
  >({});
  const [showIntentHelper, setShowIntentHelper] = useState(false);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [aiStatus, setAiStatus] = useState<AIStatus | null>(null);

  // Task extraction states
  const [taskPreview, setTaskPreview] =
    useState<Partial<TaskExtractionResult> | null>(null);
  const [showTaskPreview, setShowTaskPreview] = useState(false);
  const [taskSuggestions, setTaskSuggestions] = useState<string[]>([]);

  // Course recommendation states
  const [recommendedCourses, setRecommendedCourses] = useState<Course[]>([]);
  const [showCourses, setShowCourses] = useState(false);

  // Storage statistics
  const [storageStats, setStorageStats] = useState({
    messages: 0,
    conversations: 0,
    totalSize: 0,
  });

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  // Component initialization
  useEffect(() => {
    loadSupportedIntents();
    loadConversationPatterns();
    loadAIStatus();
  }, []); // Only run once on mount

  useEffect(() => {
    scrollToBottom();
    // Update storage stats
    const stats = ChatStorageService.getStorageStats();
    setStorageStats(stats);
  }, [messages]);

  const loadAIStatus = async () => {
    try {
      const status = await aiStatusService.getStatus();
      setAiStatus(status);
    } catch (error) {
      console.error("Error loading AI status:", error);
    }
  };

  const loadSupportedIntents = async () => {
    try {
      // Enhanced intent examples for AI assistant
      const intents = {
        create_task: [
          "Create new tasks and reminders",
          "Create a task to review project documents by Friday",
        ],
        schedule_management: [
          "Manage your schedule and calendar",
          "Schedule a meeting with the team tomorrow",
        ],
        productivity_insights: [
          "Get insights about your productivity",
          "How productive was I this week?",
        ],
        task_prioritization: [
          "Help prioritize your tasks",
          "Which tasks should I focus on today?",
        ],
        time_management: [
          "Optimize your time usage",
          "How can I better manage my time?",
        ],
        goal_tracking: [
          "Track and manage your goals",
          "Show me my progress on quarterly goals",
        ],
        workflow_automation: [
          "Automate repetitive workflows",
          "Can you help me automate my daily standup?",
        ],
        performance_analysis: [
          "Analyze work performance patterns",
          "Analyze my productivity patterns this month",
        ],
      };
      setSupportedIntents(intents);
    } catch (error) {
      console.error("Error loading intents:", error);
    }
  };

  const loadConversationPatterns = async () => {
    try {
      // Mock analytics data - in real app would come from backend
      const patterns: ConversationPatterns = {
        mostCommonIntents: {
          create_task: 15,
          schedule_management: 12,
          productivity_insights: 8,
          task_prioritization: 6,
        },
        preferredTaskAttributes: {
          priority: "high",
          timeOfDay: "morning",
          category: "work",
        },
        communicationStyle: {
          verbosity: "concise",
          formality: "casual",
          preferredFormat: "bullet_points",
        },
        timePatterns: {
          mostActiveHours: ["9:00", "14:00", "16:00"],
        },
        clarityScore: 0.85,
        conversationEfficiency: 0.78,
      };
      setConversationPatterns(patterns);
    } catch (error) {
      console.error("Error loading conversation patterns:", error);
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    const messageContent = inputValue;

    // Check for task extraction preview
    const taskPreview =
      intelligentChatService.previewTaskExtraction(messageContent);
    const isTaskRequest =
      intelligentChatService.isLikelyTaskRequest(messageContent);

    // Check if we should recommend courses
    const shouldRecommend =
      courseService.shouldRecommendCourses(messageContent);

    const userMessage: EnhancedMessage = {
      id: Date.now().toString(),
      type: "user",
      content: messageContent,
      timestamp: new Date(),
      intent: isTaskRequest ? "task_creation" : "general_chat",
      confidence: isTaskRequest ? 0.8 : 0.6,
    };

    addMessage(userMessage);
    setInputValue("");
    setLoading(true);

    // Clear previous task preview
    setTaskPreview(null);
    setShowTaskPreview(false);

    // Auto-recommend courses if query is learning-related
    if (shouldRecommend) {
      try {
        const courses = await courseService.autoRecommend(messageContent, 6);
        if (courses.length > 0) {
          setRecommendedCourses(courses);
          setShowCourses(true);
        }
      } catch (error) {
        console.error("Failed to get course recommendations:", error);
      }
    }

    try {
      // Create conversation if it doesn't exist
      let conversationId = currentConversation?.id;
      if (!conversationId) {
        const newConversation = await chatService.createConversation(
          `AI Chat ${new Date().toLocaleDateString()}`
        );
        setCurrentConversation(newConversation);
        conversationId = newConversation.id;
      }

      // Use intelligent chat service for better task handling
      const chatRequest = {
        message: messageContent,
        conversation_id: conversationId,
        message_type: "text" as const,
      };

      const response = await intelligentChatService.sendIntelligentMessage(
        chatRequest
      );

      // Enhanced message with AI features and task context
      const assistantMessage: EnhancedMessage = {
        id: Date.now().toString() + "_ai",
        type: "assistant",
        content: response.message,
        timestamp: new Date(),
        // Add suggested actions based on message content and features used
        suggestedActions: generateIntelligentActions(response, messageContent),
        // Add follow-up questions
        followUpQuestions: generateFollowUpQuestions(
          messageContent,
          response.message
        ),
        // Add task-related metadata if this was task extraction
        intent: response.metadata?.features_used?.includes("task_extraction")
          ? "task_creation"
          : undefined,
        entities: response.metadata?.task_created
          ? { task_id: response.metadata.task_id }
          : undefined,
      };

      addMessage(assistantMessage);

      // Show enhanced success message with features info
      if (response.metadata) {
        message.success(
          `✨ Response from ${
            response.metadata.provider || "AI"
          } (${response.metadata.processing_time.toFixed(2)}s)`
        );
      }
    } catch (error) {
      console.error("Error sending message:", error);
      message.error("Failed to send message. Please try again.");

      // Add error message with helpful suggestions
      const errorMessage: EnhancedMessage = {
        id: Date.now().toString() + "_error",
        type: "assistant",
        content:
          "I'm having trouble connecting to my AI services right now. Here are some things you can try:",
        timestamp: new Date(),
        suggestedActions: [
          { type: "retry", label: "Try Again" },
          { type: "check_connection", label: "Check Connection" },
          { type: "offline_mode", label: "Use Offline Mode" },
        ],
      };
      addMessage(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const generateSuggestedActions = (
    aiResponse: string
  ): Array<{ type: string; label: string }> => {
    const actions = [];
    const response = aiResponse.toLowerCase();

    if (
      response.includes("task") ||
      response.includes("create") ||
      response.includes("add")
    ) {
      actions.push({ type: "create_task", label: "➕ Create Task" });
    }
    if (
      response.includes("schedule") ||
      response.includes("calendar") ||
      response.includes("meeting")
    ) {
      actions.push({ type: "view_schedule", label: "📅 View Schedule" });
    }
    if (
      response.includes("productivity") ||
      response.includes("insights") ||
      response.includes("analysis")
    ) {
      actions.push({ type: "get_insights", label: "📊 View Insights" });
    }
    if (
      response.includes("priority") ||
      response.includes("important") ||
      response.includes("focus")
    ) {
      actions.push({ type: "prioritize", label: "⭐ Prioritize Tasks" });
    }

    return actions.slice(0, 3); // Limit to 3 actions
  };

  const generateIntelligentActions = (
    response: any,
    userMessage: string
  ): Array<{ type: string; label: string; data?: any }> => {
    const actions = [];
    const metadata = response.metadata || {};
    const features = metadata.features_used || [];
    const message = response.message.toLowerCase();

    // Task-related actions
    if (features.includes("task_extraction")) {
      if (metadata.task_created) {
        actions.push({
          type: "view_task",
          label: "📋 View Created Task",
          data: { task_id: metadata.task_id },
        });
        actions.push({
          type: "edit_task",
          label: "✏️ Edit Task Details",
        });
      } else {
        actions.push({
          type: "create_task",
          label: "➕ Create Another Task",
        });
      }
    }

    // Conversation memory actions
    if (features.includes("conversation_memory")) {
      actions.push({
        type: "view_context",
        label: "💭 View Conversation Context",
      });
    }

    // Standard intelligent actions based on message content
    if (message.includes("priority") || message.includes("important")) {
      actions.push({ type: "prioritize", label: "⭐ Set Priority" });
    }

    if (message.includes("schedule") || message.includes("calendar")) {
      actions.push({ type: "schedule", label: "📅 Add to Calendar" });
    }

    if (message.includes("remind") || message.includes("notification")) {
      actions.push({ type: "remind", label: "🔔 Set Reminder" });
    }

    return actions.slice(0, 3); // Limit to 3 actions
  };

  const generateFollowUpQuestions = (
    userInput: string,
    aiResponse: string
  ): string[] => {
    const questions = [];
    const input = userInput.toLowerCase();

    if (input.includes("task")) {
      questions.push("Would you like me to set a deadline for this task?");
      questions.push("Should I add any specific tags or categories?");
    }
    if (input.includes("schedule") || input.includes("meeting")) {
      questions.push("What time works best for you?");
      questions.push("Should I send calendar invitations?");
    }
    if (input.includes("productive") || input.includes("help")) {
      questions.push("Would you like personalized productivity tips?");
      questions.push("Should I analyze your work patterns?");
    }

    return questions.slice(0, 2); // Limit to 2 questions
  };

  const handleSuggestedAction = (action: { type: string; label: string }) => {
    switch (action.type) {
      case "create_task":
        setInputValue("Help me create a new task");
        break;
      case "view_schedule":
        setInputValue("Show me my schedule for today");
        break;
      case "get_insights":
        setInputValue("Give me productivity insights");
        break;
      case "prioritize":
        setInputValue("Help me prioritize my tasks");
        break;
      default:
        setInputValue(action.label);
    }
  };

  const handleVoiceInput = () => {
    if (!isRecording) {
      startRecording();
    } else {
      stopRecording();
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          // Handle recorded audio data
          console.log("Audio recorded:", event.data);
        }
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      message.info("🎤 Recording started... Click again to stop");
    } catch (error) {
      console.error("Error starting recording:", error);
      message.error("Could not access microphone");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream
        .getTracks()
        .forEach((track) => track.stop());
    }
    setIsRecording(false);
    message.success("🎤 Recording stopped");
  };

  const handleNewConversation = () => {
    clearMessages();
    addMessage({
      type: "assistant",
      content: "🆕 Starting a new conversation! How can I assist you today?",
      suggestedActions: [
        { type: "create_task", label: "Create Task" },
        { type: "view_schedule", label: "View Schedule" },
        { type: "get_insights", label: "Get Insights" },
      ],
    });
    setCurrentConversation(null);
  };

  const handleClearMessages = () => {
    Modal.confirm({
      title: "Clear All Messages",
      content:
        "Are you sure you want to clear all messages? This action cannot be undone.",
      okText: "Clear All",
      okType: "danger",
      cancelText: "Cancel",
      onOk: () => {
        clearMessages();
        setCurrentConversation(null);
        message.success("Messages cleared successfully");
      },
    });
  };

  const handleDeleteMessage = (messageId: string) => {
    if (messageId === "welcome" || messageId.includes("welcome")) {
      message.warning("Cannot delete welcome messages");
      return;
    }

    Modal.confirm({
      title: "Delete Message",
      content: "Are you sure you want to delete this message?",
      okText: "Delete",
      okType: "danger",
      cancelText: "Cancel",
      onOk: async () => {
        try {
          deleteMessage(messageId);
          message.success("Message deleted successfully");
        } catch (error) {
          console.error("Error deleting message:", error);
          message.error("Failed to delete message");
        }
      },
    });
  };

  // Chat persistence handlers
  const handleExportChat = () => {
    try {
      const chatData = ChatStorageService.exportChatData();
      const dataStr = JSON.stringify(chatData, null, 2);
      const dataBlob = new Blob([dataStr], { type: "application/json" });

      const link = document.createElement("a");
      link.href = URL.createObjectURL(dataBlob);
      link.download = `aura-chat-export-${
        new Date().toISOString().split("T")[0]
      }.json`;
      link.click();

      message.success("Chat history exported successfully!");
    } catch (error) {
      console.error("Export failed:", error);
      message.error("Failed to export chat history");
    }
  };

  const handleImportChat = (file: File) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const chatData = JSON.parse(e.target?.result as string);
        ChatStorageService.importChatData(chatData);

        // Reload messages from storage using context
        loadFromStorage();

        message.success("Chat history imported successfully!");
      } catch (error) {
        console.error("Import failed:", error);
        message.error(
          "Failed to import chat history. Please check the file format."
        );
      }
    };
    reader.readAsText(file);
    return false; // Prevent upload
  };

  const handleSaveAsConversation = () => {
    if (messages.length <= 1) {
      message.warning("No messages to save as conversation");
      return;
    }

    Modal.confirm({
      title: "Save as Conversation",
      content: "Save the current chat as a named conversation?",
      onOk: () => {
        try {
          const storedMessages = messages.map((msg) =>
            ChatStorageService.toStoredMessage(msg)
          );
          const conversation =
            ChatStorageService.createConversationFromMessages(storedMessages);
          ChatStorageService.saveConversation(conversation);
          message.success("Conversation saved successfully!");
        } catch (error) {
          console.error("Save conversation failed:", error);
          message.error("Failed to save conversation");
        }
      },
    });
  };

  // MultiModal handlers
  const handleMultiModalActions = (actions: SuggestedAction[]) => {
    if (actions.length === 0) return;

    // Add a system message to chat showing the suggested actions
    const actionsMessage: ChatMessage = {
      id: Date.now().toString(),
      type: "assistant",
      content: `🎯 **Multi-Modal Analysis Complete!**\n\nI found ${
        actions.length
      } suggested actions from your document and voice input:\n\n${actions
        .map(
          (action, index) =>
            `${index + 1}. **${action.title}**\n   ${
              action.description
            }\n   *Confidence: ${Math.round(action.confidence * 100)}%*`
        )
        .join("\n\n")}`,
      timestamp: new Date(),
      attachments: [],
    };

    addMessage(actionsMessage);
  };

  const handleTaskCreated = async (taskData: any) => {
    try {
      const task = await taskService.createTask({
        title: taskData.title || "Auto-generated Task",
        description: taskData.description || "",
        priority: taskData.priority || "medium",
        status: "pending",
        dueDate: taskData.dueDate || new Date().toISOString().split("T")[0],
      });

      message.success(`Task "${task.title}" created successfully!`);

      // Add confirmation message to chat
      const confirmationMessage: ChatMessage = {
        id: Date.now().toString(),
        type: "assistant",
        content: `✅ **Task Created!**\n\n📋 **${task.title}**\n${
          task.description ? `📝 ${task.description}\n` : ""
        }🎯 Priority: ${task.priority}\n📅 Due: ${task.dueDate}`,
        timestamp: new Date(),
        attachments: [],
      };

      addMessage(confirmationMessage);
    } catch (error) {
      console.error("Failed to create task:", error);
      message.error("Failed to create task");
    }
  };

  const handleEventCreated = async (eventData: any) => {
    // For now, create as a task since we don't have a calendar service
    try {
      const task = await taskService.createTask({
        title: `📅 ${eventData.title || "Event"}`,
        description: `Event scheduled for ${eventData.date || "TBD"} at ${
          eventData.time || "TBD"
        }\n${eventData.description || ""}${
          eventData.attendees
            ? `\n👥 Attendees: ${eventData.attendees.join(", ")}`
            : ""
        }`,
        priority: "medium",
        status: "pending",
        dueDate: eventData.date || new Date().toISOString().split("T")[0],
      });

      message.success(`Event "${eventData.title}" scheduled as task!`);

      // Add confirmation message to chat
      const confirmationMessage: ChatMessage = {
        id: Date.now().toString(),
        type: "assistant",
        content: `📅 **Event Scheduled!**\n\n🎯 **${
          eventData.title
        }**\n📅 Date: ${eventData.date}\n🕐 Time: ${eventData.time}${
          eventData.attendees
            ? `\n👥 Attendees: ${eventData.attendees.join(", ")}`
            : ""
        }`,
        timestamp: new Date(),
        attachments: [],
      };

      addMessage(confirmationMessage);
    } catch (error) {
      console.error("Failed to create event:", error);
      message.error("Failed to create event");
    }
  };

  const handleReminderCreated = async (reminderData: any) => {
    try {
      const task = await taskService.createTask({
        title: `🔔 ${reminderData.title || "Reminder"}`,
        description: reminderData.message || reminderData.description || "",
        priority: "low",
        status: "pending",
        dueDate:
          reminderData.reminderDate ||
          reminderData.date ||
          new Date().toISOString().split("T")[0],
      });

      message.success(`Reminder "${reminderData.title}" set!`);

      // Add confirmation message to chat
      const confirmationMessage: ChatMessage = {
        id: Date.now().toString(),
        type: "assistant",
        content: `🔔 **Reminder Set!**\n\n📝 **${
          reminderData.title
        }**\n📅 Date: ${reminderData.reminderDate || reminderData.date}\n💬 ${
          reminderData.message || reminderData.description
        }`,
        timestamp: new Date(),
        attachments: [],
      };

      addMessage(confirmationMessage);
    } catch (error) {
      console.error("Failed to create reminder:", error);
      message.error("Failed to create reminder");
    }
  };

  const uploadProps: UploadProps = {
    name: "file",
    multiple: false,
    accept: "image/*",
    beforeUpload: (file) => {
      const isImage = file.type.startsWith("image/");
      if (!isImage) {
        message.error("You can only upload image files!");
        return false;
      }

      const isLt2M = file.size / 1024 / 1024 < 2;
      if (!isLt2M) {
        message.error("Image must be smaller than 2MB!");
        return false;
      }

      message.success(`📷 Image ${file.name} uploaded successfully`);
      return false; // Prevent auto upload
    },
  };

  const renderMessage = (msg: EnhancedMessage) => (
    <List.Item key={msg.id} style={{ border: "none", padding: "12px 0" }}>
      <div className="enhanced-message-wrapper">
        <List.Item.Meta
          avatar={
            <Avatar
              icon={msg.type === "user" ? <UserOutlined /> : <RobotOutlined />}
              style={{
                backgroundColor: msg.type === "user" ? "#1890ff" : "#52c41a",
              }}
            />
          }
          title={
            <div className="message-header">
              <span>{msg.type === "user" ? "You" : "AURA AI Assistant"}</span>
              <div className="message-timestamp-actions">
                <span className="message-timestamp">
                  {msg.timestamp.toLocaleTimeString()}
                </span>
                {msg.confidence && (
                  <Tag color="blue" size="small">
                    {Math.round(msg.confidence * 100)}% confidence
                  </Tag>
                )}
                {msg.id !== "welcome" && !msg.id.includes("welcome") && (
                  <Tooltip title="Delete message">
                    <Button
                      type="text"
                      size="small"
                      danger
                      icon={<DeleteOutlined />}
                      onClick={() => handleDeleteMessage(msg.id)}
                      className="delete-button"
                    />
                  </Tooltip>
                )}
              </div>
            </div>
          }
          description={
            <div className="enhanced-message-content">
              <div
                className={`message-content ${
                  msg.type === "user"
                    ? "message-content-user"
                    : "message-content-assistant"
                }`}
              >
                {msg.content}
              </div>

              {/* Intent and Entities */}
              {msg.intent && (
                <div className="message-metadata">
                  <Tag icon={<BulbOutlined />} color="purple">
                    Intent: {msg.intent}
                  </Tag>
                  {msg.entities && Object.keys(msg.entities).length > 0 && (
                    <Tag icon={<ThunderboltOutlined />} color="orange">
                      Entities detected
                    </Tag>
                  )}
                </div>
              )}

              {/* Suggested Actions */}
              {msg.suggestedActions && msg.suggestedActions.length > 0 && (
                <div className="suggested-actions">
                  <Text type="secondary" style={{ fontSize: "12px" }}>
                    Suggested actions:
                  </Text>
                  <Space wrap style={{ marginTop: "4px" }}>
                    {msg.suggestedActions.map((action, index) => (
                      <Button
                        key={index}
                        size="small"
                        type="dashed"
                        onClick={() => handleSuggestedAction(action)}
                        className="action-button"
                      >
                        {action.label}
                      </Button>
                    ))}
                  </Space>
                </div>
              )}

              {/* Follow-up Questions */}
              {msg.followUpQuestions && msg.followUpQuestions.length > 0 && (
                <div className="follow-up-questions">
                  <Text type="secondary" style={{ fontSize: "12px" }}>
                    Follow-up questions:
                  </Text>
                  <div style={{ marginTop: "4px" }}>
                    {msg.followUpQuestions.map((question, index) => (
                      <Button
                        key={index}
                        size="small"
                        type="link"
                        onClick={() => setInputValue(question)}
                        className="follow-up-button"
                        style={{
                          display: "block",
                          textAlign: "left",
                          padding: "2px 0",
                        }}
                      >
                        <QuestionCircleOutlined /> {question}
                      </Button>
                    ))}
                  </div>
                </div>
              )}

              {/* Clarification Alert */}
              {msg.requiresClarification && (
                <Alert
                  message="Clarification needed"
                  description="Please provide more details to help me better understand your request."
                  type="info"
                  showIcon
                  size="small"
                  style={{ marginTop: "8px" }}
                />
              )}
            </div>
          }
        />
      </div>
    </List.Item>
  );

  const renderConversationHistory = () => (
    <div className="conversation-history">
      <div className="history-header">
        <Title level={5}>
          <HistoryOutlined /> Conversations
        </Title>
        <Button type="primary" size="small" onClick={handleNewConversation}>
          New Chat
        </Button>
      </div>

      <List
        size="small"
        dataSource={conversations.slice(0, 10)} // Show last 10 conversations
        renderItem={(conversation) => (
          <List.Item className="conversation-item">
            <div className="conversation-info">
              <Text strong>{conversation.title || "Untitled Chat"}</Text>
              <Text type="secondary" className="conversation-time">
                {new Date(conversation.created_at).toLocaleDateString()}
              </Text>
              <Badge
                count={conversation.message_count}
                size="small"
                className="message-count"
              />
            </div>
          </List.Item>
        )}
        locale={{ emptyText: "No conversations yet" }}
      />
    </div>
  );

  const renderAnalytics = () => (
    <div className="analytics">
      <Title level={5}>
        <ExperimentOutlined /> Analytics
      </Title>

      {conversationPatterns ? (
        <Space direction="vertical" className="analytics-content">
          <Card title="Common Intents" size="small">
            <Space wrap>
              {Object.entries(conversationPatterns.mostCommonIntents).map(
                ([intent, count]) => (
                  <Tag key={intent} color="blue">
                    {intent.replace(/_/g, " ")}: {count}
                  </Tag>
                )
              )}
            </Space>
          </Card>

          <Card title="Communication Style" size="small">
            <Space direction="vertical" style={{ width: "100%" }}>
              <div>
                <Text strong>Clarity Score: </Text>
                <Progress
                  percent={Math.round(conversationPatterns.clarityScore * 100)}
                  size="small"
                  status="active"
                />
              </div>
              <div>
                <Text strong>Efficiency: </Text>
                <Progress
                  percent={Math.round(
                    conversationPatterns.conversationEfficiency * 100
                  )}
                  size="small"
                  status="active"
                />
              </div>
            </Space>
          </Card>

          <Card title="Usage Patterns" size="small">
            {conversationPatterns.timePatterns.mostActiveHours && (
              <div>
                <Text strong>Most Active Hours: </Text>
                <Text>
                  {conversationPatterns.timePatterns.mostActiveHours.join(", ")}
                </Text>
              </div>
            )}
          </Card>
        </Space>
      ) : (
        <Spin size="large" />
      )}
    </div>
  );

  const renderIntentHelper = () => (
    <Modal
      title={
        <div>
          <BulbOutlined /> AI Assistant Capabilities
        </div>
      }
      visible={showIntentHelper}
      onCancel={() => setShowIntentHelper(false)}
      footer={null}
      width={700}
    >
      <Space
        direction="vertical"
        className="intent-helper"
        style={{ width: "100%" }}
      >
        <Alert
          message="What can I help you with?"
          description="Here are the types of conversations and tasks I can assist you with:"
          type="info"
          showIcon
        />

        {Object.entries(supportedIntents).map(
          ([intent, [description, example]]) => (
            <Card key={intent} size="small" className="intent-card">
              <Title level={5}>
                <StarOutlined /> {intent.replace(/_/g, " ").toUpperCase()}
              </Title>
              <Paragraph>{description}</Paragraph>
              <Text type="secondary" className="intent-example">
                <strong>Example:</strong> "{example}"
              </Text>
              <Button
                size="small"
                type="dashed"
                style={{ marginTop: "8px" }}
                onClick={() => {
                  setInputValue(example);
                  setShowIntentHelper(false);
                }}
              >
                Try this example
              </Button>
            </Card>
          )
        )}
      </Space>
    </Modal>
  );

  return (
    <div className="ai-assistant-container">
      <Card
        title={
          <div className="ai-assistant-header">
            <span>
              <RobotOutlined /> AI Assistant
            </span>
            <Space>
              <Tooltip title="Voice Mode">
                <Button
                  type={isVoiceMode ? "primary" : "default"}
                  icon={<AudioOutlined />}
                  onClick={() => setIsVoiceMode(!isVoiceMode)}
                />
              </Tooltip>
              <Tooltip title="Assistant Guide">
                <Button
                  icon={<QuestionCircleOutlined />}
                  onClick={() => setShowIntentHelper(true)}
                />
              </Tooltip>
              <Tooltip title="Start new conversation">
                <Button
                  type="text"
                  icon={<PlusOutlined />}
                  onClick={handleNewConversation}
                  size="small"
                >
                  New Chat
                </Button>
              </Tooltip>
              <Tooltip title="Save conversation">
                <Button
                  type="text"
                  icon={<BookOutlined />}
                  onClick={handleSaveAsConversation}
                  size="small"
                >
                  Save
                </Button>
              </Tooltip>
              <Tooltip title="Debug Chat Storage">
                <Button
                  type="text"
                  icon={<ExperimentOutlined />}
                  onClick={debugInfo}
                  size="small"
                  danger
                >
                  🐛 Debug
                </Button>
              </Tooltip>
              <Tooltip title="Export chat history">
                <Button
                  type="text"
                  icon={<DownloadOutlined />}
                  onClick={handleExportChat}
                  size="small"
                >
                  Export
                </Button>
              </Tooltip>
              <Upload
                accept=".json"
                beforeUpload={handleImportChat}
                showUploadList={false}
              >
                <Tooltip title="Import chat history">
                  <Button type="text" icon={<UploadOutlined />} size="small">
                    Import
                  </Button>
                </Tooltip>
              </Upload>
              <Tooltip title="Clear all messages">
                <Button
                  type="text"
                  icon={<ClearOutlined />}
                  onClick={handleClearMessages}
                  size="small"
                  danger
                >
                  Clear All
                </Button>
              </Tooltip>
              <Tooltip title="Test storage (debug)">
                <Button
                  type="text"
                  size="small"
                  onClick={() => {
                    const stats = ChatStorageService.getStorageStats();
                    message.info(
                      `Storage: ${stats.messages} messages, ${(
                        stats.totalSize / 1024
                      ).toFixed(1)}KB`
                    );
                    console.log("Current localStorage content:", {
                      messages: ChatStorageService.loadMessages(),
                      conversations: ChatStorageService.loadConversations(),
                      stats,
                    });
                  }}
                >
                  💾 {storageStats.messages}
                </Button>
              </Tooltip>
            </Space>
          </div>
        }
        style={{ height: "100%", display: "flex", flexDirection: "column" }}
      >
        {aiStatus && (
          <Alert
            message={`AI Mode: ${aiStatus.current_mode.toUpperCase()}`}
            description={aiStatus.capabilities_description}
            type={
              aiStatus.current_mode === "advanced_ai"
                ? "success"
                : aiStatus.current_mode === "standard_ai"
                ? "warning"
                : "info"
            }
            showIcon
            closable
            style={{ margin: "8px", marginBottom: "16px" }}
          />
        )}
        <div className="ai-assistant-content">
          <div className="ai-assistant-sidebar">
            <Tabs defaultActiveKey="conversations" size="small">
              <TabPane tab="Chats" key="conversations">
                {renderConversationHistory()}
              </TabPane>
              <TabPane
                tab={
                  <span>
                    <PictureOutlined /> Multi-Modal
                  </span>
                }
                key="multimodal"
              >
                <MultiModalProcessor
                  onActionsGenerated={handleMultiModalActions}
                  onTaskCreated={handleTaskCreated}
                  onEventCreated={handleEventCreated}
                  onReminderCreated={handleReminderCreated}
                  disabled={false}
                />
              </TabPane>
              <TabPane tab="Analytics" key="analytics">
                {renderAnalytics()}
              </TabPane>
            </Tabs>
          </div>

          <div className="ai-assistant-main">
            <div className="chat-messages">
              <List dataSource={messages} renderItem={renderMessage} />
              {isLoading && (
                <div className="typing-indicator">
                  <List.Item style={{ border: "none", padding: "12px 0" }}>
                    <List.Item.Meta
                      avatar={
                        <Avatar
                          icon={<RobotOutlined />}
                          style={{ backgroundColor: "#52c41a" }}
                        />
                      }
                      title="AURA AI Assistant"
                      description={
                        <div className="typing-indicator">
                          <Spin size="small" /> AI is thinking...
                        </div>
                      }
                    />
                  </List.Item>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Task Preview Section */}
            {showTaskPreview && taskPreview && (
              <div className="task-preview-section">
                <Card size="small" className="task-preview-card">
                  <div className="task-preview-header">
                    <BulbOutlined className="task-preview-icon" />
                    <Text strong>Task Preview</Text>
                  </div>
                  <div className="task-preview-content">
                    {taskPreview.title && (
                      <div className="task-preview-item">
                        <Text type="secondary">📋 Title:</Text>
                        <Text> {taskPreview.title}</Text>
                      </div>
                    )}
                    {taskPreview.priority && (
                      <div className="task-preview-item">
                        <Text type="secondary">⭐ Priority:</Text>
                        <Tag
                          color={
                            taskPreview.priority === "urgent"
                              ? "red"
                              : taskPreview.priority === "high"
                              ? "orange"
                              : taskPreview.priority === "medium"
                              ? "blue"
                              : "green"
                          }
                        >
                          {taskPreview.priority.toUpperCase()}
                        </Tag>
                      </div>
                    )}
                    {taskPreview.due_date && (
                      <div className="task-preview-item">
                        <Text type="secondary">📅 Due:</Text>
                        <Text> {taskPreview.due_date}</Text>
                      </div>
                    )}
                  </div>

                  {taskSuggestions.length > 0 && (
                    <div className="task-suggestions">
                      <Divider />
                      <Text type="secondary">Suggestions:</Text>
                      {taskSuggestions.map((suggestion, index) => (
                        <div key={index} className="task-suggestion">
                          <Text type="secondary">{suggestion}</Text>
                        </div>
                      ))}
                    </div>
                  )}
                </Card>
              </div>
            )}

            <div className="chat-input-area">
              <Space.Compact style={{ width: "100%" }}>
                <TextArea
                  value={inputValue}
                  onChange={(e) => {
                    const newValue = e.target.value;
                    setInputValue(newValue);

                    // Show task preview if it looks like a task request
                    if (intelligentChatService.isLikelyTaskRequest(newValue)) {
                      const preview =
                        intelligentChatService.previewTaskExtraction(newValue);
                      const suggestions =
                        intelligentChatService.generateTaskSuggestions(
                          newValue
                        );
                      setTaskPreview(preview);
                      setTaskSuggestions(suggestions);
                      setShowTaskPreview(true);
                    } else {
                      setShowTaskPreview(false);
                      setTaskPreview(null);
                      setTaskSuggestions([]);
                    }
                  }}
                  placeholder={
                    isVoiceMode
                      ? "🎤 Voice mode active - click Voice to record or type here..."
                      : "Ask me anything about tasks, productivity, scheduling, or anything else..."
                  }
                  autoSize={{ minRows: 1, maxRows: 4 }}
                  onPressEnter={(e) => {
                    if (!e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                  style={{ flex: 1 }}
                />
              </Space.Compact>

              <Space style={{ marginTop: "12px" }}>
                <Upload {...uploadProps} showUploadList={false}>
                  <Button icon={<PictureOutlined />} title="Upload Image">
                    📷 Image
                  </Button>
                </Upload>

                <Button
                  icon={<AudioOutlined />}
                  onClick={handleVoiceInput}
                  type={
                    isRecording
                      ? "primary"
                      : isVoiceMode
                      ? "primary"
                      : "default"
                  }
                  danger={isRecording}
                  title={isRecording ? "Stop Recording" : "Voice Input"}
                  className={isRecording ? "voice-recording" : ""}
                >
                  {isRecording
                    ? "🔴 Recording..."
                    : isVoiceMode
                    ? "🎤 Voice"
                    : "🎤 Voice"}
                </Button>

                <Button
                  type="primary"
                  icon={<SendOutlined />}
                  onClick={handleSendMessage}
                  disabled={!inputValue.trim() || isLoading}
                  size="middle"
                >
                  Send
                </Button>
              </Space>
            </div>
          </div>
        </div>
      </Card>

      {/* Course Recommendations */}
      {showCourses && recommendedCourses.length > 0 && (
        <CourseRecommendations
          courses={recommendedCourses}
          title="📚 Recommended Courses for You"
        />
      )}

      {renderIntentHelper()}
    </div>
  );
};

export default AIAssistant;
