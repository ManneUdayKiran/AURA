/**
 * Smart Reminders Configuration Component
 * Provides intelligent reminder management with AI-powered personalization
 */
import React, { useState, useEffect } from "react";
import {
  Card,
  Form,
  Switch,
  InputNumber,
  Select,
  Button,
  Space,
  Divider,
  Typography,
  Row,
  Col,
  List,
  Tag,
  Badge,
  Alert,
  Modal,
  Progress,
  Tooltip,
  notification,
  Input,
} from "antd";
import {
  BellOutlined,
  SettingOutlined,
  ThunderboltOutlined,
  ClockCircleOutlined,
  BarChartOutlined,
  SendOutlined,
  ExperimentOutlined,
  CheckCircleOutlined,
  WarningOutlined,
  MessageOutlined,
  PhoneOutlined,
} from "@ant-design/icons";
import dayjs from "dayjs";
import styles from "./SmartReminders.module.css";

const { Title, Text, Paragraph } = Typography;

interface ReminderPreferences {
  user_id: string;
  preferred_channels: string[];
  quiet_hours_start: number;
  quiet_hours_end: number;
  frequency_cap: number;
  priority_threshold: number;
  smart_timing: boolean;
  location_aware: boolean;
  productivity_nudges: boolean;
  break_reminders: boolean;
}

interface SmartReminder {
  id: string;
  user_id: string;
  task_id?: string;
  reminder_type: string;
  channels: string[];
  scheduled_time: string;
  title: string;
  message: string;
  priority_level: number;
  personalization_score: number;
  context_data: Record<string, any>;
  is_sent: boolean;
  created_at?: string;
  sent_at?: string;
}

interface Analytics {
  user_id: string;
  analysis_period: string;
  productivity_insights: Record<string, any>;
  task_stats: {
    total_tasks: number;
    completed_tasks: number;
    completion_rate: number;
    overdue_tasks: number;
    avg_completion_time: string;
  };
  reminder_effectiveness: {
    estimated_effectiveness: number;
    most_effective_channel: string;
    optimal_reminder_time: string;
    response_rate: number;
  };
  recommendations: string[];
  generated_at: string;
}

const SmartReminders: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [preferences, setPreferences] = useState<ReminderPreferences | null>(
    null
  );
  const [reminders, setReminders] = useState<SmartReminder[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);

  const [reminderChannels, setReminderChannels] = useState<any[]>([]);
  const [form] = Form.useForm();
  const [analyticsVisible, setAnalyticsVisible] = useState(false);

  // Mock user ID - in real app this would come from auth context
  const userId = "user123";

  useEffect(() => {
    loadReminderConfig();
    loadReminders();
    loadAnalytics();
  }, []);

  const loadReminderConfig = async () => {
    try {
      // Load preferences
      try {
        const preferencesResponse = await fetch(
          `/api/v1/reminders/preferences/${userId}`
        );
        if (preferencesResponse.ok) {
          const preferencesData = await preferencesResponse.json();
          if (preferencesData && typeof preferencesData === "object") {
            setPreferences(preferencesData);
            form.setFieldsValue(preferencesData);
          }
        }
      } catch (error) {
        console.warn("Failed to load preferences:", error);
        // Set default preferences if loading fails
        const defaultPreferences: ReminderPreferences = {
          user_id: userId,
          preferred_channels: ["in_app"],
          quiet_hours_start: 22,
          quiet_hours_end: 8,
          frequency_cap: 5,
          priority_threshold: 3,
          smart_timing: true,
          location_aware: false,
          productivity_nudges: true,
          break_reminders: true,
        };
        setPreferences(defaultPreferences);
        form.setFieldsValue(defaultPreferences);
      }

      // Load channels
      try {
        const channelsResponse = await fetch("/api/v1/reminders/channels");
        if (channelsResponse.ok) {
          const channelsData = await channelsResponse.json();
          setReminderChannels(Array.isArray(channelsData) ? channelsData : []);
        }
      } catch (error) {
        console.warn("Failed to load reminder channels:", error);
        // Set default channels
        setReminderChannels([
          {
            channel: "in_app",
            title: "In-App",
            description: "Browser notifications",
          },
          {
            channel: "email",
            title: "Email",
            description: "Email notifications",
          },
          {
            channel: "push",
            title: "Push",
            description: "Mobile push notifications",
          },
        ]);
      }
    } catch (error) {
      console.error("Error loading reminder config:", error);
      notification.error({
        message: "Configuration Error",
        description: "Failed to load reminder configuration. Using defaults.",
      });
    }
  };

  const loadReminders = async () => {
    try {
      setLoading(true);
      const response = await fetch(
        `/api/v1/reminders/generate?user_id=${userId}`
      );

      if (response.ok) {
        const data = await response.json();
        // Ensure data is an array before setting
        if (Array.isArray(data)) {
          setReminders(data);
        } else if (data && Array.isArray(data.reminders)) {
          setReminders(data.reminders);
        } else {
          console.warn("API returned non-array data for reminders:", data);
          setReminders([]);
        }
      } else {
        console.warn(`API returned status ${response.status} for reminders`);
        setReminders([]);
      }
    } catch (error) {
      console.error("Error loading reminders:", error);
      setReminders([]); // Ensure reminders is always an array
      notification.error({
        message: "Load Error",
        description: "Failed to load smart reminders. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };

  const loadAnalytics = async () => {
    try {
      const response = await fetch(
        `/api/v1/reminders/analytics/${userId}?days=7`
      );
      if (response.ok) {
        const data = await response.json();
        if (data && typeof data === "object") {
          setAnalytics(data);
        }
      }
    } catch (error) {
      console.error("Error loading analytics:", error);
      // Set default analytics structure to prevent undefined errors
      setAnalytics({
        user_id: userId,
        analysis_period: "7d",
        productivity_insights: {},
        task_stats: {
          total_tasks: 0,
          completed_tasks: 0,
          completion_rate: 0,
          overdue_tasks: 0,
          avg_completion_time: "0h",
        },
        reminder_effectiveness: {
          estimated_effectiveness: 0,
          most_effective_channel: "in_app",
          optimal_reminder_time: "9:00 AM",
          response_rate: 0,
        },
        recommendations: [],
        generated_at: new Date().toISOString(),
      });
    }
  };

  const updatePreferences = async (values: Partial<ReminderPreferences>) => {
    try {
      setLoading(true);
      const response = await fetch(`/api/v1/reminders/preferences/${userId}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(values),
      });

      if (response.ok) {
        const data = await response.json();
        setPreferences(data.preferences);
        notification.success({
          message: "Settings Updated",
          description: "Your reminder preferences have been saved",
        });

        // Reload reminders with new settings
        loadReminders();
      } else {
        throw new Error("Failed to update preferences");
      }
    } catch (error) {
      console.error("Error updating preferences:", error);
      notification.error({
        message: "Update Error",
        description: "Failed to update reminder preferences",
      });
    } finally {
      setLoading(false);
    }
  };

  const sendTestReminder = async (channel: string) => {
    try {
      const response = await fetch(
        `/api/v1/reminders/test-reminder?user_id=${userId}&channel=${channel}`,
        { method: "POST" }
      );

      if (response.ok) {
        notification.success({
          message: "Test Reminder Sent",
          description: `Test reminder sent via ${channel}`,
        });
      } else {
        throw new Error("Failed to send test reminder");
      }
    } catch (error) {
      console.error("Error sending test reminder:", error);
      notification.error({
        message: "Test Failed",
        description: "Failed to send test reminder",
      });
    }
  };

  const sendReminder = async (reminderId: string) => {
    try {
      const response = await fetch(
        `/api/v1/reminders/send/${reminderId}?user_id=${userId}`,
        { method: "POST" }
      );

      if (response.ok) {
        notification.success({
          message: "Reminder Sent",
          description: "Reminder has been sent successfully",
        });
        loadReminders(); // Reload to update status
      } else {
        throw new Error("Failed to send reminder");
      }
    } catch (error) {
      console.error("Error sending reminder:", error);
      notification.error({
        message: "Send Error",
        description: "Failed to send reminder",
      });
    }
  };

  // SMS Functions
  const [smsModalVisible, setSmsModalVisible] = useState(false);
  const [smsTestModalVisible, setSmsTestModalVisible] = useState(false);
  const [smsLoading, setSmsLoading] = useState(false);
  const [smsMessage, setSmsMessage] = useState("");
  const [smsPhoneNumber, setSmsPhoneNumber] = useState("");
  const [smsForm] = Form.useForm();

  const testSMS = async () => {
    try {
      setSmsLoading(true);
      const token = localStorage.getItem("authToken");
      const response = await fetch("/api/v1/reminders/sms/test", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({}),
      });

      const result = await response.json();

      if (response.ok && result.success) {
        setTimeout(() => {
          notification.success({
            message: "SMS Test Successful! 🎉",
            description: `Test message sent to ${result.phone_number}`,
            duration: 6,
          });
        }, 0);
        setSmsTestModalVisible(false);
      } else {
        setTimeout(() => {
          notification.error({
            message: "SMS Test Failed",
            description: result.detail || "Failed to send test SMS",
          });
        }, 0);
      }
    } catch (error) {
      console.error("Error testing SMS:", error);
      setTimeout(() => {
        notification.error({
          message: "Error",
          description: "Failed to send test SMS",
        });
      }, 0);
    } finally {
      setSmsLoading(false);
    }
  };

  const sendCustomSMS = async () => {
    if (!smsMessage.trim()) {
      setTimeout(() => {
        notification.error({
          message: "Validation Error",
          description: "Please enter a message",
        });
      }, 0);
      return;
    }

    try {
      setSmsLoading(true);
      const token = localStorage.getItem("authToken");
      const response = await fetch("/api/v1/reminders/sms/send", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          phone_number: smsPhoneNumber || undefined,
          message: smsMessage,
          reminder_type: "custom",
        }),
      });

      const result = await response.json();

      if (response.ok && result.success) {
        setTimeout(() => {
          notification.success({
            message: "SMS Sent Successfully! 📱",
            description: `Reminder sent to ${result.phone_number}`,
          });
        }, 0);
        setSmsModalVisible(false);
        setSmsMessage("");
        setSmsPhoneNumber("");
      } else {
        setTimeout(() => {
          notification.error({
            message: "SMS Failed",
            description: result.detail || "Failed to send SMS",
          });
        }, 0);
      }
    } catch (error) {
      console.error("Error sending SMS:", error);
      setTimeout(() => {
        notification.error({
          message: "Error",
          description: "Failed to send SMS reminder",
        });
      }, 0);
    } finally {
      setSmsLoading(false);
    }
  };

  const getReminderTypeIcon = (type: string) => {
    const icons: Record<string, React.ReactNode> = {
      due_date: <ClockCircleOutlined style={{ color: "#1890ff" }} />,
      overdue: <WarningOutlined style={{ color: "#ff4d4f" }} />,
      priority_escalation: <ThunderboltOutlined style={{ color: "#fa8c16" }} />,
      productivity_nudge: <BarChartOutlined style={{ color: "#52c41a" }} />,
      focus_session: <ExperimentOutlined style={{ color: "#722ed1" }} />,
      break_reminder: <CheckCircleOutlined style={{ color: "#13c2c2" }} />,
    };
    return icons[type] || <BellOutlined />;
  };

  const getReminderTypeColor = (type: string) => {
    const colors: Record<string, string> = {
      due_date: "blue",
      overdue: "red",
      priority_escalation: "orange",
      productivity_nudge: "green",
      focus_session: "purple",
      break_reminder: "cyan",
    };
    return colors[type] || "default";
  };

  const getPriorityColor = (priority: number) => {
    if (priority >= 5) return "red";
    if (priority >= 4) return "orange";
    if (priority >= 3) return "gold";
    if (priority >= 2) return "blue";
    return "default";
  };

  const formatScheduledTime = (timeStr: string) => {
    return dayjs(timeStr).format("MMM DD, YYYY h:mm A");
  };

  return (
    <div className={styles.smartReminders}>
      <div className={styles.header}>
        <Title level={2}>
          <ThunderboltOutlined /> Smart Reminders
        </Title>
        <Paragraph>
          AI-powered reminder system that learns from your behavior patterns to
          deliver perfectly timed, personalized notifications across your
          preferred channels.
        </Paragraph>
      </div>

      <Row gutter={[24, 24]}>
        {/* Preferences Configuration */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <SettingOutlined />
                Reminder Preferences
              </Space>
            }
            loading={loading}
          >
            {preferences && (
              <Form
                form={form}
                layout="vertical"
                onFinish={updatePreferences}
                initialValues={preferences}
              >
                <Form.Item
                  label="Notification Channels"
                  name="preferred_channels"
                  tooltip="Select your preferred ways to receive reminders"
                >
                  <Select
                    mode="multiple"
                    placeholder="Choose channels"
                    options={
                      reminderChannels?.map((channel: any) => ({
                        label: (
                          <Space>
                            {channel?.title || "Unknown Channel"}
                            <Text type="secondary" style={{ fontSize: "12px" }}>
                              {channel?.description || ""}
                            </Text>
                          </Space>
                        ),
                        value: channel?.channel || channel,
                      })) || []
                    }
                  />
                </Form.Item>

                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item
                      label="Quiet Hours Start"
                      name="quiet_hours_start"
                      tooltip="Hour when notifications should pause"
                    >
                      <InputNumber
                        min={0}
                        max={23}
                        formatter={(value) => `${value}:00`}
                        style={{ width: "100%" }}
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="Quiet Hours End"
                      name="quiet_hours_end"
                      tooltip="Hour when notifications resume"
                    >
                      <InputNumber
                        min={0}
                        max={23}
                        formatter={(value) => `${value}:00`}
                        style={{ width: "100%" }}
                      />
                    </Form.Item>
                  </Col>
                </Row>

                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item
                      label="Daily Limit"
                      name="frequency_cap"
                      tooltip="Maximum reminders per day"
                    >
                      <InputNumber min={1} max={20} style={{ width: "100%" }} />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="Priority Threshold"
                      name="priority_threshold"
                      tooltip="Minimum priority level for reminders (1-5)"
                    >
                      <InputNumber min={1} max={5} style={{ width: "100%" }} />
                    </Form.Item>
                  </Col>
                </Row>

                <Form.Item name="smart_timing" valuePropName="checked">
                  <Switch />
                  <span className={styles.switchLabel}>
                    Smart Timing
                    <Tooltip title="Use AI to optimize reminder timing based on your patterns">
                      <Text type="secondary" className={styles.aiBadge}>
                        (AI-optimized)
                      </Text>
                    </Tooltip>
                  </span>
                </Form.Item>

                <Form.Item name="productivity_nudges" valuePropName="checked">
                  <Switch />
                  <span className={styles.switchLabel}>
                    Productivity Nudges
                  </span>
                </Form.Item>

                <Form.Item name="break_reminders" valuePropName="checked">
                  <Switch />
                  <span className={styles.switchLabel}>Break Reminders</span>
                </Form.Item>

                <Form.Item name="location_aware" valuePropName="checked">
                  <Switch />
                  <span className={styles.switchLabel}>
                    Location-Aware Reminders
                  </span>
                </Form.Item>

                <Space>
                  <Button type="primary" htmlType="submit" loading={loading}>
                    Save Preferences
                  </Button>

                  <Button
                    onClick={() => sendTestReminder("in_app")}
                    icon={<SendOutlined />}
                  >
                    Test Reminder
                  </Button>
                </Space>
              </Form>
            )}
          </Card>
        </Col>

        {/* Analytics */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <BarChartOutlined />
                Reminder Analytics
                <Button
                  size="small"
                  type="link"
                  onClick={() => setAnalyticsVisible(true)}
                >
                  View Details
                </Button>
              </Space>
            }
          >
            {analytics &&
              analytics.reminder_effectiveness &&
              analytics.task_stats && (
                <Space direction="vertical" style={{ width: "100%" }}>
                  <Row gutter={16}>
                    <Col span={12}>
                      <Card size="small">
                        <Text type="secondary">Effectiveness</Text>
                        <div>
                          <Progress
                            percent={Math.round(
                              (analytics.reminder_effectiveness
                                ?.estimated_effectiveness || 0) * 100
                            )}
                            size="small"
                            status="active"
                          />
                        </div>
                      </Card>
                    </Col>
                    <Col span={12}>
                      <Card size="small">
                        <Text type="secondary">Response Rate</Text>
                        <div>
                          <Progress
                            percent={Math.round(
                              (analytics.reminder_effectiveness
                                ?.response_rate || 0) * 100
                            )}
                            size="small"
                            strokeColor="#52c41a"
                          />
                        </div>
                      </Card>
                    </Col>
                  </Row>

                  <Divider />

                  <div>
                    <Text strong>Best Channel:</Text>{" "}
                    {analytics.reminder_effectiveness?.most_effective_channel ||
                      "N/A"}
                  </div>
                  <div>
                    <Text strong>Optimal Time:</Text>{" "}
                    {analytics.reminder_effectiveness?.optimal_reminder_time ||
                      "N/A"}
                  </div>
                  <div>
                    <Text strong>Completion Rate:</Text>{" "}
                    {Math.round(
                      (analytics.task_stats?.completion_rate || 0) * 100
                    )}
                    %
                  </div>

                  {Array.isArray(analytics?.recommendations) &&
                    analytics.recommendations.length > 0 && (
                      <Alert
                        message="AI Recommendations"
                        description={
                          <ul className={styles.recommendationsList}>
                            {analytics.recommendations.map((rec, index) => (
                              <li key={index}>{rec}</li>
                            ))}
                          </ul>
                        }
                        type="info"
                        showIcon
                      />
                    )}
                </Space>
              )}
          </Card>
        </Col>
      </Row>

      {/* Active Reminders */}
      <Card
        title={
          <Space>
            <BellOutlined />
            Active Reminders ({reminders.length})
            <Button size="small" onClick={loadReminders}>
              Refresh
            </Button>
          </Space>
        }
        style={{ marginTop: 24 }}
      >
        <List
          dataSource={reminders || []}
          loading={loading}
          locale={{
            emptyText:
              "No active reminders. Great job staying on top of things!",
          }}
          renderItem={(reminder) => {
            // Safety check to ensure reminder object has required properties
            if (!reminder || typeof reminder !== "object") {
              return null;
            }

            const safeReminder = {
              id: reminder.id || "",
              title: reminder.title || "Untitled Reminder",
              message: reminder.message || "",
              reminder_type: reminder.reminder_type || "general",
              priority_level: reminder.priority_level || 1,
              scheduled_time:
                reminder.scheduled_time || new Date().toISOString(),
              channels: Array.isArray(reminder.channels)
                ? reminder.channels
                : [],
              personalization_score: reminder.personalization_score || 0,
              is_sent: Boolean(reminder.is_sent),
            };

            return (
              <List.Item
                actions={[
                  <Button
                    key="send"
                    size="small"
                    type="primary"
                    disabled={safeReminder.is_sent}
                    onClick={() => sendReminder(safeReminder.id)}
                  >
                    {safeReminder.is_sent ? "Sent" : "Send Now"}
                  </Button>,
                ]}
              >
                <List.Item.Meta
                  avatar={getReminderTypeIcon(safeReminder.reminder_type)}
                  title={
                    <Space>
                      <Text strong>{safeReminder.title}</Text>
                      <Tag
                        color={getReminderTypeColor(safeReminder.reminder_type)}
                      >
                        {safeReminder.reminder_type
                          .replace("_", " ")
                          .toUpperCase()}
                      </Tag>
                      <Badge
                        count={safeReminder.priority_level}
                        style={{
                          backgroundColor: getPriorityColor(
                            safeReminder.priority_level
                          ),
                        }}
                      />
                    </Space>
                  }
                  description={
                    <Space direction="vertical" style={{ width: "100%" }}>
                      <Text>{safeReminder.message}</Text>
                      <Space size="large">
                        <Text type="secondary">
                          <ClockCircleOutlined />{" "}
                          {formatScheduledTime(safeReminder.scheduled_time)}
                        </Text>
                        <Text type="secondary">
                          Channels:{" "}
                          {safeReminder.channels.length > 0
                            ? safeReminder.channels.join(", ")
                            : "N/A"}
                        </Text>
                        <Text type="secondary">
                          Personalization:{" "}
                          {Math.round(safeReminder.personalization_score * 100)}
                          %
                        </Text>
                      </Space>
                    </Space>
                  }
                />
              </List.Item>
            );
          }}
        />
      </Card>

      {/* SMS Testing Section */}
      <Card
        title={
          <Space>
            <MessageOutlined />
            SMS Reminders
          </Space>
        }
        style={{ marginTop: 24 }}
        extra={
          <Space>
            <Button
              type="primary"
              icon={<MessageOutlined />}
              onClick={() => setSmsTestModalVisible(true)}
              loading={smsLoading}
            >
              Test SMS
            </Button>
            <Button
              icon={<SendOutlined />}
              onClick={() => setSmsModalVisible(true)}
              loading={smsLoading}
            >
              Send Custom SMS
            </Button>
          </Space>
        }
      >
        <Paragraph>
          Test SMS reminder functionality and send custom reminders directly to
          your phone.
        </Paragraph>
      </Card>

      {/* SMS Test Modal */}
      <Modal
        title="Test SMS Reminder"
        open={smsTestModalVisible}
        onCancel={() => setSmsTestModalVisible(false)}
        footer={[
          <Button key="cancel" onClick={() => setSmsTestModalVisible(false)}>
            Cancel
          </Button>,
          <Button
            key="send"
            type="primary"
            loading={smsLoading}
            onClick={testSMS}
          >
            Send Test SMS
          </Button>,
        ]}
      >
        <Space direction="vertical" style={{ width: "100%" }}>
          <Alert
            message="Test SMS Functionality"
            description="This will send a test SMS to your registered phone number to verify the SMS service is working properly."
            type="info"
            showIcon
          />
          <Text>
            A test message will be sent to verify your SMS reminder setup is
            working correctly.
          </Text>
        </Space>
      </Modal>

      {/* Custom SMS Modal */}
      <Modal
        title="Send Custom SMS Reminder"
        open={smsModalVisible}
        onCancel={() => {
          setSmsModalVisible(false);
          setSmsMessage("");
          setSmsPhoneNumber("");
        }}
        footer={[
          <Button
            key="cancel"
            onClick={() => {
              setSmsModalVisible(false);
              setSmsMessage("");
              setSmsPhoneNumber("");
            }}
          >
            Cancel
          </Button>,
          <Button
            key="send"
            type="primary"
            loading={smsLoading}
            onClick={sendCustomSMS}
            disabled={!smsMessage.trim()}
          >
            Send SMS
          </Button>,
        ]}
      >
        <Form layout="vertical">
          <Form.Item
            label="Phone Number"
            tooltip="Leave empty to use your registered phone number"
          >
            <Input
              placeholder="Optional: +1234567890"
              value={smsPhoneNumber}
              onChange={(e) => setSmsPhoneNumber(e.target.value)}
              prefix={<PhoneOutlined />}
            />
          </Form.Item>
          <Form.Item
            label="Message"
            required
            tooltip="The reminder message to send via SMS"
          >
            <Input.TextArea
              placeholder="Enter your reminder message..."
              value={smsMessage}
              onChange={(e) => setSmsMessage(e.target.value)}
              rows={4}
              maxLength={160}
              showCount
            />
          </Form.Item>
        </Form>
      </Modal>

      {/* Analytics Detail Modal */}
      <Modal
        title="Detailed Analytics"
        open={analyticsVisible}
        onCancel={() => setAnalyticsVisible(false)}
        footer={null}
        width={800}
      >
        {analytics && (
          <Space direction="vertical" style={{ width: "100%" }}>
            <Title level={4}>Productivity Insights</Title>
            <Row gutter={16}>
              <Col span={8}>
                <Card size="small">
                  <div className={styles.analyticsCard}>
                    <div className={styles.analyticsValue}>
                      {analytics?.task_stats?.completed_tasks || 0}
                    </div>
                    <Text type="secondary">Completed Tasks</Text>
                  </div>
                </Card>
              </Col>
              <Col span={8}>
                <Card size="small">
                  <div className={styles.analyticsCard}>
                    <div className={styles.analyticsValueDanger}>
                      {analytics?.task_stats?.overdue_tasks || 0}
                    </div>
                    <Text type="secondary">Overdue Tasks</Text>
                  </div>
                </Card>
              </Col>
              <Col span={8}>
                <Card size="small">
                  <div className={styles.analyticsCard}>
                    <div className={styles.analyticsValueSuccess}>
                      {Math.round(
                        (analytics?.task_stats?.completion_rate || 0) * 100
                      )}
                      %
                    </div>
                    <Text type="secondary">Success Rate</Text>
                  </div>
                </Card>
              </Col>
            </Row>

            <Divider />

            <Title level={4}>Reminder Effectiveness</Title>
            <Progress
              percent={Math.round(
                (analytics?.reminder_effectiveness?.estimated_effectiveness ||
                  0) * 100
              )}
              strokeWidth={10}
              status="active"
            />

            <Paragraph>
              Your reminders are{" "}
              {Math.round(
                (analytics?.reminder_effectiveness?.estimated_effectiveness ||
                  0) * 100
              )}
              % effective with a response rate of{" "}
              {Math.round(
                (analytics?.reminder_effectiveness?.response_rate || 0) * 100
              )}
              %. Your most effective channel is{" "}
              <Text strong>
                {analytics?.reminder_effectiveness?.most_effective_channel ||
                  "N/A"}
              </Text>
              and optimal reminder time is{" "}
              <Text strong>
                {analytics?.reminder_effectiveness?.optimal_reminder_time ||
                  "N/A"}
              </Text>
              .
            </Paragraph>
          </Space>
        )}
      </Modal>
    </div>
  );
};

export default SmartReminders;
