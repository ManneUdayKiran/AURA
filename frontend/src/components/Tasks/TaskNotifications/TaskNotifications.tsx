import React, { useState, useEffect } from "react";
import {
  Card,
  Button,
  Switch,
  Badge,
  message,
  Statistic,
  Row,
  Col,
  Space,
  Typography,
  Alert,
  Divider,
} from "antd";
import {
  BellOutlined,
  PhoneOutlined,
  ExclamationCircleOutlined,
  ClockCircleOutlined,
  SendOutlined,
  SettingOutlined,
} from "@ant-design/icons";
import api from "../../../services/api";

const { Title, Text } = Typography;

interface NotificationStatus {
  phone_number_configured: boolean;
  phone_number: string | null;
  sms_service_configured: boolean;
  high_priority_tasks_count: number;
  overdue_tasks_count: number;
  notifications_enabled: boolean;
}

interface NotificationResult {
  message: string;
  notifications_sent: number;
  total_tasks: number;
  failed_notifications?: any[];
}

const TaskNotifications: React.FC = () => {
  const [status, setStatus] = useState<NotificationStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [sendingNotifications, setSendingNotifications] = useState(false);

  useEffect(() => {
    fetchNotificationStatus();
  }, []);

  const fetchNotificationStatus = async () => {
    try {
      setLoading(true);
      const response = await api.get("/task-notifications/notification-status");
      setStatus(response.data);
    } catch (error: any) {
      message.error("Failed to fetch notification status: " + error.message);
    } finally {
      setLoading(false);
    }
  };

  const sendHighPriorityNotifications = async () => {
    try {
      setSendingNotifications(true);
      const response = await api.post(
        "/task-notifications/send-high-priority-notifications"
      );
      const result: NotificationResult = response.data;

      if (result.notifications_sent > 0) {
        message.success(
          `Sent ${result.notifications_sent} high-priority notifications out of ${result.total_tasks} tasks`
        );
      } else {
        message.info("No high-priority task notifications to send");
      }

      // Refresh status
      await fetchNotificationStatus();
    } catch (error: any) {
      message.error(
        "Failed to send high-priority notifications: " + error.message
      );
    } finally {
      setSendingNotifications(false);
    }
  };

  const sendOverdueNotifications = async () => {
    try {
      setSendingNotifications(true);
      const response = await api.post(
        "/task-notifications/send-overdue-notifications"
      );
      const result: NotificationResult = response.data;

      if (result.notifications_sent > 0) {
        message.success(
          `Sent ${result.notifications_sent} overdue notifications out of ${result.total_tasks} tasks`
        );
      } else {
        message.info("No overdue task notifications to send");
      }

      // Refresh status
      await fetchNotificationStatus();
    } catch (error: any) {
      message.error("Failed to send overdue notifications: " + error.message);
    } finally {
      setSendingNotifications(false);
    }
  };

  const sendDailyNotifications = async () => {
    try {
      setSendingNotifications(true);
      const response = await api.post(
        "/task-notifications/send-daily-notifications"
      );
      const result = response.data;

      if (result.total_notifications_sent > 0) {
        message.success(
          `Sent ${result.total_notifications_sent} daily notifications`
        );
      } else {
        message.info("No daily notifications to send");
      }

      // Refresh status
      await fetchNotificationStatus();
    } catch (error: any) {
      message.error("Failed to send daily notifications: " + error.message);
    } finally {
      setSendingNotifications(false);
    }
  };

  if (loading || !status) {
    return <Card loading={loading}>Loading notification settings...</Card>;
  }

  return (
    <div className="task-notifications">
      <Card
        title={
          <Space>
            <BellOutlined />
            <span>Task SMS Notifications</span>
          </Space>
        }
        extra={
          <Button
            icon={<SettingOutlined />}
            onClick={fetchNotificationStatus}
            loading={loading}
          >
            Refresh
          </Button>
        }
      >
        {/* Configuration Status */}
        <Row gutter={[16, 16]} className="mb-4">
          <Col xs={24} md={8}>
            <Card size="small">
              <Statistic
                title="Phone Number"
                value={
                  status.phone_number_configured ? "Configured" : "Not Set"
                }
                prefix={<PhoneOutlined />}
                valueStyle={{
                  color: status.phone_number_configured ? "#3f8600" : "#cf1322",
                }}
              />
              {status.phone_number && (
                <Text type="secondary" style={{ fontSize: "12px" }}>
                  {status.phone_number}
                </Text>
              )}
            </Card>
          </Col>

          <Col xs={24} md={8}>
            <Card size="small">
              <Statistic
                title="High Priority Tasks"
                value={status.high_priority_tasks_count}
                prefix={<ExclamationCircleOutlined />}
                valueStyle={{
                  color:
                    status.high_priority_tasks_count > 0
                      ? "#faad14"
                      : "#3f8600",
                }}
              />
            </Card>
          </Col>

          <Col xs={24} md={8}>
            <Card size="small">
              <Statistic
                title="Overdue Tasks"
                value={status.overdue_tasks_count}
                prefix={<ClockCircleOutlined />}
                valueStyle={{
                  color: status.overdue_tasks_count > 0 ? "#cf1322" : "#3f8600",
                }}
              />
            </Card>
          </Col>
        </Row>

        {/* Status Alerts */}
        {!status.phone_number_configured && (
          <Alert
            type="warning"
            message="Phone number not configured"
            description="Please complete your profile with a valid phone number to receive SMS notifications."
            showIcon
            className="mb-4"
          />
        )}

        {!status.sms_service_configured && (
          <Alert
            type="error"
            message="SMS service not configured"
            description="SMS service is not properly configured on the server. Contact administrator."
            showIcon
            className="mb-4"
          />
        )}

        {status.notifications_enabled && (
          <Alert
            type="success"
            message="SMS notifications are active"
            description="You will receive SMS alerts for high-priority and overdue tasks."
            showIcon
            className="mb-4"
          />
        )}

        <Divider />

        {/* Action Buttons */}
        <Row gutter={[16, 16]}>
          <Col xs={24} md={8}>
            <Button
              type="primary"
              icon={<SendOutlined />}
              loading={sendingNotifications}
              disabled={!status.notifications_enabled}
              onClick={sendHighPriorityNotifications}
              block
            >
              Send High Priority Alerts
              {status.high_priority_tasks_count > 0 && (
                <Badge
                  count={status.high_priority_tasks_count}
                  style={{ marginLeft: 8 }}
                />
              )}
            </Button>
          </Col>

          <Col xs={24} md={8}>
            <Button
              type="default"
              icon={<ClockCircleOutlined />}
              loading={sendingNotifications}
              disabled={!status.notifications_enabled}
              onClick={sendOverdueNotifications}
              block
            >
              Send Overdue Alerts
              {status.overdue_tasks_count > 0 && (
                <Badge
                  count={status.overdue_tasks_count}
                  style={{ marginLeft: 8 }}
                />
              )}
            </Button>
          </Col>

          <Col xs={24} md={8}>
            <Button
              type="dashed"
              icon={<BellOutlined />}
              loading={sendingNotifications}
              disabled={!status.notifications_enabled}
              onClick={sendDailyNotifications}
              block
            >
              Send Daily Summary
            </Button>
          </Col>
        </Row>

        <Divider />

        {/* Information */}
        <div className="notification-info">
          <Title level={5}>Automatic Notifications</Title>
          <Text type="secondary">
            • High-priority tasks automatically trigger SMS notifications when
            created or updated
            <br />
            • Overdue tasks send periodic reminders every 4 hours
            <br />
            • Daily summary notifications are sent at 9:00 AM
            <br />• Configure your phone number in Profile settings to receive
            notifications
          </Text>
        </div>
      </Card>
    </div>
  );
};

export default TaskNotifications;
