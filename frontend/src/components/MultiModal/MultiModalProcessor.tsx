import React, { useState, useCallback } from "react";
import {
  Card,
  Typography,
  Row,
  Col,
  Space,
  Button,
  Tag,
  Alert,
  Timeline,
  Divider,
  Spin,
  Tooltip,
  Badge,
  Progress,
  Modal,
  notification,
} from "antd";
import {
  RobotOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  UserOutlined,
  CalendarOutlined,
  BulbOutlined,
  ThunderboltOutlined,
  FileTextOutlined,
  PlayCircleOutlined,
  PauseOutlined,
  ExclamationCircleOutlined,
} from "@ant-design/icons";
import ImageUpload from "./ImageUpload";
import VoiceRecorder from "./VoiceRecorder";
import {
  multiModalService,
  type MultiModalInput,
  type ProcessedMultiModal,
  type ImageInput,
  type VoiceInput,
  type SuggestedAction,
  type ExtractedEntity,
} from "../../services/multiModalService";
import styles from "./MultiModalProcessor.module.css";

const { Title, Text, Paragraph } = Typography;

interface MultiModalProcessorProps {
  onActionsGenerated: (actions: SuggestedAction[]) => void;
  onTaskCreated?: (taskData: any) => void;
  onEventCreated?: (eventData: any) => void;
  onReminderCreated?: (reminderData: any) => void;
  disabled?: boolean;
}

interface ProcessingStep {
  id: string;
  title: string;
  status: "pending" | "processing" | "completed" | "error";
  description: string;
  duration?: number;
}

const MultiModalProcessor: React.FC<MultiModalProcessorProps> = ({
  onActionsGenerated,
  onTaskCreated,
  onEventCreated,
  onReminderCreated,
  disabled = false,
}) => {
  const [currentInput, setCurrentInput] = useState<MultiModalInput>({
    timestamp: new Date(),
  });
  const [processedResult, setProcessedResult] =
    useState<ProcessedMultiModal | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingSteps, setProcessingSteps] = useState<ProcessingStep[]>([]);
  const [selectedActions, setSelectedActions] = useState<Set<number>>(
    new Set()
  );
  const [showResults, setShowResults] = useState(false);

  // Handle image processed
  const handleImageProcessed = useCallback(
    (imageInput: ImageInput) => {
      setCurrentInput((prev) => ({
        ...prev,
        image: imageInput,
        timestamp: new Date(),
      }));

      // Auto-process if we have enough input
      if (imageInput.extractedText && imageInput.extractedText.length > 10) {
        processMultiModalInput({
          ...currentInput,
          image: imageInput,
          timestamp: new Date(),
        });
      }
    },
    [currentInput]
  );

  // Handle voice processed
  const handleVoiceProcessed = useCallback(
    (voiceInput: VoiceInput) => {
      const updatedInput = {
        ...currentInput,
        voice: voiceInput,
        timestamp: new Date(),
      };

      setCurrentInput(updatedInput);

      // Auto-process if we have voice with transcript
      if (voiceInput.transcript && voiceInput.transcript.length > 3) {
        processMultiModalInput(updatedInput);
      }
    },
    [currentInput]
  );

  // Process multi-modal input
  const processMultiModalInput = useCallback(
    async (input: MultiModalInput) => {
      if (disabled || isProcessing) return;

      setIsProcessing(true);
      setShowResults(false);

      // Initialize processing steps
      const steps: ProcessingStep[] = [
        {
          id: "analyze",
          title: "Analyzing Input",
          status: "processing",
          description: "Examining image, voice, and text content...",
        },
        {
          id: "extract",
          title: "Extracting Information",
          status: "pending",
          description: "Finding dates, tasks, people, and events...",
        },
        {
          id: "classify",
          title: "Classifying Document",
          status: "pending",
          description: "Determining document type and context...",
        },
        {
          id: "generate",
          title: "Generating Actions",
          status: "pending",
          description: "Creating smart suggestions and tasks...",
        },
      ];

      setProcessingSteps(steps);

      try {
        // Step 1: Analyze
        await new Promise((resolve) => setTimeout(resolve, 1500));
        setProcessingSteps((prev) =>
          prev.map((step) =>
            step.id === "analyze"
              ? { ...step, status: "completed", duration: 1500 }
              : step.id === "extract"
              ? { ...step, status: "processing" }
              : step
          )
        );

        // Step 2: Extract
        await new Promise((resolve) => setTimeout(resolve, 2000));
        setProcessingSteps((prev) =>
          prev.map((step) =>
            step.id === "extract"
              ? { ...step, status: "completed", duration: 2000 }
              : step.id === "classify"
              ? { ...step, status: "processing" }
              : step
          )
        );

        // Step 3: Classify
        await new Promise((resolve) => setTimeout(resolve, 1000));
        setProcessingSteps((prev) =>
          prev.map((step) =>
            step.id === "classify"
              ? { ...step, status: "completed", duration: 1000 }
              : step.id === "generate"
              ? { ...step, status: "processing" }
              : step
          )
        );

        // Step 4: Process with AI service
        const result = await multiModalService.processMultiModal(input);

        setProcessingSteps((prev) =>
          prev.map((step) =>
            step.id === "generate"
              ? {
                  ...step,
                  status: "completed",
                  duration: result.processingTime,
                }
              : step
          )
        );

        setProcessedResult(result);
        onActionsGenerated(result.suggestedActions);
        setShowResults(true);

        // Show success notification
        notification.success({
          message: "Multi-Modal Processing Complete",
          description: `Found ${result.extractedEntities.length} entities and generated ${result.suggestedActions.length} smart suggestions.`,
          placement: "topRight",
          duration: 4,
        });
      } catch (error) {
        console.error("Multi-modal processing failed:", error);

        setProcessingSteps((prev) =>
          prev.map((step) => ({
            ...step,
            status: step.status === "processing" ? "error" : step.status,
          }))
        );

        notification.error({
          message: "Processing Failed",
          description: "Failed to process your input. Please try again.",
          placement: "topRight",
        });
      } finally {
        setIsProcessing(false);
      }
    },
    [disabled, isProcessing, onActionsGenerated]
  );

  // Execute selected actions
  const executeActions = useCallback(async () => {
    if (!processedResult || selectedActions.size === 0) return;

    const actionsToExecute = processedResult.suggestedActions.filter(
      (_, index) => selectedActions.has(index)
    );

    for (const action of actionsToExecute) {
      try {
        switch (action.type) {
          case "create_task":
            onTaskCreated?.(action.data);
            break;
          case "create_event":
            onEventCreated?.(action.data);
            break;
          case "set_reminder":
            onReminderCreated?.(action.data);
            break;
          case "schedule_meeting":
            onEventCreated?.(action.data);
            break;
        }
      } catch (error) {
        console.error(`Failed to execute action ${action.type}:`, error);
      }
    }

    notification.success({
      message: "Actions Executed",
      description: `Successfully executed ${actionsToExecute.length} actions.`,
      placement: "topRight",
    });

    // Clear selections
    setSelectedActions(new Set());
  }, [
    processedResult,
    selectedActions,
    onTaskCreated,
    onEventCreated,
    onReminderCreated,
  ]);

  // Toggle action selection
  const toggleActionSelection = (index: number) => {
    setSelectedActions((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(index)) {
        newSet.delete(index);
      } else {
        newSet.add(index);
      }
      return newSet;
    });
  };

  // Clear all input
  const clearAll = () => {
    setCurrentInput({ timestamp: new Date() });
    setProcessedResult(null);
    setSelectedActions(new Set());
    setShowResults(false);
    setProcessingSteps([]);
  };

  // Get entity icon
  const getEntityIcon = (type: string) => {
    switch (type) {
      case "date":
      case "time":
        return <CalendarOutlined />;
      case "person":
        return <UserOutlined />;
      case "task":
        return <CheckCircleOutlined />;
      case "event":
        return <ClockCircleOutlined />;
      default:
        return <FileTextOutlined />;
    }
  };

  // Get entity color
  const getEntityColor = (type: string) => {
    switch (type) {
      case "date":
        return "blue";
      case "time":
        return "cyan";
      case "person":
        return "green";
      case "task":
        return "orange";
      case "event":
        return "purple";
      default:
        return "default";
    }
  };

  // Get action icon
  const getActionIcon = (type: string) => {
    switch (type) {
      case "create_task":
        return <CheckCircleOutlined />;
      case "create_event":
      case "schedule_meeting":
        return <CalendarOutlined />;
      case "set_reminder":
        return <ClockCircleOutlined />;
      default:
        return <BulbOutlined />;
    }
  };

  // Manual processing trigger
  const triggerProcessing = () => {
    if (
      currentInput.image?.extractedText ||
      currentInput.voice?.transcript ||
      currentInput.text
    ) {
      processMultiModalInput(currentInput);
    }
  };

  return (
    <div className={styles.multiModalProcessor}>
      <Card className={styles.mainCard}>
        <div className={styles.header}>
          <Title level={3}>
            <RobotOutlined /> Multi-Modal Document Processor
          </Title>
          <Paragraph type="secondary">
            Combine images, voice commands, and text to automatically create
            tasks, events, and reminders. Upload a document, add voice
            instructions, and let AURA do the rest.
          </Paragraph>
        </div>

        <Row gutter={[24, 24]}>
          {/* Input Section */}
          <Col xs={24} lg={12}>
            <div className={styles.inputSection}>
              <Title level={4}>Input Sources</Title>

              <ImageUpload
                onImageProcessed={handleImageProcessed}
                disabled={disabled || isProcessing}
              />

              <VoiceRecorder
                onVoiceProcessed={handleVoiceProcessed}
                disabled={disabled || isProcessing}
              />

              {/* Manual Process Button */}
              {(currentInput.image?.extractedText ||
                currentInput.voice?.transcript) &&
                !isProcessing && (
                  <div className={styles.processButton}>
                    <Button
                      type="primary"
                      size="large"
                      icon={<ThunderboltOutlined />}
                      onClick={triggerProcessing}
                      block
                      className={styles.processBtn}
                    >
                      Process Multi-Modal Input
                    </Button>
                  </div>
                )}

              {/* Clear Button */}
              {(currentInput.image || currentInput.voice) && (
                <div className={styles.clearButton}>
                  <Button onClick={clearAll} type="text" danger>
                    Clear All Input
                  </Button>
                </div>
              )}
            </div>
          </Col>

          {/* Processing & Results Section */}
          <Col xs={24} lg={12}>
            <div className={styles.resultsSection}>
              <Title level={4}>AI Analysis & Actions</Title>

              {/* Processing Steps */}
              {isProcessing && (
                <Card className={styles.processingCard}>
                  <Title level={5}>
                    <Spin /> Processing Your Input...
                  </Title>
                  <Timeline>
                    {processingSteps.map((step) => (
                      <Timeline.Item
                        key={step.id}
                        dot={
                          step.status === "completed" ? (
                            <CheckCircleOutlined style={{ color: "#52c41a" }} />
                          ) : step.status === "processing" ? (
                            <Spin size="small" />
                          ) : step.status === "error" ? (
                            <ExclamationCircleOutlined
                              style={{ color: "#ff4d4f" }}
                            />
                          ) : (
                            <ClockCircleOutlined style={{ color: "#d9d9d9" }} />
                          )
                        }
                        color={
                          step.status === "completed"
                            ? "green"
                            : step.status === "processing"
                            ? "blue"
                            : step.status === "error"
                            ? "red"
                            : "gray"
                        }
                      >
                        <div>
                          <Text strong>{step.title}</Text>
                          <br />
                          <Text type="secondary">{step.description}</Text>
                          {step.duration && (
                            <Text
                              type="secondary"
                              style={{ display: "block", marginTop: "4px" }}
                            >
                              Completed in {step.duration}ms
                            </Text>
                          )}
                        </div>
                      </Timeline.Item>
                    ))}
                  </Timeline>
                </Card>
              )}

              {/* Results Display */}
              {processedResult && showResults && (
                <div className={styles.results}>
                  {/* Document Classification */}
                  <Card size="small" className={styles.classificationCard}>
                    <div className={styles.documentType}>
                      <Tag
                        color={
                          processedResult.documentType.confidence > 0.7
                            ? "green"
                            : "orange"
                        }
                        className={styles.typeTag}
                      >
                        {processedResult.documentType.type
                          .replace("_", " ")
                          .toUpperCase()}
                      </Tag>
                      <Text type="secondary">
                        {Math.round(
                          processedResult.documentType.confidence * 100
                        )}
                        % confidence
                      </Text>
                    </div>
                  </Card>

                  {/* Extracted Entities */}
                  {processedResult.extractedEntities.length > 0 && (
                    <Card size="small" className={styles.entitiesCard}>
                      <Title level={5}>
                        <BulbOutlined /> Extracted Information
                      </Title>
                      <div className={styles.entitiesList}>
                        {processedResult.extractedEntities.map(
                          (entity, index) => (
                            <Tooltip
                              key={index}
                              title={`${entity.source} • ${Math.round(
                                entity.confidence * 100
                              )}% confidence • ${
                                entity.context || "No context"
                              }`}
                            >
                              <Tag
                                color={getEntityColor(entity.type)}
                                className={styles.entityTag}
                                icon={getEntityIcon(entity.type)}
                              >
                                {entity.value}
                              </Tag>
                            </Tooltip>
                          )
                        )}
                      </div>
                    </Card>
                  )}

                  {/* Suggested Actions */}
                  {processedResult.suggestedActions.length > 0 && (
                    <Card className={styles.actionsCard}>
                      <div className={styles.actionsHeader}>
                        <Title level={5}>
                          <ThunderboltOutlined /> Smart Suggestions
                        </Title>
                        <Text type="secondary">
                          {processedResult.suggestedActions.length} actions
                          suggested
                        </Text>
                      </div>

                      <div className={styles.actionsList}>
                        {processedResult.suggestedActions.map(
                          (action, index) => (
                            <Card
                              key={index}
                              size="small"
                              className={`${styles.actionCard} ${
                                selectedActions.has(index)
                                  ? styles.selected
                                  : ""
                              }`}
                              onClick={() => toggleActionSelection(index)}
                            >
                              <div className={styles.actionContent}>
                                <div className={styles.actionHeader}>
                                  <Space>
                                    {getActionIcon(action.type)}
                                    <Text strong>{action.title}</Text>
                                    <Badge
                                      count={Math.round(
                                        action.confidence * 100
                                      )}
                                      style={{ backgroundColor: "#52c41a" }}
                                    />
                                  </Space>
                                  {action.autoExecutable && (
                                    <Tag color="green" size="small">
                                      Auto
                                    </Tag>
                                  )}
                                </div>

                                <Text
                                  type="secondary"
                                  className={styles.actionDescription}
                                >
                                  {action.description}
                                </Text>

                                {/* Preview action data */}
                                {action.data && (
                                  <div className={styles.actionPreview}>
                                    {action.data.title && (
                                      <Text>Title: {action.data.title}</Text>
                                    )}
                                    {action.data.date && (
                                      <Text>Date: {action.data.date}</Text>
                                    )}
                                    {action.data.time && (
                                      <Text>Time: {action.data.time}</Text>
                                    )}
                                  </div>
                                )}
                              </div>
                            </Card>
                          )
                        )}
                      </div>

                      {/* Execute Actions */}
                      {selectedActions.size > 0 && (
                        <div className={styles.executeActions}>
                          <Divider />
                          <Space>
                            <Button
                              type="primary"
                              icon={<PlayCircleOutlined />}
                              onClick={executeActions}
                              size="large"
                            >
                              Execute {selectedActions.size} Actions
                            </Button>
                            <Button
                              onClick={() => setSelectedActions(new Set())}
                              icon={<PauseOutlined />}
                            >
                              Clear Selection
                            </Button>
                          </Space>
                        </div>
                      )}
                    </Card>
                  )}

                  {/* Processing Stats */}
                  <Card size="small" className={styles.statsCard}>
                    <Space split={<Divider type="vertical" />}>
                      <Text type="secondary">
                        Processed in {processedResult.processingTime}ms
                      </Text>
                      <Text type="secondary">
                        {processedResult.extractedEntities.length} entities
                      </Text>
                      <Text type="secondary">
                        {processedResult.suggestedActions.length} suggestions
                      </Text>
                    </Space>
                  </Card>
                </div>
              )}

              {/* Empty State */}
              {!currentInput.image && !currentInput.voice && !isProcessing && (
                <div className={styles.emptyState}>
                  <RobotOutlined className={styles.emptyIcon} />
                  <Title level={4}>Ready to Process</Title>
                  <Text type="secondary">
                    Upload a document or record voice commands to get started
                  </Text>
                </div>
              )}
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default MultiModalProcessor;
