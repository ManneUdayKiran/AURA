import React, { useState, useRef, useEffect } from "react";
import {
  Card,
  Upload,
  Button,
  List,
  Typography,
  Space,
  Tag,
  Modal,
  Input,
  Select,
  Alert,
  Divider,
  Tooltip,
  message,
  Spin,
  Avatar,
  Tabs,
  Row,
  Col,
  Empty,
  Badge,
} from "antd";
import {
  FileTextOutlined,
  FilePdfOutlined,
  UploadOutlined,
  EyeOutlined,
  DeleteOutlined,
  BulbOutlined,
  CheckCircleOutlined,
  MessageOutlined,
  SendOutlined,
  RobotOutlined,
  ClearOutlined,
  ClockCircleOutlined,
  DatabaseOutlined,
  LinkOutlined,
  UserOutlined,
  DownOutlined,
  UpOutlined,
} from "@ant-design/icons";
import type { UploadProps } from "antd";
import documentProcessingService, {
  DocumentAnalysis,
  SummaryRequest,
} from "../services/documentProcessingService";
import { taskService } from "../services/taskService";

const { Title, Paragraph, Text } = Typography;
const { TextArea } = Input;
const { Option } = Select;
const { TabPane } = Tabs;

interface ProcessedDocument extends DocumentAnalysis {
  processing?: boolean;
  error?: string;
}

interface ChatMessage {
  question: string;
  answer: string;
  confidence: number;
  timestamp: Date;
}

interface RagDocument {
  id: string;
  filename: string;
  file_type: string;
  upload_time: string;
  total_chunks: number;
}

const DocumentProcessor: React.FC = () => {
  const [documents, setDocuments] = useState<ProcessedDocument[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedDocument, setSelectedDocument] =
    useState<ProcessedDocument | null>(null);
  const [detailModalVisible, setDetailModalVisible] = useState(false);
  const [summaryModalVisible, setSummaryModalVisible] = useState(false);
  const [customSummary, setCustomSummary] = useState("");
  const [summaryOptions, setSummaryOptions] = useState<SummaryRequest>({
    content: "",
    summaryType: "detailed",
  });

  // RAG Chat State
  const [activeTab, setActiveTab] = useState("knowledge-base");
  const [currentQuestion, setCurrentQuestion] = useState("");
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [ragDocuments, setRagDocuments] = useState<RagDocument[]>([]);
  const [selectedRagDoc, setSelectedRagDoc] = useState<RagDocument | null>(
    null
  );
  const [askingQuestion, setAskingQuestion] = useState(false);

  // URL Processing State
  const [urlInput, setUrlInput] = useState("");
  const [processingUrl, setProcessingUrl] = useState(false);

  // Chat UI State
  const chatMessagesRef = useRef<HTMLDivElement>(null);

  // Format AI response with proper structure
  const formatAIResponse = (response: string) => {
    if (!response) return response;

    // Split the response into lines
    const lines = response.split("\n").filter((line) => line.trim() !== "");

    return (
      <div>
        {lines.map((line, index) => {
          const trimmedLine = line.trim();

          // Handle titles (lines ending with colon or starting with capitals and containing ":")
          if (
            trimmedLine.includes(":") &&
            !trimmedLine.startsWith("-") &&
            !trimmedLine.startsWith("•")
          ) {
            const parts = trimmedLine.split(":");
            if (parts.length === 2 && parts[0].length > 3) {
              return (
                <div key={index} style={{ marginBottom: "8px" }}>
                  <Text strong style={{ color: "#1890ff", fontSize: "15px" }}>
                    {parts[0].trim()}:
                  </Text>
                  {parts[1].trim() && (
                    <div style={{ marginLeft: "8px", marginTop: "4px" }}>
                      {parts[1].trim()}
                    </div>
                  )}
                </div>
              );
            }
          }

          // Handle numbered lists (1. 2. 3. etc.)
          if (/^\d+\.\s/.test(trimmedLine)) {
            const match = trimmedLine.match(/^(\d+\.\s)(.+)/);
            if (match) {
              return (
                <div
                  key={index}
                  style={{
                    marginBottom: "6px",
                    display: "flex",
                    alignItems: "flex-start",
                  }}
                >
                  <Text
                    strong
                    style={{
                      color: "#52c41a",
                      marginRight: "8px",
                      fontSize: "14px",
                    }}
                  >
                    {match[1]}
                  </Text>
                  <span style={{ flex: 1, lineHeight: "1.4" }}>{match[2]}</span>
                </div>
              );
            }
          }

          // Handle bullet points (- or •)
          if (trimmedLine.startsWith("-") || trimmedLine.startsWith("•")) {
            const bulletText = trimmedLine.substring(1).trim();
            return (
              <div
                key={index}
                style={{
                  marginBottom: "4px",
                  display: "flex",
                  alignItems: "flex-start",
                }}
              >
                <span
                  style={{
                    color: "#52c41a",
                    marginRight: "8px",
                    fontSize: "16px",
                    fontWeight: "bold",
                  }}
                >
                  •
                </span>
                <span style={{ flex: 1, lineHeight: "1.4" }}>{bulletText}</span>
              </div>
            );
          }

          // Handle section headers (all caps or title case with no punctuation)
          if (
            trimmedLine === trimmedLine.toUpperCase() &&
            trimmedLine.length > 5 &&
            !/[.!?]$/.test(trimmedLine)
          ) {
            return (
              <div
                key={index}
                style={{
                  marginBottom: "8px",
                  marginTop: index > 0 ? "12px" : "0",
                }}
              >
                <Text
                  strong
                  style={{
                    color: "#1890ff",
                    fontSize: "16px",
                    textTransform: "uppercase",
                    letterSpacing: "0.5px",
                  }}
                >
                  {trimmedLine}
                </Text>
              </div>
            );
          }

          // Regular paragraph text
          return (
            <div key={index} style={{ marginBottom: "6px", lineHeight: "1.5" }}>
              {trimmedLine}
            </div>
          );
        })}
      </div>
    );
  };

  const uploadProps: UploadProps = {
    name: "file",
    multiple: false,
    accept: ".pdf,.txt,.docx,.doc",
    customRequest: async ({ file, onSuccess, onError }) => {
      try {
        setLoading(true);
        const result = await documentProcessingService.uploadDocument(
          file as File
        );

        const newDocument: ProcessedDocument = {
          ...result,
          processing: false,
        };

        setDocuments((prev) => [...prev, newDocument]);
        onSuccess?.(result);
        message.success(
          `Document "${(file as File).name}" processed successfully`
        );

        // Refresh RAG documents list
        loadRagDocuments();
      } catch (error) {
        console.error("Upload failed:", error);
        onError?.(error as Error);
        message.error("Document processing failed");
      } finally {
        setLoading(false);
      }
    },
    showUploadList: false,
  };

  const handleViewDocument = (doc: ProcessedDocument) => {
    setSelectedDocument(doc);
    setDetailModalVisible(true);
  };

  const handleGenerateCustomSummary = async () => {
    if (!selectedDocument || !customSummary.trim()) return;

    try {
      setLoading(true);
      const summaryRequest: SummaryRequest = {
        content: selectedDocument.extractedText,
        summaryType: summaryOptions.summaryType,
      };

      const customSummaryResult =
        await documentProcessingService.generateSummary(summaryRequest);

      setSelectedDocument({
        ...selectedDocument,
        analysis: {
          ...selectedDocument.analysis,
          summary: customSummaryResult.summary,
        },
      });

      setDocuments((prev) =>
        prev.map((doc) =>
          doc.id === selectedDocument.id
            ? {
                ...doc,
                analysis: {
                  ...doc.analysis,
                  summary: customSummaryResult.summary,
                },
              }
            : doc
        )
      );

      setSummaryModalVisible(false);
      setCustomSummary("");
      message.success("Custom summary generated successfully");
    } catch (error) {
      console.error("Custom summary generation failed:", error);
      message.error("Failed to generate custom summary");
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTasks = async (doc: ProcessedDocument) => {
    if (!doc.analysis.actionItems || doc.analysis.actionItems.length === 0) {
      message.warning("No tasks found in this document");
      return;
    }

    try {
      setLoading(true);
      for (const task of doc.analysis.actionItems) {
        await taskService.createTask({
          title: task.title || task.text,
          description: task.description || task.text,
          priority: task.priority || "medium",
          tags: [`doc:${doc.filename}`],
        });
      }

      message.success(
        `Created ${doc.analysis.actionItems.length} tasks from document`
      );
    } catch (error) {
      console.error("Task creation failed:", error);
      message.error("Failed to create tasks");
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDocument = async (docId: string) => {
    try {
      await documentProcessingService.deleteDocument(docId);
      setDocuments((prev) => prev.filter((doc) => doc.id !== docId));
      message.success("Document deleted successfully");
      loadRagDocuments();
    } catch (error) {
      console.error("Document deletion failed:", error);
      message.error("Failed to delete document");
    }
  };

  const getFileIcon = (fileType: string) => {
    if (fileType.includes("pdf"))
      return <FilePdfOutlined style={{ color: "#ff4d4f" }} />;
    if (fileType.includes("url"))
      return <LinkOutlined style={{ color: "#52c41a" }} />;
    return <FileTextOutlined style={{ color: "#1890ff" }} />;
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
  };

  // Load documents on component mount
  useEffect(() => {
    loadRagDocuments();
  }, []);

  // Scroll to bottom when new messages are added
  useEffect(() => {
    if (chatMessagesRef.current) {
      chatMessagesRef.current.scrollTop = chatMessagesRef.current.scrollHeight;
    }
  }, [chatHistory]);

  // RAG Methods
  const loadRagDocuments = async () => {
    try {
      const ragDocs = await documentProcessingService.listRagDocuments();
      setRagDocuments(
        ragDocs.documents.map((doc) => ({
          id: doc.doc_id,
          filename: doc.filename,
          file_type: doc.file_type || "unknown",
          upload_time: doc.created_at,
          total_chunks: doc.chunk_count,
        }))
      );
    } catch (error) {
      console.error("Failed to load RAG documents:", error);
      message.error("Failed to load documents");
    }
  };

  const processUrlContent = async (url: string) => {
    if (!url.trim()) {
      message.error("Please enter a valid URL");
      return;
    }

    setProcessingUrl(true);
    try {
      const response = await fetch(`/api/v1/documents/process-url`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url: url }),
      });

      if (!response.ok) {
        throw new Error("Failed to process URL");
      }

      const result = await response.json();

      // Add to documents list
      const newDocument: ProcessedDocument = {
        ...result,
        processing: false,
      };

      setDocuments((prev) => [...prev, newDocument]);
      loadRagDocuments(); // Refresh the knowledge base
      setUrlInput("");
      message.success(`Content from URL processed successfully`);
    } catch (error) {
      console.error("URL processing failed:", error);
      message.error("Failed to process URL content. Please try again.");
    } finally {
      setProcessingUrl(false);
    }
  };

  const askDocumentQuestion = async (question: string) => {
    if (!selectedRagDoc || !question.trim()) return;

    setAskingQuestion(true);

    try {
      const response = await documentProcessingService.askDocumentQuestion(
        selectedRagDoc.id,
        question
      );

      setChatHistory((prev) => [
        ...prev,
        {
          question,
          answer: response.answer,
          confidence: response.confidence,
          timestamp: new Date(),
        },
      ]);

      setCurrentQuestion("");
    } catch (error) {
      console.error("Question failed:", error);
      message.error("Failed to get answer");
      setChatHistory((prev) => [
        ...prev,
        {
          question,
          answer:
            "Sorry, I encountered an error while processing your question.",
          confidence: 0,
          timestamp: new Date(),
        },
      ]);
    } finally {
      setAskingQuestion(false);
    }
  };

  const handleRagDocumentSelect = (docId: string) => {
    const doc = ragDocuments.find((d) => d.id === docId);
    if (doc) {
      setSelectedRagDoc(doc);
      setChatHistory([]);
    }
  };

  const clearChatHistory = () => {
    setChatHistory([]);
  };

  return (
    <div className="document-processor">
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        tabBarExtraContent={
          <Upload {...uploadProps}>
            <Button type="primary" icon={<UploadOutlined />} loading={loading}>
              Upload Document
            </Button>
          </Upload>
        }
      >
        {/* Knowledge Base Tab */}
        <TabPane
          tab={
            <span>
              <DatabaseOutlined />
              Knowledge Base
              <Badge count={ragDocuments.length} style={{ marginLeft: 8 }} />
            </span>
          }
          key="knowledge-base"
        >
          <Card
            title={
              <div className="knowledge-base-header">
                <span>
                  <DatabaseOutlined /> Document Knowledge Base
                </span>
                <Space>
                  <Input
                    placeholder="Enter URL to process (e.g., https://example.com/article)..."
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                    style={{ width: 300 }}
                    prefix={<LinkOutlined />}
                    onPressEnter={() => processUrlContent(urlInput)}
                  />
                  <Button
                    type="default"
                    icon={<LinkOutlined />}
                    loading={processingUrl}
                    onClick={() => processUrlContent(urlInput)}
                    disabled={!urlInput.trim()}
                  >
                    Process URL
                  </Button>
                </Space>
              </div>
            }
          >
            {ragDocuments.length === 0 ? (
              <Empty
                image={Empty.PRESENTED_IMAGE_SIMPLE}
                description={
                  <div>
                    <Title level={4} style={{ color: "#999" }}>
                      No documents in knowledge base
                    </Title>
                    <Text type="secondary">
                      Upload documents or process URLs to build your knowledge
                      base for AI chat
                    </Text>
                  </div>
                }
              />
            ) : (
              <List
                dataSource={ragDocuments}
                renderItem={(doc) => (
                  <List.Item
                    key={doc.id}
                    actions={[
                      <Tooltip title="Chat with this document">
                        <Button
                          type="primary"
                          icon={<MessageOutlined />}
                          onClick={() => {
                            handleRagDocumentSelect(doc.id);
                            setActiveTab("ai-chat");
                          }}
                        >
                          Chat
                        </Button>
                      </Tooltip>,
                      <Tooltip title="View Details">
                        <Button
                          type="text"
                          icon={<EyeOutlined />}
                          onClick={() => {
                            const fullDoc = documents.find(
                              (d) => d.id === doc.id
                            );
                            if (fullDoc) handleViewDocument(fullDoc);
                          }}
                        />
                      </Tooltip>,
                      <Tooltip title="Delete Document">
                        <Button
                          type="text"
                          danger
                          icon={<DeleteOutlined />}
                          onClick={() => handleDeleteDocument(doc.id)}
                        />
                      </Tooltip>,
                    ]}
                  >
                    <List.Item.Meta
                      avatar={getFileIcon(doc.file_type)}
                      title={
                        <div>
                          <span>{doc.filename}</span>
                          <Tag color="blue" style={{ marginLeft: 8 }}>
                            {doc.total_chunks} chunks
                          </Tag>
                        </div>
                      }
                      description={
                        <Space>
                          <Text type="secondary">
                            <ClockCircleOutlined /> Added:{" "}
                            {new Date(doc.upload_time).toLocaleDateString()}
                          </Text>
                          <Text type="secondary">Ready for AI chat</Text>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        </TabPane>

        {/* AI Chat Tab */}
        <TabPane
          tab={
            <span>
              <MessageOutlined />
              AI Chat
              {selectedRagDoc && (
                <Badge status="processing" style={{ marginLeft: 8 }} />
              )}
            </span>
          }
          key="ai-chat"
        >
          <Card
            title={
              <div>
                <MessageOutlined /> AI Document Chat
                {selectedRagDoc && (
                  <Tag color="green" style={{ marginLeft: 8 }}>
                    Chatting with: {selectedRagDoc.filename}
                  </Tag>
                )}
              </div>
            }
          >
            {/* Document Selector */}
            <div style={{ marginBottom: 16 }}>
              <Text strong>Select Document to Chat With:</Text>
              <Select
                style={{ width: "100%", marginTop: 8 }}
                placeholder="Choose a document from your knowledge base..."
                value={selectedRagDoc?.id}
                onChange={handleRagDocumentSelect}
                loading={ragDocuments.length === 0}
              >
                {ragDocuments.map((doc) => (
                  <Option key={doc.id} value={doc.id}>
                    <div style={{ display: "flex", alignItems: "center" }}>
                      {getFileIcon(doc.file_type)}
                      <span style={{ marginLeft: 8 }}>{doc.filename}</span>
                      <Tag size="small" style={{ marginLeft: 8 }}>
                        {doc.total_chunks} chunks
                      </Tag>
                    </div>
                  </Option>
                ))}
              </Select>
            </div>

            {selectedRagDoc ? (
              <div>
                {/* Chat Messages Area */}
                <div
                  ref={chatMessagesRef}
                  style={{
                    height: "500px",
                    overflowY: "auto",
                    border: "1px solid #d9d9d9",
                    borderRadius: "8px",
                    padding: "16px",
                    marginBottom: "16px",
                    backgroundColor: "#fafafa",
                  }}
                >
                  {chatHistory.length === 0 ? (
                    <div
                      style={{
                        textAlign: "center",
                        color: "#999",
                        paddingTop: "100px",
                        display: "flex",
                        flexDirection: "column",
                        alignItems: "center",
                      }}
                    >
                      <RobotOutlined
                        style={{
                          fontSize: "48px",
                          marginBottom: "16px",
                          color: "#52c41a",
                        }}
                      />
                      <Title level={4} style={{ color: "#999" }}>
                        Start chatting with "{selectedRagDoc.filename}"
                      </Title>
                      <Text type="secondary">
                        I'll answer questions based only on the document content
                      </Text>
                    </div>
                  ) : (
                    <div
                      style={{
                        display: "flex",
                        flexDirection: "column",
                        gap: "16px",
                      }}
                    >
                      {chatHistory.map((chat, index) => (
                        <div key={index}>
                          {/* User Message */}
                          <div
                            style={{
                              display: "flex",
                              justifyContent: "flex-end",
                              marginBottom: "8px",
                            }}
                          >
                            <div
                              style={{
                                display: "flex",
                                alignItems: "flex-end",
                                flexDirection: "row-reverse",
                              }}
                            >
                              <Avatar
                                size="small"
                                icon={<UserOutlined />}
                                style={{
                                  backgroundColor: "#1890ff",
                                  marginLeft: "8px",
                                }}
                              />
                              <div
                                style={{
                                  backgroundColor: "#1890ff",
                                  color: "white",
                                  padding: "12px 16px",
                                  borderRadius: "18px 18px 4px 18px",
                                  maxWidth: "70%",
                                  wordBreak: "break-word",
                                  fontSize: "14px",
                                }}
                              >
                                {chat.question}
                              </div>
                            </div>
                          </div>

                          {/* AI Response */}
                          <div
                            style={{
                              display: "flex",
                              alignItems: "flex-end",
                              marginBottom: "8px",
                            }}
                          >
                            <Avatar
                              size="small"
                              icon={<RobotOutlined />}
                              style={{
                                backgroundColor: "#52c41a",
                                marginRight: "8px",
                              }}
                            />
                            <div style={{ flex: 1, maxWidth: "70%" }}>
                              <div
                                style={{
                                  backgroundColor: "white",
                                  padding: "12px 16px",
                                  borderRadius: "18px 18px 18px 4px",
                                  border: "1px solid #e8e8e8",
                                  wordBreak: "break-word",
                                  fontSize: "14px",
                                  lineHeight: "1.5",
                                }}
                              >
                                {formatAIResponse(chat.answer)}
                              </div>
                              <div
                                style={{
                                  fontSize: "12px",
                                  color: "#999",
                                  marginTop: "4px",
                                  paddingLeft: "16px",
                                  display: "flex",
                                  alignItems: "center",
                                  gap: "8px",
                                }}
                              >
                                <Tag
                                  size="small"
                                  color={
                                    chat.confidence > 0.7
                                      ? "green"
                                      : chat.confidence > 0.4
                                      ? "orange"
                                      : "red"
                                  }
                                >
                                  {(chat.confidence * 100).toFixed(0)}%
                                  confidence
                                </Tag>
                                <span>
                                  {chat.timestamp.toLocaleTimeString()}
                                </span>
                              </div>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Question Input Area */}
                <div
                  style={{
                    display: "flex",
                    gap: "12px",
                    alignItems: "flex-end",
                  }}
                >
                  <div style={{ flex: 1 }}>
                    <TextArea
                      placeholder="Ask a question about the document... (Press Enter to send, Shift+Enter for new line)"
                      value={currentQuestion}
                      onChange={(e) => setCurrentQuestion(e.target.value)}
                      onPressEnter={(e) => {
                        if (!e.shiftKey && currentQuestion.trim()) {
                          e.preventDefault();
                          askDocumentQuestion(currentQuestion);
                        }
                      }}
                      rows={3}
                      disabled={askingQuestion}
                      style={{ resize: "none" }}
                    />
                  </div>
                  <div
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      gap: "8px",
                    }}
                  >
                    <Button
                      type="primary"
                      icon={<SendOutlined />}
                      onClick={() => askDocumentQuestion(currentQuestion)}
                      loading={askingQuestion}
                      disabled={!currentQuestion.trim() || askingQuestion}
                      size="large"
                    >
                      Send
                    </Button>
                    <Button
                      icon={<ClearOutlined />}
                      onClick={clearChatHistory}
                      disabled={chatHistory.length === 0}
                      title="Clear chat history"
                    >
                      Clear
                    </Button>
                  </div>
                </div>

                {/* Chat Instructions */}
                <Alert
                  message="Document-based AI Chat"
                  description="Ask specific questions about the document content. The AI will provide answers based solely on the uploaded document and clearly indicate when information isn't available in the document."
                  type="info"
                  showIcon
                  style={{ marginTop: 16 }}
                />
              </div>
            ) : (
              <Empty
                image={Empty.PRESENTED_IMAGE_SIMPLE}
                description={
                  <div>
                    <Title level={4} style={{ color: "#999" }}>
                      Select a document to start chatting
                    </Title>
                    <Text type="secondary">
                      Choose a document from your knowledge base above to begin
                      the conversation
                    </Text>
                  </div>
                }
              />
            )}
          </Card>
        </TabPane>
      </Tabs>

      {/* Document Details Modal */}
      <Modal
        title={
          <Space>
            <BulbOutlined />
            Document Analysis - {selectedDocument?.filename}
          </Space>
        }
        open={detailModalVisible}
        onCancel={() => setDetailModalVisible(false)}
        width={800}
        footer={[
          <Button key="summary" onClick={() => setSummaryModalVisible(true)}>
            Generate Custom Summary
          </Button>,
          <Button key="close" onClick={() => setDetailModalVisible(false)}>
            Close
          </Button>,
        ]}
      >
        {selectedDocument && (
          <Space direction="vertical" size="large" style={{ width: "100%" }}>
            {/* Document Info */}
            <Card title="Document Information" size="small">
              <Space
                direction="vertical"
                size="small"
                style={{ width: "100%" }}
              >
                <div>
                  <Text strong>File Name:</Text> {selectedDocument.filename}
                </div>
                <div>
                  <Text strong>File Size:</Text>{" "}
                  {formatFileSize(selectedDocument.fileSize)}
                </div>
                <div>
                  <Text strong>Upload Time:</Text>{" "}
                  {new Date(selectedDocument.uploadedAt).toLocaleString()}
                </div>
                <div>
                  <Text strong>File Type:</Text> {selectedDocument.fileType}
                </div>
                <div>
                  <Text strong>Word Count:</Text>{" "}
                  {selectedDocument.analysis.wordCount}
                </div>
              </Space>
            </Card>

            {/* Summary */}
            <Card title="AI Summary" size="small">
              <Paragraph>
                {selectedDocument.analysis.summary || "No summary available"}
              </Paragraph>
            </Card>

            {/* Tasks */}
            {selectedDocument.analysis.actionItems &&
              selectedDocument.analysis.actionItems.length > 0 && (
                <Card
                  title={`Extracted Tasks (${selectedDocument.analysis.actionItems.length})`}
                  size="small"
                >
                  <List
                    dataSource={selectedDocument.analysis.actionItems}
                    renderItem={(task) => (
                      <List.Item>
                        <List.Item.Meta
                          avatar={
                            <CheckCircleOutlined style={{ color: "#52c41a" }} />
                          }
                          title={
                            typeof task === "string"
                              ? task
                              : task.title || task.text
                          }
                          description={
                            typeof task === "string" ? null : (
                              <Space direction="vertical" size="small">
                                <Text>{task.description || task.text}</Text>
                                <Tag color="blue">
                                  {task.priority || "medium"}
                                </Tag>
                              </Space>
                            )
                          }
                        />
                      </List.Item>
                    )}
                  />
                </Card>
              )}

            {/* Key Points */}
            {selectedDocument.analysis.keyPoints &&
              selectedDocument.analysis.keyPoints.length > 0 && (
                <Card title="Key Points" size="small">
                  <List
                    dataSource={selectedDocument.analysis.keyPoints}
                    renderItem={(point) => (
                      <List.Item>
                        <Text>• {point}</Text>
                      </List.Item>
                    )}
                  />
                </Card>
              )}

            {/* Content Preview */}
            <Card title="Content Preview" size="small">
              <Paragraph
                ellipsis={{ rows: 10, expandable: true, symbol: "more" }}
                style={{
                  backgroundColor: "#f5f5f5",
                  padding: "12px",
                  borderRadius: "4px",
                  whiteSpace: "pre-wrap",
                }}
              >
                {selectedDocument.extractedText}
              </Paragraph>
            </Card>
          </Space>
        )}
      </Modal>

      {/* Custom Summary Modal */}
      <Modal
        title="Generate Custom Summary"
        open={summaryModalVisible}
        onCancel={() => setSummaryModalVisible(false)}
        onOk={handleGenerateCustomSummary}
        confirmLoading={loading}
        width={600}
      >
        <Space direction="vertical" style={{ width: "100%" }}>
          <div>
            <Text strong>Summary Type:</Text>
            <Select
              value={summaryOptions.summaryType}
              onChange={(value) =>
                setSummaryOptions({ ...summaryOptions, summaryType: value })
              }
              style={{ width: "100%", marginTop: 8 }}
            >
              <Option value="brief">Brief (2-3 sentences)</Option>
              <Option value="detailed">Detailed (1-2 paragraphs)</Option>
              <Option value="bullet_points">Bullet Points</Option>
              <Option value="academic">Academic Style</Option>
            </Select>
          </div>

          <div>
            <Text strong>Focus Areas (optional):</Text>
            <TextArea
              placeholder="Enter specific topics or areas you want the summary to focus on..."
              value={customSummary}
              onChange={(e) => setCustomSummary(e.target.value)}
              rows={3}
              style={{ marginTop: 8 }}
            />
          </div>

          <Alert
            message="Custom summaries help you extract specific information from documents based on your needs."
            type="info"
            showIcon
          />
        </Space>
      </Modal>
    </div>
  );
};

export default DocumentProcessor;
