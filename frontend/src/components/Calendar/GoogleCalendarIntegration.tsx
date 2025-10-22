/**
 * Google Calendar Integration Component
 * Handles Google Calendar authorization and synchronization
 */
import React, { useState, useEffect } from "react";
import {
  Card,
  Button,
  Space,
  Alert,
  Typography,
  notification,
  Modal,
  Steps,
  Divider,
  Spin,
  Tag,
} from "antd";
import {
  GoogleOutlined,
  SyncOutlined,
  CheckCircleOutlined,
  WarningOutlined,
  LinkOutlined,
  CloudSyncOutlined,
} from "@ant-design/icons";
import { calendarService } from "../../services/calendarService";
import styles from "./GoogleCalendarIntegration.module.css";

const { Title, Text, Paragraph } = Typography;
const { Step } = Steps;

interface GoogleCalendarProps {
  onSync?: (success: boolean) => void;
}

const GoogleCalendarIntegration: React.FC<GoogleCalendarProps> = ({
  onSync,
}) => {
  const [loading, setLoading] = useState(false);
  const [authStatus, setAuthStatus] = useState<{
    authorized: boolean;
    needs_auth: boolean;
  }>({ authorized: false, needs_auth: false });
  const [authModalVisible, setAuthModalVisible] = useState(false);
  const [authUrl, setAuthUrl] = useState("");
  const [authCode, setAuthCode] = useState("");
  const [currentStep, setCurrentStep] = useState(0);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      setLoading(true);
      const status = await calendarService.checkGoogleCalendarStatus();
      setAuthStatus(status);
    } catch (error) {
      console.error("Error checking Google Calendar status:", error);
      setAuthStatus({ authorized: false, needs_auth: true });
    } finally {
      setLoading(false);
    }
  };

  const startAuthorization = async () => {
    try {
      setLoading(true);
      const { auth_url } = await calendarService.getGoogleCalendarAuthUrl();
      setAuthUrl(auth_url);
      setAuthModalVisible(true);
      setCurrentStep(1);
    } catch (error) {
      console.error("Error getting authorization URL:", error);
      notification.error({
        message: "Authorization Error",
        description: "Failed to get Google Calendar authorization URL",
      });
    } finally {
      setLoading(false);
    }
  };

  const completeAuthorization = async () => {
    if (!authCode.trim()) {
      notification.warning({
        message: "Missing Code",
        description: "Please enter the authorization code from Google",
      });
      return;
    }

    try {
      setLoading(true);
      await calendarService.authorizeGoogleCalendar(authCode);

      notification.success({
        message: "Authorization Successful",
        description: "Google Calendar has been connected successfully",
      });

      setAuthModalVisible(false);
      setAuthCode("");
      setCurrentStep(0);
      await checkAuthStatus();
    } catch (error) {
      console.error("Error completing authorization:", error);
      notification.error({
        message: "Authorization Failed",
        description: "Failed to complete Google Calendar authorization",
      });
    } finally {
      setLoading(false);
    }
  };

  const syncToGoogle = async () => {
    try {
      setLoading(true);
      const result = await calendarService.syncEventsToGoogle();

      if (result.success) {
        notification.success({
          message: "Sync Successful",
          description: `Synced ${
            result.synced_count || 0
          } events to Google Calendar`,
        });
        onSync?.(true);
      } else if (result.needs_auth) {
        notification.warning({
          message: "Authorization Required",
          description: "Please authorize Google Calendar access first",
        });
        setAuthStatus({ authorized: false, needs_auth: true });
      } else {
        throw new Error(result.message);
      }
    } catch (error) {
      console.error("Error syncing to Google Calendar:", error);
      notification.error({
        message: "Sync Failed",
        description: "Failed to sync events to Google Calendar",
      });
      onSync?.(false);
    } finally {
      setLoading(false);
    }
  };

  const openGoogleCalendar = () => {
    window.open("https://calendar.google.com", "_blank");
  };

  return (
    <Card
      title={
        <Space>
          <GoogleOutlined style={{ color: "#4285f4" }} />
          <span>Google Calendar Integration</span>
          {authStatus.authorized && (
            <Tag color="green" icon={<CheckCircleOutlined />}>
              Connected
            </Tag>
          )}
        </Space>
      }
      extra={
        <Space>
          {authStatus.authorized && (
            <Button
              icon={<CloudSyncOutlined />}
              onClick={openGoogleCalendar}
              size="small"
            >
              Open Google Calendar
            </Button>
          )}
          <Button
            icon={<SyncOutlined />}
            onClick={checkAuthStatus}
            loading={loading}
            size="small"
          >
            Refresh Status
          </Button>
        </Space>
      }
    >
      <Space direction="vertical" style={{ width: "100%" }}>
        {loading && !authModalVisible ? (
          <div className={styles.loadingContainer}>
            <Spin size="large" />
            <div className={styles.loadingText}>
              <Text type="secondary">Checking Google Calendar status...</Text>
            </div>
          </div>
        ) : authStatus.authorized ? (
          // Authorized state
          <Space direction="vertical" style={{ width: "100%" }}>
            <Alert
              message="Google Calendar Connected"
              description="Your events can be synced with Google Calendar automatically."
              type="success"
              showIcon
            />

            <Divider />

            <Space wrap>
              <Button
                type="primary"
                icon={<SyncOutlined />}
                onClick={syncToGoogle}
                loading={loading}
              >
                Sync Events to Google
              </Button>

              <Button icon={<GoogleOutlined />} onClick={openGoogleCalendar}>
                Open Google Calendar
              </Button>
            </Space>

            <div className={styles.benefitsList}>
              <Text strong>Features:</Text>
              <ul>
                <li>Automatically sync new events to Google Calendar</li>
                <li>Two-way synchronization (coming soon)</li>
                <li>Smart conflict resolution</li>
                <li>Real-time notifications</li>
              </ul>
            </div>
          </Space>
        ) : (
          // Not authorized state
          <Space direction="vertical" style={{ width: "100%" }}>
            <Alert
              message="Google Calendar Not Connected"
              description="Connect your Google Calendar to automatically sync events and get notifications across all your devices."
              type="warning"
              showIcon
              icon={<WarningOutlined />}
            />

            <div className={styles.benefitsList}>
              <Text strong>Benefits of connecting Google Calendar:</Text>
              <ul>
                <li>Automatic synchronization of events</li>
                <li>Access events from any device</li>
                <li>Share events with others</li>
                <li>Mobile notifications</li>
                <li>Integration with other Google services</li>
              </ul>
            </div>

            <Button
              type="primary"
              icon={<LinkOutlined />}
              onClick={startAuthorization}
              loading={loading}
              size="large"
            >
              Connect Google Calendar
            </Button>
          </Space>
        )}
      </Space>

      {/* Authorization Modal */}
      <Modal
        title="Connect Google Calendar"
        open={authModalVisible}
        onCancel={() => {
          setAuthModalVisible(false);
          setCurrentStep(0);
          setAuthCode("");
        }}
        footer={null}
        width={600}
      >
        <Steps current={currentStep} className={styles.steps}>
          <Step title="Get Authorization" icon={<GoogleOutlined />} />
          <Step title="Enter Code" icon={<LinkOutlined />} />
          <Step title="Complete" icon={<CheckCircleOutlined />} />
        </Steps>

        {currentStep === 1 && (
          <Space direction="vertical" style={{ width: "100%" }}>
            <Alert
              message="Authorization Required"
              description="Click the button below to open Google's authorization page, then copy the code back here."
              type="info"
              showIcon
            />

            <Space wrap className={styles.centerButtons}>
              <Button
                type="primary"
                icon={<GoogleOutlined />}
                onClick={() => window.open(authUrl, "_blank")}
                size="large"
              >
                Open Google Authorization
              </Button>
            </Space>

            <Divider>Then enter the authorization code</Divider>

            <Space.Compact className={styles.fullWidth}>
              <input
                type="text"
                placeholder="Paste authorization code here..."
                value={authCode}
                onChange={(e) => setAuthCode(e.target.value)}
                className={styles.authInput}
              />
              <Button
                type="primary"
                onClick={completeAuthorization}
                loading={loading}
                className={styles.authButton}
              >
                Connect
              </Button>
            </Space.Compact>

            <Text type="secondary" className={styles.helpText}>
              The authorization code is usually displayed after you grant
              permission to access your Google Calendar.
            </Text>
          </Space>
        )}
      </Modal>
    </Card>
  );
};

export default GoogleCalendarIntegration;
