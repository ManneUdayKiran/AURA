import React, { useState } from "react";
import {
  Card,
  Typography,
  Steps,
  Button,
  Modal,
  Space,
  Tag,
  Alert,
  Carousel,
  Row,
  Col,
  Timeline,
} from "antd";
import {
  PlayCircleOutlined,
  FileImageOutlined,
  AudioOutlined,
  RobotOutlined,
  CheckCircleOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
  InfoCircleOutlined,
  BulbOutlined,
  ThunderboltOutlined,
} from "@ant-design/icons";
import styles from "./MultiModalDemo.module.css";

const { Title, Text, Paragraph } = Typography;
const { Step } = Steps;

interface MultiModalDemoProps {
  visible: boolean;
  onClose: () => void;
}

const MultiModalDemo: React.FC<MultiModalDemoProps> = ({
  visible,
  onClose,
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [showExamples, setShowExamples] = useState(false);

  const demoSteps = [
    {
      title: "Upload Document",
      icon: <FileImageOutlined />,
      description: "Take a photo or upload an image of any document",
      details:
        "AURA can process meeting agendas, assignments, schedules, emails, handwritten notes, and more. The OCR technology extracts all text with high accuracy.",
      examples: [
        "📅 Meeting agenda screenshots",
        "📋 Assignment sheets",
        "📊 Schedule timetables",
        "✉️ Email screenshots",
        "📝 Handwritten notes",
      ],
    },
    {
      title: "Add Voice Command",
      icon: <AudioOutlined />,
      description: "Record voice instructions to guide the AI",
      details:
        "Speak naturally to provide context, deadlines, or specific instructions. The speech recognition works in real-time.",
      examples: [
        "🗣️ 'Schedule this for tomorrow at 2 PM'",
        "🗣️ 'Create a reminder for Friday'",
        "🗣️ 'This is high priority'",
        "🗣️ 'Add John and Sarah as attendees'",
        "🗣️ 'Set deadline for next Monday'",
      ],
    },
    {
      title: "AI Processing",
      icon: <RobotOutlined />,
      description: "AURA analyzes and understands your input",
      details:
        "The AI combines image text and voice commands to understand context, extract important information, and classify the document type.",
      examples: [
        "🔍 Text extraction from images",
        "🎯 Entity recognition (dates, people, tasks)",
        "📂 Document classification",
        "🤖 Context understanding",
        "⚡ Action generation",
      ],
    },
    {
      title: "Smart Actions",
      icon: <ThunderboltOutlined />,
      description: "Get intelligent suggestions and automatic task creation",
      details:
        "AURA generates smart suggestions for tasks, events, and reminders. High-confidence actions can be auto-executed.",
      examples: [
        "✅ Automatic task creation",
        "📅 Calendar event scheduling",
        "⏰ Smart reminders",
        "🎯 Priority assignment",
        "👥 Attendee management",
      ],
    },
  ];

  const workflowExamples = [
    {
      title: "Meeting Agenda Processing",
      scenario: "Upload meeting agenda + Say 'Schedule for tomorrow at 10 AM'",
      result:
        "✅ Creates calendar event ✅ Extracts action items ✅ Sets reminders",
      color: "blue",
    },
    {
      title: "Assignment Management",
      scenario: "Upload homework sheet + Say 'Due date is next Friday'",
      result: "✅ Creates assignment task ✅ Sets due date ✅ Adds reminder",
      color: "green",
    },
    {
      title: "Schedule Organization",
      scenario: "Upload class timetable + Say 'Add to my weekly schedule'",
      result:
        "✅ Creates recurring events ✅ Extracts all times ✅ Sets locations",
      color: "purple",
    },
  ];

  const tips = [
    {
      icon: <BulbOutlined />,
      title: "Clear Voice Commands",
      description:
        "Speak clearly and include specific dates, times, and instructions",
    },
    {
      icon: <FileImageOutlined />,
      title: "High Quality Images",
      description:
        "Ensure text in images is clear and well-lit for better OCR results",
    },
    {
      icon: <CalendarOutlined />,
      title: "Specific Dates",
      description:
        "Use specific dates like 'tomorrow', 'next Friday', or '2024-01-15'",
    },
    {
      icon: <CheckCircleOutlined />,
      title: "Review Suggestions",
      description: "Always review AI suggestions before executing actions",
    },
  ];

  return (
    <Modal
      title={
        <Space>
          <RobotOutlined style={{ color: "#667eea" }} />
          <span>How Multi-Modal AI Works</span>
        </Space>
      }
      open={visible}
      onCancel={onClose}
      footer={null}
      width={800}
      className={styles.demoModal}
    >
      <div className={styles.demoContent}>
        {/* Main Steps */}
        <div className={styles.stepsSection}>
          <Steps
            current={currentStep}
            direction="horizontal"
            className={styles.mainSteps}
          >
            {demoSteps.map((step, index) => (
              <Step
                key={index}
                title={step.title}
                icon={step.icon}
                description={step.description}
              />
            ))}
          </Steps>

          <div className={styles.stepNavigation}>
            <Button
              disabled={currentStep === 0}
              onClick={() => setCurrentStep(currentStep - 1)}
            >
              Previous
            </Button>
            <Button
              type="primary"
              disabled={currentStep === demoSteps.length - 1}
              onClick={() => setCurrentStep(currentStep + 1)}
            >
              Next
            </Button>
          </div>
        </div>

        {/* Step Details */}
        <Card className={styles.stepDetails}>
          <Title level={4}>
            {demoSteps[currentStep].icon} {demoSteps[currentStep].title}
          </Title>
          <Paragraph>{demoSteps[currentStep].details}</Paragraph>

          <div className={styles.examples}>
            <Text strong>Examples:</Text>
            <div className={styles.exampleTags}>
              {demoSteps[currentStep].examples.map((example, index) => (
                <Tag key={index} className={styles.exampleTag}>
                  {example}
                </Tag>
              ))}
            </div>
          </div>
        </Card>

        {/* Workflow Examples */}
        <div className={styles.workflowSection}>
          <Title level={4}>
            <PlayCircleOutlined /> Real-World Examples
          </Title>

          <Row gutter={[16, 16]}>
            {workflowExamples.map((example, index) => (
              <Col key={index} xs={24} md={8}>
                <Card
                  size="small"
                  className={styles.exampleCard}
                  style={{
                    borderColor:
                      example.color === "blue"
                        ? "#1890ff"
                        : example.color === "green"
                        ? "#52c41a"
                        : "#722ed1",
                  }}
                >
                  <Title level={5}>{example.title}</Title>
                  <Alert
                    message="Input"
                    description={example.scenario}
                    type="info"
                    showIcon
                    className={styles.scenarioAlert}
                  />
                  <Alert
                    message="Result"
                    description={example.result}
                    type="success"
                    showIcon
                    className={styles.resultAlert}
                  />
                </Card>
              </Col>
            ))}
          </Row>
        </div>

        {/* Tips Section */}
        <div className={styles.tipsSection}>
          <Title level={4}>
            <InfoCircleOutlined /> Pro Tips
          </Title>

          <Timeline>
            {tips.map((tip, index) => (
              <Timeline.Item key={index} dot={tip.icon}>
                <Title level={5}>{tip.title}</Title>
                <Text type="secondary">{tip.description}</Text>
              </Timeline.Item>
            ))}
          </Timeline>
        </div>

        {/* Action Buttons */}
        <div className={styles.actionButtons}>
          <Space>
            <Button type="primary" onClick={onClose} size="large">
              Got It! Let's Start
            </Button>
            <Button
              onClick={() => setShowExamples(!showExamples)}
              icon={<PlayCircleOutlined />}
            >
              {showExamples ? "Hide" : "Show"} Live Examples
            </Button>
          </Space>
        </div>

        {/* Live Examples (collapsible) */}
        {showExamples && (
          <div className={styles.liveExamples}>
            <Alert
              message="Try These Examples"
              description="Upload any of these document types and experiment with different voice commands to see AURA in action!"
              type="info"
              showIcon
              closable
            />
          </div>
        )}
      </div>
    </Modal>
  );
};

export default MultiModalDemo;
