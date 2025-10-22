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
} from "antd";
import "./Chat.css";
import {
  SendOutlined,
  PictureOutlined,
  UserOutlined,
  RobotOutlined,
  AudioOutlined,
  PlusOutlined,
  DeleteOutlined,
  ClearOutlined,
} from "@ant-design/icons";
import type { UploadProps } from "antd";
import chatService, {
  ChatRequest,
  Conversation,
} from "../services/chatService";
import { Message } from "../types";

const { TextArea } = Input;

const Chat: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      type: "assistant",
      content: "Hello! I'm AURA, your AI assistant. How can I help you today?",
      timestamp: new Date(),
    },
  ]);
  const [inputValue, setInputValue] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [currentConversation, setCurrentConversation] =
    useState<Conversation | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    const messageContent = inputValue;
    const userMessage: Message = {
      id: Date.now().toString(),
      type: "user",
      content: messageContent,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue("");
    setIsLoading(true);

    try {
      // Create conversation if it doesn't exist
      let conversationId = currentConversation?.id;
      if (!conversationId) {
        const newConversation = await chatService.createConversation(
          `Chat ${new Date().toLocaleDateString()}`
        );
        setCurrentConversation(newConversation);
        conversationId = newConversation.id;
      }

      // Send message to AI
      const chatRequest: ChatRequest = {
        message: messageContent,
        conversation_id: conversationId,
        message_type: "text",
      };

      const response = await chatService.sendMessage(chatRequest);

      const assistantMessage: Message = {
        id: Date.now().toString() + "_ai",
        type: "assistant",
        content: response.message,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Show success message with model info
      if (response.metadata) {
        message.success(
          `Response from ${
            response.metadata.provider || "AI"
          } (${response.metadata.processing_time.toFixed(2)}s)`
        );
      }
    } catch (error) {
      console.error("Error sending message:", error);
      message.error("Failed to send message. Please try again.");

      // Add error message to chat
      const errorMessage: Message = {
        id: Date.now().toString() + "_error",
        type: "assistant",
        content:
          "I'm sorry, I'm having trouble responding right now. Please try again.",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = async () => {
    try {
      const newConversation = await chatService.createConversation();
      setCurrentConversation(newConversation);
      setMessages([
        {
          id: "welcome",
          type: "assistant",
          content:
            "Hello! I'm AURA, your AI assistant. How can I help you today?",
          timestamp: new Date(),
        },
      ]);
      message.success("Started new conversation");
    } catch (error) {
      console.error("Error creating conversation:", error);
      message.error("Failed to create new conversation");
    }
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
        setMessages([
          {
            id: "welcome",
            type: "assistant",
            content:
              "Hello! I'm AURA, your AI assistant. How can I help you today?",
            timestamp: new Date(),
          },
        ]);
        message.success("All messages cleared");
      },
    });
  };

  const handleVoiceInput = () => {
    setIsRecording(!isRecording);
    // Implement voice recording logic here
    if (!isRecording) {
      message.info("Voice recording started...");
      // Start recording
    } else {
      message.success("Voice recording stopped");
      // Stop recording and process
    }
  };

  const uploadProps: UploadProps = {
    name: "file",
    multiple: false,
    beforeUpload: (file) => {
      const isImage = file.type.startsWith("image/");
      if (!isImage) {
        message.error("You can only upload image files!");
      }
      return isImage || Upload.LIST_IGNORE;
    },
    onChange: (info) => {
      if (info.file.status === "done") {
        message.success(`${info.file.name} file uploaded successfully`);
        // Process image with OCR
      } else if (info.file.status === "error") {
        message.error(`${info.file.name} file upload failed.`);
      }
    },
  };

  const handleDeleteMessage = (messageId: string) => {
    Modal.confirm({
      title: "Delete Message",
      content:
        "Are you sure you want to delete this message? This action cannot be undone.",
      okText: "Delete",
      okType: "danger",
      cancelText: "Cancel",
      onOk: async () => {
        try {
          await chatService.deleteMessage(messageId);
          setMessages((prev) => prev.filter((msg) => msg.id !== messageId));
          message.success("Message deleted successfully");
        } catch (error) {
          console.error("Error deleting message:", error);
          message.error("Failed to delete message");
        }
      },
    });
  };

  const renderMessage = (msg: Message) => (
    <List.Item key={msg.id} style={{ border: "none", padding: "12px 0" }}>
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
            <span>{msg.type === "user" ? "You" : "AURA"}</span>
            <div className="message-timestamp-actions">
              <span className="message-timestamp">
                {msg.timestamp.toLocaleTimeString()}
              </span>
              {msg.id !== "welcome" && (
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
          <div
            className={`message-content ${
              msg.type === "user"
                ? "message-content-user"
                : "message-content-assistant"
            }`}
          >
            {msg.content}
          </div>
        }
      />
    </List.Item>
  );

  return (
    <div className="chat-container">
      <Card
        title={
          <div className="chat-header">
            <span>Chat with AURA</span>
            <Space>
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
            </Space>
          </div>
        }
        style={{ height: "100%", display: "flex", flexDirection: "column" }}
      >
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
                  title="AURA"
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

        <div className="chat-input-area">
          <Space.Compact style={{ width: "100%" }}>
            <TextArea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Type your message here..."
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
                Image
              </Button>
            </Upload>

            <Button
              icon={<AudioOutlined />}
              onClick={handleVoiceInput}
              type={isRecording ? "primary" : "default"}
              danger={isRecording}
              title="Voice Input"
              className={isRecording ? "voice-recording" : ""}
            >
              {isRecording ? "Recording..." : "Voice"}
            </Button>

            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSendMessage}
              disabled={!inputValue.trim() || isLoading}
            >
              Send
            </Button>
          </Space>
        </div>
      </Card>
    </div>
  );
};

export default Chat;
