import React, { useState } from "react";
import { Modal, Alert, Button, Steps, Typography, Space, Divider } from "antd";
import {
  WarningOutlined,
  CheckCircleOutlined,
  LinkOutlined,
  CalendarOutlined,
  GoogleOutlined,
  InfoCircleOutlined,
} from "@ant-design/icons";
import styles from "./GoogleCalendarErrorModal.module.css";

const { Title, Text, Paragraph } = Typography;
const { Step } = Steps;

interface GoogleCalendarErrorModalProps {
  visible: boolean;
  onClose: () => void;
  error?: string;
}

const GoogleCalendarErrorModal: React.FC<GoogleCalendarErrorModalProps> = ({
  visible,
  onClose,
  error,
}) => {
  const [currentStep, setCurrentStep] = useState(0);

  const is403Error = error?.includes("403") || error?.includes("access_denied");

  return (
    <Modal
      open={visible}
      onCancel={onClose}
      footer={null}
      width={700}
      title={
        <Space>
          <WarningOutlined style={{ color: "#faad14" }} />
          <span>Google Calendar Connection Issue</span>
        </Space>
      }
    >
      {is403Error ? (
        <>
          <Alert
            message="Error 403: Access Denied"
            description="AURA hasn't completed Google's verification process. The app is in testing mode and only approved test users can connect."
            type="warning"
            showIcon
            className={styles.alertContainer}
          />

          <Title level={4}>
            <InfoCircleOutlined /> Quick Fix (5 minutes)
          </Title>

          <Steps direction="vertical" current={currentStep}>
            <Step
              title="Open Google Cloud Console"
              description={
                <Space direction="vertical" className={styles.stepDescription}>
                  <Text>Go to the OAuth consent screen</Text>
                  <Button
                    type="link"
                    icon={<LinkOutlined />}
                    href="https://console.cloud.google.com/apis/credentials/consent"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Open Google Cloud Console
                  </Button>
                </Space>
              }
              status={
                currentStep === 0
                  ? "process"
                  : currentStep > 0
                  ? "finish"
                  : "wait"
              }
            />

            <Step
              title="Add Test User"
              description={
                <Space direction="vertical" className={styles.stepDescription}>
                  <Text>1. Find the "Test users" section</Text>
                  <Text>2. Click "+ ADD USERS" button</Text>
                  <Text>
                    3. Add your email:{" "}
                    <Text code>udaykiran7615124@gmail.com</Text>
                  </Text>
                  <Text>4. Click "Save"</Text>
                </Space>
              }
              status={
                currentStep === 1
                  ? "process"
                  : currentStep > 1
                  ? "finish"
                  : "wait"
              }
            />

            <Step
              title="Wait & Retry"
              description={
                <Space direction="vertical" className={styles.stepDescription}>
                  <Text>Wait about 5 minutes for changes to take effect</Text>
                  <Text>Then try connecting Google Calendar again</Text>
                </Space>
              }
              status={
                currentStep === 2
                  ? "process"
                  : currentStep > 2
                  ? "finish"
                  : "wait"
              }
            />
          </Steps>

          <Divider />

          <Alert
            message="Alternative: Use AURA's Built-in Calendar"
            description="AURA has its own calendar system that works perfectly without Google integration. Create events, set reminders, and use AI features - no OAuth required!"
            type="info"
            showIcon
            icon={<CalendarOutlined />}
            className={styles.infoAlert}
            action={
              <Button size="small" onClick={onClose}>
                Use Built-in Calendar
              </Button>
            }
          />

          <div className={styles.buttonContainer}>
            <Space>
              <Button
                onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
              >
                Previous
              </Button>
              {currentStep < 2 && (
                <Button
                  type="primary"
                  onClick={() => setCurrentStep(currentStep + 1)}
                >
                  Next Step
                </Button>
              )}
              {currentStep === 2 && (
                <Button type="primary" onClick={onClose}>
                  Got It!
                </Button>
              )}
            </Space>
          </div>
        </>
      ) : (
        <>
          <Alert
            message="Connection Error"
            description={error || "Failed to connect to Google Calendar"}
            type="error"
            showIcon
            className={styles.alertContainer}
          />

          <Paragraph>
            We couldn't connect to Google Calendar. Here are some things you can
            try:
          </Paragraph>

          <ul>
            <li>Check your internet connection</li>
            <li>Make sure you're logged into Google</li>
            <li>Try clearing your browser cache</li>
            <li>Disable any ad blockers or privacy extensions</li>
          </ul>

          <Divider />

          <Alert
            message="Try AURA's Built-in Calendar Instead"
            description="No setup required, works offline, and has all the features you need!"
            type="success"
            showIcon
            icon={<CheckCircleOutlined />}
          />

          <div className={styles.buttonContainer}>
            <Button type="primary" onClick={onClose}>
              Close
            </Button>
          </div>
        </>
      )}
    </Modal>
  );
};

export default GoogleCalendarErrorModal;
