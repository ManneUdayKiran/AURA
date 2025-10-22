import React, { useState, useRef, useEffect } from "react";
import {
  Card,
  Input,
  Button,
  Typography,
  Space,
  Tag,
  Avatar,
  Progress,
  Tabs,
  List,
  Badge,
  Alert,
  Tooltip,
  Spin,
  message,
  Modal,
} from "antd";
import {
  SendOutlined,
  AudioOutlined,
  PhoneOutlined,
  RobotOutlined,
  UserOutlined,
  ExperimentOutlined,
  MessageOutlined,
  HistoryOutlined,
  QuestionCircleOutlined,
} from "@ant-design/icons";
import styles from "./AdvancedNLP.module.css";
// import { advancedNLPService } from '../../services/advancedNLPService';

const { Text, Title, Paragraph } = Typography;
const { TextArea } = Input;
const { TabPane } = Tabs;

interface Message {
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

interface Conversation {
  id: string;
  messages: Message[];
  isActive: boolean;
  lastActivity: Date;
  summary: string;
}

interface ConversationPatterns {
  mostCommonIntents: Record<string, number>;
  preferredTaskAttributes: Record<string, any>;
  communicationStyle: Record<string, any>;
  timePatterns: Record<string, any>;
  clarityScore: number;
  conversationEfficiency: number;
}

const AdvancedNLP: React.FC = () => {
  // State management
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string>("");
  const [currentInput, setCurrentInput] = useState<string>("");
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [isRecording, setIsRecording] = useState<boolean>(false);
  const [conversationPatterns, setConversationPatterns] =
    useState<ConversationPatterns | null>(null);
  const [supportedIntents, setSupportedIntents] = useState<
    Record<string, string[]>
  >({});
  const [showIntentHelper, setShowIntentHelper] = useState<boolean>(false);
  const [isVoiceMode, setIsVoiceMode] = useState<boolean>(false);

  // Refs
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  // Load initial data
  useEffect(() => {
    loadSupportedIntents();
    loadConversationPatterns();
    createNewConversation();
  }, []);

  // Auto-scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [conversations]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const loadSupportedIntents = async () => {
    try {
      // Mock data for now
      const intents = {
        create_task: [
          "Create new tasks and reminders",
          "Create a task to review project documents",
        ],
        list_tasks: [
          "View current tasks and schedule",
          "Show me my tasks for today",
        ],
        get_status: [
          "Get productivity status and progress",
          "How am I doing with my tasks today?",
        ],
        productivity_query: [
          "Ask about productivity insights",
          "How can I be more productive?",
        ],
      };
      setSupportedIntents(intents);
    } catch (error) {
      console.error("Failed to load supported intents:", error);
    }
  };

  const loadConversationPatterns = async () => {
    try {
      // Mock data for now
      const patterns = {
        mostCommonIntents: { create_task: 15, list_tasks: 12, get_status: 8 },
        preferredTaskAttributes: {
          preferredPriority: "medium",
          averageTaskDuration: 45,
        },
        communicationStyle: { formalityLevel: "casual", usesEmojis: true },
        timePatterns: { mostActiveHours: ["9:00", "14:00", "19:00"] },
        clarityScore: 0.82,
        conversationEfficiency: 0.74,
      };
      setConversationPatterns(patterns);
    } catch (error) {
      console.error("Failed to load conversation patterns:", error);
    }
  };

  const createNewConversation = () => {
    const newConversation: Conversation = {
      id: `conv_${Date.now()}`,
      messages: [
        {
          id: `msg_${Date.now()}`,
          type: "assistant",
          content:
            "👋 Hello! I'm your AI assistant. I can help you with task management, scheduling, productivity insights, and much more. What would you like to do today?",
          timestamp: new Date(),
          suggestedActions: [
            { type: "create_task", label: "Create Task" },
            { type: "view_schedule", label: "View Schedule" },
            { type: "get_insights", label: "Get Insights" },
          ],
        },
      ],
      isActive: true,
      lastActivity: new Date(),
      summary: "New conversation",
    };

    setConversations((prev) => [
      newConversation,
      ...prev.map((c) => ({ ...c, isActive: false })),
    ]);
    setActiveConversationId(newConversation.id);
  };

  const processMessage = async (text: string, _conversationId?: string) => {
    if (!text.trim()) return;

    const activeConversation = conversations.find(
      (c) => c.id === activeConversationId
    );
    if (!activeConversation) return;

    // Add user message
    const userMessage: Message = {
      id: `msg_${Date.now()}`,
      type: "user",
      content: text,
      timestamp: new Date(),
    };

    const updatedMessages = [...activeConversation.messages, userMessage];

    setConversations((prev) =>
      prev.map((c) =>
        c.id === activeConversationId
          ? { ...c, messages: updatedMessages, lastActivity: new Date() }
          : c
      )
    );

    setIsProcessing(true);

    try {
      // Mock NLP processing for now
      await new Promise((resolve) => setTimeout(resolve, 1000)); // Simulate processing delay

      const mockResponse = {
        intent: "create_task",
        confidence: 0.95,
        entities: { taskTitle: text, priority: "medium" },
        responseText: `I understand you want to: "${text}". I've processed your request!`,
        suggestedActions: [
          { type: "create_task", label: "Create Task" },
          { type: "view_tasks", label: "View Tasks" },
        ],
        followUpQuestions: ["Would you like to set a due date?"],
        requiresClarification: false,
      };

      // Add assistant response
      const assistantMessage: Message = {
        id: `msg_${Date.now() + 1}`,
        type: "assistant",
        content: mockResponse.responseText,
        timestamp: new Date(),
        intent: mockResponse.intent,
        confidence: mockResponse.confidence,
        entities: mockResponse.entities,
        suggestedActions: mockResponse.suggestedActions,
        followUpQuestions: mockResponse.followUpQuestions,
        requiresClarification: mockResponse.requiresClarification,
      };

      setConversations((prev) =>
        prev.map((c) =>
          c.id === activeConversationId
            ? {
                ...c,
                messages: [...updatedMessages, assistantMessage],
                lastActivity: new Date(),
                summary: `Discussion about ${mockResponse.intent}`,
              }
            : c
        )
      );

      // Update conversation patterns
      loadConversationPatterns();
    } catch (error) {
      console.error("Error processing message:", error);

      const errorMessage: Message = {
        id: `msg_${Date.now() + 1}`,
        type: "assistant",
        content:
          "I'm sorry, I had trouble processing that request. Could you try rephrasing it?",
        timestamp: new Date(),
      };

      setConversations((prev) =>
        prev.map((c) =>
          c.id === activeConversationId
            ? { ...c, messages: [...updatedMessages, errorMessage] }
            : c
        )
      );

      message.error("Failed to process message");
    } finally {
      setIsProcessing(false);
      setCurrentInput("");
    }
  };

  const handleSendMessage = () => {
    if (currentInput.trim()) {
      processMessage(currentInput);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // Voice processing
  const startVoiceRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);

      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, {
          type: "audio/wav",
        });
        await processVoiceCommand(audioBlob);
        stream.getTracks().forEach((track) => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
      message.info("Recording started. Speak now...");
    } catch (error) {
      console.error("Error starting voice recording:", error);
      message.error("Failed to start voice recording");
    }
  };

  const stopVoiceRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      message.info("Processing voice command...");
    }
  };

  const processVoiceCommand = async (_audioBlob: Blob) => {
    setIsProcessing(true);

    try {
      // Mock voice processing
      await new Promise((resolve) => setTimeout(resolve, 2000));

      const mockTranscription = "Create a task to review project documents";
      message.success(`Transcribed: "${mockTranscription}"`);

      // Process the transcribed text
      await processMessage(mockTranscription);
    } catch (error) {
      console.error("Error processing voice command:", error);
      message.error("Failed to process voice command");
    } finally {
      setIsProcessing(false);
    }
  };

  const handleSuggestedAction = async (action: any) => {
    switch (action.type) {
      case "create_task":
        setCurrentInput("Create a new task");
        break;
      case "view_schedule":
        setCurrentInput("Show me my schedule");
        break;
      case "get_insights":
        setCurrentInput("How am I doing with my productivity?");
        break;
      default:
        setCurrentInput(`Help me with ${action.label.toLowerCase()}`);
    }
  };

  const renderMessage = (message: Message) => (
    <div key={message.id} className={styles.messageContainer}>
      <div className={`${styles.message} ${styles[message.type]}`}>
        <div className={styles.messageHeader}>
          <Avatar
            size="small"
            icon={
              message.type === "user" ? <UserOutlined /> : <RobotOutlined />
            }
            className={
              message.type === "user"
                ? styles.userAvatar
                : styles.assistantAvatar
            }
          />
          <Text className={styles.messageTime}>
            {message.timestamp.toLocaleTimeString()}
          </Text>
          {message.intent && (
            <Tag color="blue" className={styles.intentTag}>
              {message.intent}
            </Tag>
          )}
          {message.confidence && (
            <Tooltip
              title={`Confidence: ${(message.confidence * 100).toFixed(1)}%`}
            >
              <Progress
                type="circle"
                size="small"
                percent={message.confidence * 100}
                className={styles.confidenceScore}
              />
            </Tooltip>
          )}
        </div>

        <div className={styles.messageContent}>
          <Paragraph className={styles.messageText}>
            {message.content}
          </Paragraph>

          {message.entities && Object.keys(message.entities).length > 0 && (
            <div className={styles.entities}>
              <Text type="secondary" className={styles.entitiesLabel}>
                Detected:
              </Text>
              {Object.entries(message.entities)
                .map(([key, value]) =>
                  value ? (
                    <Tag key={key} className={styles.entityTag}>
                      {key}:{" "}
                      {Array.isArray(value)
                        ? (value as string[]).join(", ")
                        : String(value)}
                    </Tag>
                  ) : null
                )
                .filter(Boolean)}
            </div>
          )}

          {message.suggestedActions && message.suggestedActions.length > 0 && (
            <div className={styles.suggestedActions}>
              <Text type="secondary">Suggested actions:</Text>
              <Space wrap className={styles.actionButtons}>
                {message.suggestedActions.map((action, index) => (
                  <Button
                    key={index}
                    size="small"
                    type="dashed"
                    onClick={() => handleSuggestedAction(action)}
                    className={styles.actionButton}
                  >
                    {action.label}
                  </Button>
                ))}
              </Space>
            </div>
          )}

          {message.followUpQuestions &&
            message.followUpQuestions.length > 0 && (
              <div className={styles.followUpQuestions}>
                <Text type="secondary">Follow-up questions:</Text>
                {message.followUpQuestions.map((question, index) => (
                  <Button
                    key={index}
                    size="small"
                    type="link"
                    onClick={() => setCurrentInput(question)}
                    className={styles.followUpButton}
                  >
                    <QuestionCircleOutlined /> {question}
                  </Button>
                ))}
              </div>
            )}

          {message.requiresClarification && (
            <Alert
              message="Clarification needed"
              description="Please provide more details to help me better understand your request."
              type="info"
              showIcon
              className={styles.clarificationAlert}
            />
          )}
        </div>
      </div>
    </div>
  );

  const renderConversationHistory = () => (
    <div className={styles.conversationHistory}>
      <div className={styles.historyHeader}>
        <Title level={4}>
          <HistoryOutlined /> Conversations
        </Title>
        <Button type="primary" size="small" onClick={createNewConversation}>
          New Chat
        </Button>
      </div>

      <List
        size="small"
        dataSource={conversations}
        renderItem={(conversation) => (
          <List.Item
            className={`${styles.conversationItem} ${
              conversation.id === activeConversationId
                ? styles.activeConversation
                : ""
            }`}
            onClick={() => setActiveConversationId(conversation.id)}
          >
            <div className={styles.conversationInfo}>
              <Text strong>{conversation.summary}</Text>
              <Text type="secondary" className={styles.conversationTime}>
                {conversation.lastActivity.toLocaleDateString()}
              </Text>
              <Badge
                count={conversation.messages.length}
                size="small"
                className={styles.messageCount}
              />
            </div>
          </List.Item>
        )}
      />
    </div>
  );

  const renderAnalytics = () => (
    <div className={styles.analytics}>
      <Title level={4}>
        <ExperimentOutlined /> Conversation Analytics
      </Title>

      {conversationPatterns ? (
        <Space direction="vertical" className={styles.analyticsContent}>
          <Card title="Common Intents" size="small">
            <Space wrap>
              {Object.entries(conversationPatterns.mostCommonIntents).map(
                ([intent, count]) => (
                  <Tag key={intent} color="blue">
                    {intent}: {count}
                  </Tag>
                )
              )}
            </Space>
          </Card>

          <Card title="Communication Style" size="small">
            <Space direction="vertical">
              <div>
                <Text strong>Clarity Score: </Text>
                <Progress
                  percent={conversationPatterns.clarityScore * 100}
                  size="small"
                  status="active"
                />
              </div>
              <div>
                <Text strong>Efficiency: </Text>
                <Progress
                  percent={conversationPatterns.conversationEfficiency * 100}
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
      title="Supported Conversation Types"
      visible={showIntentHelper}
      onCancel={() => setShowIntentHelper(false)}
      footer={null}
      width={700}
    >
      <Space direction="vertical" className={styles.intentHelper}>
        {Object.entries(supportedIntents).map(
          ([intent, [description, example]]) => (
            <Card key={intent} size="small" className={styles.intentCard}>
              <Title level={5}>{intent.replace(/_/g, " ").toUpperCase()}</Title>
              <Paragraph>{description}</Paragraph>
              <Text type="secondary" className={styles.intentExample}>
                Example: "{example}"
              </Text>
            </Card>
          )
        )}
      </Space>
    </Modal>
  );

  const activeConversation = conversations.find(
    (c) => c.id === activeConversationId
  );

  return (
    <div className={styles.advancedNLP}>
      <div className={styles.header}>
        <Title level={2} className={styles.title}>
          <MessageOutlined /> Advanced AI Assistant
        </Title>
        <Space>
          <Tooltip title="Voice Mode">
            <Button
              type={isVoiceMode ? "primary" : "default"}
              icon={<AudioOutlined />}
              onClick={() => setIsVoiceMode(!isVoiceMode)}
            />
          </Tooltip>
          <Tooltip title="Conversation Guide">
            <Button
              icon={<QuestionCircleOutlined />}
              onClick={() => setShowIntentHelper(true)}
            />
          </Tooltip>
        </Space>
      </div>

      <div className={styles.content}>
        <div className={styles.sidebar}>
          <Tabs defaultActiveKey="conversations" size="small">
            <TabPane tab="Chats" key="conversations">
              {renderConversationHistory()}
            </TabPane>
            <TabPane tab="Analytics" key="analytics">
              {renderAnalytics()}
            </TabPane>
          </Tabs>
        </div>

        <div className={styles.chatArea}>
          {activeConversation && (
            <>
              <div className={styles.messagesContainer}>
                <div className={styles.messages}>
                  {activeConversation.messages.map(renderMessage)}
                  <div ref={messagesEndRef} />
                </div>
              </div>

              <div className={styles.inputArea}>
                {isVoiceMode ? (
                  <div className={styles.voiceInput}>
                    <Button
                      type="primary"
                      danger={isRecording}
                      size="large"
                      icon={<PhoneOutlined />}
                      onClick={
                        isRecording ? stopVoiceRecording : startVoiceRecording
                      }
                      loading={isProcessing}
                      className={styles.voiceButton}
                    >
                      {isRecording ? "Stop Recording" : "Start Recording"}
                    </Button>
                    <Text type="secondary">
                      {isRecording ? "Listening..." : "Click to speak"}
                    </Text>
                  </div>
                ) : (
                  <div className={styles.textInput}>
                    <TextArea
                      value={currentInput}
                      onChange={(e) => setCurrentInput(e.target.value)}
                      onKeyPress={handleKeyPress}
                      placeholder="Ask me anything about your tasks, schedule, or productivity..."
                      autoSize={{ minRows: 1, maxRows: 4 }}
                      className={styles.messageInput}
                    />
                    <Button
                      type="primary"
                      icon={<SendOutlined />}
                      onClick={handleSendMessage}
                      loading={isProcessing}
                      disabled={!currentInput.trim()}
                      className={styles.sendButton}
                    >
                      Send
                    </Button>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>

      {renderIntentHelper()}
    </div>
  );
};

export default AdvancedNLP;
