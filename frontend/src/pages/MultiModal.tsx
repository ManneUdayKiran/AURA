// This page has been removed. MultiModalProcessor is now integrated into Tasks.
import React, { useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import {
  Card,
  Typography,
  Row,
  Col,
  Space,
  Button,
  Alert,
  Statistic,
  Timeline,
  Tag,
  notification,
  Progress,
  Divider,
} from "antd";
import {
  RobotOutlined,
  FileImageOutlined,
  AudioOutlined,
  ThunderboltOutlined,
  CheckCircleOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
  ArrowRightOutlined,
  BulbOutlined,
  StarOutlined,
} from "@ant-design/icons";
import MultiModalProcessor from "../components/MultiModal/MultiModalProcessor";
import MultiModalDemo from "../components/MultiModal/MultiModalDemo";
import TaskAutoCreationService from "../services/taskAutoCreationService";
import { taskService } from "../services/taskService";
import type { SuggestedAction } from "../services/multiModalService";
import styles from "./MultiModal.module.css";

const { Title, Text, Paragraph } = Typography;

interface ProcessingStats {
  totalProcessed: number;
  tasksCreated: number;
  eventsCreated: number;
  remindersCreated: number;
  averageConfidence: number;
}

const MultiModal: React.FC = () => {
  const navigate = useNavigate();
  const [processingStats, setProcessingStats] = useState<ProcessingStats>({
    totalProcessed: 0,
    tasksCreated: 0,
    eventsCreated: 0,
    remindersCreated: 0,
    averageConfidence: 0,
  });
  const [recentActions, setRecentActions] = useState<
    Array<{
      action: SuggestedAction;
      timestamp: Date;
      status: "success" | "failed";
    }>
  >([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [showDemo, setShowDemo] = useState(false);

  // Handle multi-modal actions
  const handleActionsGenerated = useCallback(
    async (actions: SuggestedAction[]) => {
      if (actions.length === 0) return;

      setIsProcessing(true);

      try {
        // Calculate average confidence
        const avgConfidence =
          actions.reduce((sum, action) => sum + action.confidence, 0) /
          actions.length;

        // Update stats
        setProcessingStats((prev) => ({
          ...prev,
          totalProcessed: prev.totalProcessed + 1,
          averageConfidence:
            (prev.averageConfidence * prev.totalProcessed + avgConfidence) /
            (prev.totalProcessed + 1),
        }));

        // Auto-execute high-confidence actions
        const highConfidenceActions = actions.filter(
          (action) => action.confidence > 0.8 && action.autoExecutable
        );

        if (highConfidenceActions.length > 0) {
          const result = await TaskAutoCreationService.createTasksFromActions(
            highConfidenceActions
          );

          if (result.success) {
            notification.success({
              message: "Auto-Execution Complete!",
              description: `Successfully executed ${highConfidenceActions.length} high-confidence actions.`,
              placement: "topRight",
              duration: 5,
            });

            // Update processing stats
            setProcessingStats((prev) => ({
              ...prev,
              tasksCreated: prev.tasksCreated + result.created.length,
            }));
          }
        }

        // Add to recent actions
        const newRecentActions = actions.map((action) => ({
          action,
          timestamp: new Date(),
          status: "success" as const,
        }));

        setRecentActions((prev) => [...newRecentActions, ...prev].slice(0, 10)); // Keep last 10

        notification.info({
          message: "Multi-Modal Analysis Complete",
          description: `Found ${actions.length} suggestions${
            highConfidenceActions.length > 0
              ? `, auto-executed ${highConfidenceActions.length}`
              : ""
          }.`,
          placement: "topRight",
        });
      } catch (error) {
        console.error("Failed to process actions:", error);
        notification.error({
          message: "Processing Failed",
          description: "Failed to process some actions. Please try again.",
          placement: "topRight",
        });
      } finally {
        setIsProcessing(false);
      }
    },
    []
  );

  // Handle individual task creation
  const handleTaskCreated = useCallback(async (taskData: any) => {
    try {
      const task = await taskService.createTask({
        title: taskData.title || "Multi-Modal Task",
        description: taskData.description || "",
        priority: taskData.priority || "medium",
        status: "pending",
        dueDate: taskData.dueDate || new Date().toISOString().split("T")[0],
      });

      setProcessingStats((prev) => ({
        ...prev,
        tasksCreated: prev.tasksCreated + 1,
      }));

      notification.success({
        message: "Task Created",
        description: `"${task.title}" has been added to your task list.`,
        placement: "topRight",
      });
    } catch (error) {
      console.error("Failed to create task:", error);
      notification.error({
        message: "Task Creation Failed",
        description: "Failed to create task. Please try again.",
        placement: "topRight",
      });
    }
  }, []);

  // Handle event creation (create as task for now)
  const handleEventCreated = useCallback(async (eventData: any) => {
    try {
      const task = await taskService.createTask({
        title: `📅 ${eventData.title || "Event"}`,
        description: `Event: ${eventData.description || ""}\nDate: ${
          eventData.date || ""
        }\nTime: ${eventData.time || ""}`,
        priority: "medium",
        status: "pending",
        dueDate: eventData.date || new Date().toISOString().split("T")[0],
      });

      setProcessingStats((prev) => ({
        ...prev,
        eventsCreated: prev.eventsCreated + 1,
      }));

      notification.success({
        message: "Event Scheduled",
        description: `"${eventData.title}" has been added as a calendar task.`,
        placement: "topRight",
      });
    } catch (error) {
      console.error("Failed to create event:", error);
      notification.error({
        message: "Event Creation Failed",
        description: "Failed to create event. Please try again.",
        placement: "topRight",
      });
    }
  }, []);

  // Handle reminder creation
  const handleReminderCreated = useCallback(async (reminderData: any) => {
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

      setProcessingStats((prev) => ({
        ...prev,
        remindersCreated: prev.remindersCreated + 1,
      }));

      notification.success({
        message: "Reminder Set",
        description: `"${reminderData.title}" reminder has been created.`,
        placement: "topRight",
      });
    } catch (error) {
      console.error("Failed to create reminder:", error);
      notification.error({
        message: "Reminder Creation Failed",
        description: "Failed to create reminder. Please try again.",
        placement: "topRight",
      });
    }
  }, []);

  return (
    <div className={styles.multiModalPage}>
      {/* Hero Section */}
      <div className={styles.heroSection}>
        <Row justify="center">
          <Col xs={24} md={20} lg={16}>
            <Card className={styles.heroCard}>
              <div className={styles.heroContent}>
                <RobotOutlined className={styles.heroIcon} />
                <Title level={1} className={styles.heroTitle}>
                  Multi-Modal Document Processor
                </Title>
                <Paragraph className={styles.heroDescription}>
                  Upload documents, screenshots, or images, add voice commands,
                  and let AURA's AI automatically extract tasks, events, and
                  reminders. Experience the future of productivity management.
                </Paragraph>

                <div className={styles.heroActions}>
                  <Button
                    type="default"
                    size="large"
                    icon={<BulbOutlined />}
                    onClick={() => setShowDemo(true)}
                    className={styles.demoButton}
                  >
                    How It Works
                  </Button>
                </div>

                <Row gutter={[24, 24]} className={styles.featureGrid}>
                  <Col xs={24} sm={8}>
                    <div className={styles.featureCard}>
                      <FileImageOutlined className={styles.featureIcon} />
                      <Title level={4}>Smart OCR</Title>
                      <Text>
                        Extract text from any document or screenshot with high
                        accuracy
                      </Text>
                    </div>
                  </Col>
                  <Col xs={24} sm={8}>
                    <div className={styles.featureCard}>
                      <AudioOutlined className={styles.featureIcon} />
                      <Title level={4}>Voice Commands</Title>
                      <Text>
                        Add voice instructions to guide the AI processing
                      </Text>
                    </div>
                  </Col>
                  <Col xs={24} sm={8}>
                    <div className={styles.featureCard}>
                      <ThunderboltOutlined className={styles.featureIcon} />
                      <Title level={4}>Auto Actions</Title>
                      <Text>
                        Automatically create tasks, events, and reminders
                      </Text>
                    </div>
                  </Col>
                </Row>
              </div>
            </Card>
          </Col>
        </Row>
      </div>

      {/* Stats Section */}
      {processingStats.totalProcessed > 0 && (
        <Row justify="center" style={{ marginBottom: "32px" }}>
          <Col xs={24} md={20} lg={16}>
            <Card className={styles.statsCard}>
              <Title
                level={3}
                style={{ textAlign: "center", marginBottom: "24px" }}
              >
                <StarOutlined /> Processing Statistics
              </Title>
              <Row gutter={[16, 16]}>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Documents Processed"
                    value={processingStats.totalProcessed}
                    prefix={<FileImageOutlined />}
                  />
                </Col>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Tasks Created"
                    value={processingStats.tasksCreated}
                    prefix={<CheckCircleOutlined />}
                  />
                </Col>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Events Scheduled"
                    value={processingStats.eventsCreated}
                    prefix={<CalendarOutlined />}
                  />
                </Col>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Avg. Confidence"
                    value={Math.round(processingStats.averageConfidence * 100)}
                    suffix="%"
                    prefix={<BulbOutlined />}
                  />
                </Col>
              </Row>
            </Card>
          </Col>
        </Row>
      )}

      {/* Main Processor */}
      <Row justify="center">
        <Col xs={24} md={24} lg={20}>
          <MultiModalProcessor
            onActionsGenerated={handleActionsGenerated}
            onTaskCreated={handleTaskCreated}
            onEventCreated={handleEventCreated}
            onReminderCreated={handleReminderCreated}
            disabled={isProcessing}
          />
        </Col>
      </Row>

      {/* Recent Actions Timeline */}
      {recentActions.length > 0 && (
        <Row justify="center" style={{ marginTop: "32px" }}>
          <Col xs={24} md={20} lg={16}>
            <Card className={styles.timelineCard}>
              <Title level={3}>
                <ClockCircleOutlined /> Recent Actions
              </Title>
              <Timeline>
                {recentActions.slice(0, 5).map((item, index) => (
                  <Timeline.Item
                    key={index}
                    color={item.status === "success" ? "green" : "red"}
                    dot={
                      item.status === "success" ? (
                        <CheckCircleOutlined style={{ color: "#52c41a" }} />
                      ) : (
                        <ClockCircleOutlined style={{ color: "#ff4d4f" }} />
                      )
                    }
                  >
                    <div className={styles.timelineItem}>
                      <Text strong>{item.action.title}</Text>
                      <br />
                      <Text type="secondary">{item.action.description}</Text>
                      <br />
                      <Space>
                        <Tag
                          color={item.status === "success" ? "green" : "red"}
                        >
                          {item.status}
                        </Tag>
                        <Tag color="blue">
                          {Math.round(item.action.confidence * 100)}% confidence
                        </Tag>
                        <Text type="secondary" style={{ fontSize: "12px" }}>
                          {item.timestamp.toLocaleTimeString()}
                        </Text>
                      </Space>
                    </div>
                  </Timeline.Item>
                ))}
              </Timeline>
            </Card>
          </Col>
        </Row>
      )}

      {/* How It Works Section */}
      <Row justify="center" style={{ marginTop: "48px" }}>
        <Col xs={24} md={20} lg={16}>
          <Card className={styles.howItWorksCard}>
            <Title level={3} style={{ textAlign: "center" }}>
              <BulbOutlined /> How It Works
            </Title>

            <Row gutter={[24, 24]} style={{ marginTop: "32px" }}>
              <Col xs={24} md={8}>
                <div className={styles.stepCard}>
                  <div className={styles.stepNumber}>1</div>
                  <Title level={4}>Upload Document</Title>
                  <Text>
                    Take a photo or upload an image of meeting agendas,
                    assignments, schedules, emails, or any document with tasks.
                  </Text>
                </div>
              </Col>

              <Col xs={24} md={8}>
                <div className={styles.stepCard}>
                  <div className={styles.stepNumber}>2</div>
                  <Title level={4}>Add Voice Command</Title>
                  <Text>
                    Optionally record voice instructions like "schedule this for
                    tomorrow morning" to provide context for the AI.
                  </Text>
                </div>
              </Col>

              <Col xs={24} md={8}>
                <div className={styles.stepCard}>
                  <div className={styles.stepNumber}>3</div>
                  <Title level={4}>AI Processes & Creates</Title>
                  <Text>
                    AURA extracts dates, tasks, and people, then automatically
                    creates tasks, events, and reminders for you.
                  </Text>
                </div>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>

      {/* CTA Section */}
      <Row justify="center" style={{ marginTop: "48px", marginBottom: "48px" }}>
        <Col xs={24} md={20} lg={16}>
          <Card className={styles.ctaCard}>
            <Title level={3} style={{ textAlign: "center" }}>
              Ready to try more AI features?
            </Title>
            <Paragraph style={{ textAlign: "center", fontSize: "16px" }}>
              Explore AURA's full AI Assistant with advanced chat capabilities,
              task management, and intelligent automation.
            </Paragraph>
            <div className={styles.ctaActions}>
              <Button
                type="primary"
                size="large"
                icon={<ArrowRightOutlined />}
                onClick={() => navigate("/ai-assistant")}
                className={styles.ctaButton}
              >
                Try AI Assistant
              </Button>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Demo Modal */}
      <MultiModalDemo visible={showDemo} onClose={() => setShowDemo(false)} />
    </div>
  );
};

export default MultiModal;
