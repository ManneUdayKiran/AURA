import React, { useState, useRef } from "react";
import {
  Card,
  Input,
  Button,
  Upload,
  Typography,
  Space,
  Steps,
  Tag,
  Modal,
  Select,
  Row,
  Col,
  Alert,
  Progress,
  Divider,
  List,
  message,
  Spin,
  Image,
} from "antd";
import {
  BulbOutlined,
  CameraOutlined,
  QuestionCircleOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  BookOutlined,
  TrophyOutlined,
  FireOutlined,
  ClockCircleOutlined,
  SendOutlined,
} from "@ant-design/icons";
import type { UploadProps } from "antd";
import aiTutorService, {
  Problem,
  ProblemSolution,
  TutorSession,
  LearningProgress,
} from "../services/aiTutorService";

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;
const { Option } = Select;
const { Step } = Steps;

const AITutor: React.FC = () => {
  const [currentSession, setCurrentSession] = useState<TutorSession | null>(
    null
  );
  const [problem, setProblem] = useState("");
  const [solution, setSolution] = useState<ProblemSolution | null>(null);
  const [userAnswer, setUserAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [selectedSubject, setSelectedSubject] = useState<string>("math");
  const [explanationStyle, setExplanationStyle] = useState<string>("detailed");
  const [currentStep, setCurrentStep] = useState(0);
  const [practiceProblems, setPracticeProblems] = useState<Problem[]>([]);
  const [progress, setProgress] = useState<LearningProgress[]>([]);
  const [imageUploadVisible, setImageUploadVisible] = useState(false);
  const [uploadedImage, setUploadedImage] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const subjects = [
    { value: "math", label: "🔢 Mathematics" },
    { value: "science", label: "🧪 Science" },
    { value: "programming", label: "💻 Programming" },
    { value: "language", label: "📚 Language Arts" },
    { value: "general", label: "🎓 General Studies" },
  ];

  const explanationStyles = [
    { value: "simple", label: "Simple & Clear" },
    { value: "detailed", label: "Detailed Steps" },
    { value: "conceptual", label: "Conceptual Focus" },
  ];

  const uploadProps: UploadProps = {
    name: "image",
    accept: "image/*",
    showUploadList: false,
    beforeUpload: (file) => {
      handleImageUpload(file);
      return false;
    },
  };

  const handleStartSession = async () => {
    try {
      setLoading(true);
      const session = await aiTutorService.startSession(selectedSubject);
      setCurrentSession(session);
      loadProgress();
      message.success("Tutoring session started!");
    } catch (error) {
      console.error("Failed to start session:", error);
      message.error("Failed to start tutoring session");
    } finally {
      setLoading(false);
    }
  };

  const handleExplainProblem = async () => {
    if (!problem.trim()) {
      message.warning("Please enter a problem to explain");
      return;
    }

    try {
      setLoading(true);
      const result = await aiTutorService.explainProblem(problem, {
        subject: selectedSubject,
        explanationStyle: explanationStyle as any,
        includeVisualization: true,
      });

      setSolution(result);
      setCurrentStep(0);
      message.success("Problem explanation generated!");
    } catch (error) {
      console.error("Problem explanation failed:", error);
      message.error("Failed to explain problem");
    } finally {
      setLoading(false);
    }
  };

  const handleImageUpload = async (file: File) => {
    if (file.size > 10 * 1024 * 1024) {
      message.error("Image size must be less than 10MB");
      return;
    }

    try {
      setLoading(true);
      const result = await aiTutorService.solveProblemFromImage(file, {
        subject: selectedSubject,
      });

      setProblem(result.extractedText);
      setSolution(result.solution);
      setCurrentStep(0);

      // Create preview URL for uploaded image
      const imageUrl = URL.createObjectURL(file);
      setUploadedImage(imageUrl);
      setImageUploadVisible(false);

      message.success(
        `Problem extracted and solved (${(result.confidence * 100).toFixed(
          1
        )}% confidence)`
      );
    } catch (error) {
      console.error("Image problem solving failed:", error);
      message.error("Failed to solve problem from image");
    } finally {
      setLoading(false);
    }
  };

  const handleGetPracticeProblems = async () => {
    try {
      setLoading(true);
      const problems = await aiTutorService.getPracticeProblems(
        selectedSubject,
        {
          count: 5,
          difficulty: "medium",
        }
      );
      setPracticeProblems(problems);
      message.success(`Generated ${problems.length} practice problems`);
    } catch (error) {
      console.error("Failed to get practice problems:", error);
      message.error("Failed to generate practice problems");
    } finally {
      setLoading(false);
    }
  };

  const loadProgress = async () => {
    try {
      const progressData = await aiTutorService.getLearningProgress();
      setProgress(progressData);
    } catch (error) {
      console.error("Failed to load progress:", error);
    }
  };

  const handleSubmitAnswer = async (problemId: string) => {
    if (!userAnswer.trim()) {
      message.warning("Please enter your answer");
      return;
    }

    try {
      setLoading(true);
      const result = await aiTutorService.submitAnswer(problemId, userAnswer);

      Modal.info({
        title: result.correct ? "Correct! 🎉" : "Not quite right 🤔",
        content: (
          <div>
            <Paragraph>{result.feedback}</Paragraph>
            {!result.correct && result.correctAnswer && (
              <Alert
                message="Correct Answer"
                description={result.correctAnswer}
                type="info"
                showIcon
              />
            )}
            <Divider />
            <Text strong>Explanation:</Text>
            <Paragraph>{result.explanation}</Paragraph>
            {result.hints.length > 0 && (
              <>
                <Text strong>Hints:</Text>
                <ul>
                  {result.hints.map((hint, index) => (
                    <li key={index}>{hint}</li>
                  ))}
                </ul>
              </>
            )}
          </div>
        ),
        width: 600,
      });

      setUserAnswer("");
      loadProgress();
    } catch (error) {
      console.error("Answer submission failed:", error);
      message.error("Failed to submit answer");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ai-tutor">
      <Row gutter={[24, 24]}>
        {/* Main Tutor Interface */}
        <Col xs={24} lg={16}>
          <Card
            title={
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                <span>
                  <BulbOutlined /> AI Tutor - Your Personal Learning Assistant
                </span>
                <Space>
                  <Select
                    value={selectedSubject}
                    onChange={setSelectedSubject}
                    style={{ width: 150 }}
                  >
                    {subjects.map((subject) => (
                      <Option key={subject.value} value={subject.value}>
                        {subject.label}
                      </Option>
                    ))}
                  </Select>
                  {!currentSession ? (
                    <Button
                      type="primary"
                      onClick={handleStartSession}
                      loading={loading}
                      icon={<BookOutlined />}
                    >
                      Start Session
                    </Button>
                  ) : (
                    <Tag color="green" icon={<FireOutlined />}>
                      Session Active
                    </Tag>
                  )}
                </Space>
              </div>
            }
          >
            {/* Problem Input Section */}
            <Space direction="vertical" style={{ width: "100%" }} size="large">
              <div>
                <Title level={4}>📝 Enter Your Problem</Title>
                <Space style={{ marginBottom: 16 }}>
                  <Select
                    value={explanationStyle}
                    onChange={setExplanationStyle}
                    style={{ width: 200 }}
                  >
                    {explanationStyles.map((style) => (
                      <Option key={style.value} value={style.value}>
                        {style.label}
                      </Option>
                    ))}
                  </Select>
                  <Button
                    icon={<CameraOutlined />}
                    onClick={() => setImageUploadVisible(true)}
                  >
                    Upload Image
                  </Button>
                </Space>

                <TextArea
                  value={problem}
                  onChange={(e) => setProblem(e.target.value)}
                  placeholder="Type your math problem, question, or paste text here..."
                  rows={4}
                  style={{ marginBottom: 16 }}
                />

                {uploadedImage && (
                  <div style={{ marginBottom: 16 }}>
                    <Text strong>Uploaded Problem:</Text>
                    <Image
                      src={uploadedImage}
                      alt="Uploaded problem"
                      style={{ maxWidth: "100%", maxHeight: 200 }}
                    />
                  </div>
                )}

                <Space>
                  <Button
                    type="primary"
                    icon={<QuestionCircleOutlined />}
                    onClick={handleExplainProblem}
                    loading={loading}
                    disabled={!problem.trim()}
                  >
                    Explain This Problem
                  </Button>
                  <Button
                    icon={<BookOutlined />}
                    onClick={handleGetPracticeProblems}
                    loading={loading}
                  >
                    Get Practice Problems
                  </Button>
                </Space>
              </div>

              {/* Solution Display */}
              {solution && (
                <Card title="🎯 Step-by-Step Solution" type="inner">
                  <Steps
                    current={currentStep}
                    direction="vertical"
                    size="small"
                    style={{ marginBottom: 24 }}
                  >
                    {solution.steps.map((step, index) => (
                      <Step
                        key={index}
                        title={`Step ${step.step}: ${step.description}`}
                        description={
                          <div>
                            <Paragraph>{step.reasoning}</Paragraph>
                            {step.formula && (
                              <Alert
                                message="Formula"
                                description={<code>{step.formula}</code>}
                                type="info"
                                showIcon={false}
                                style={{ margin: "8px 0" }}
                              />
                            )}
                          </div>
                        }
                      />
                    ))}
                  </Steps>

                  <Alert
                    message="Final Answer"
                    description={solution.finalAnswer}
                    type="success"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />

                  {/* Navigation */}
                  <Space>
                    <Button
                      disabled={currentStep <= 0}
                      onClick={() => setCurrentStep(currentStep - 1)}
                    >
                      Previous Step
                    </Button>
                    <Button
                      disabled={currentStep >= solution.steps.length - 1}
                      onClick={() => setCurrentStep(currentStep + 1)}
                    >
                      Next Step
                    </Button>
                  </Space>

                  <Divider />

                  {/* Alternative Methods */}
                  {solution.alternativeMethods.length > 0 && (
                    <div style={{ marginTop: 16 }}>
                      <Title level={5}>🔄 Alternative Methods</Title>
                      <ul>
                        {solution.alternativeMethods.map((method, index) => (
                          <li key={index}>{method}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Common Mistakes */}
                  {solution.commonMistakes.length > 0 && (
                    <div style={{ marginTop: 16 }}>
                      <Title level={5}>⚠️ Common Mistakes to Avoid</Title>
                      <ul>
                        {solution.commonMistakes.map((mistake, index) => (
                          <li key={index}>{mistake}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </Card>
              )}

              {/* Practice Problems */}
              {practiceProblems.length > 0 && (
                <Card title="💪 Practice Problems" type="inner">
                  <List
                    dataSource={practiceProblems}
                    renderItem={(problem) => (
                      <List.Item>
                        <List.Item.Meta
                          title={
                            <div>
                              <Text strong>{problem.content}</Text>
                              <Tag
                                color={
                                  problem.difficulty === "hard"
                                    ? "red"
                                    : problem.difficulty === "medium"
                                    ? "orange"
                                    : "green"
                                }
                                style={{ marginLeft: 8 }}
                              >
                                {problem.difficulty}
                              </Tag>
                            </div>
                          }
                          description={
                            <div>
                              <Space
                                direction="vertical"
                                style={{ width: "100%" }}
                              >
                                <Input
                                  placeholder="Enter your answer..."
                                  value={userAnswer}
                                  onChange={(e) =>
                                    setUserAnswer(e.target.value)
                                  }
                                  suffix={
                                    <Button
                                      type="primary"
                                      size="small"
                                      icon={<SendOutlined />}
                                      onClick={() =>
                                        handleSubmitAnswer(problem.id)
                                      }
                                      disabled={!userAnswer.trim()}
                                    >
                                      Submit
                                    </Button>
                                  }
                                />
                                {problem.hints.length > 0 && (
                                  <div>
                                    <Text type="secondary">
                                      💡 Hint: {problem.hints[0]}
                                    </Text>
                                  </div>
                                )}
                              </Space>
                            </div>
                          }
                        />
                      </List.Item>
                    )}
                  />
                </Card>
              )}
            </Space>
          </Card>
        </Col>

        {/* Progress Sidebar */}
        <Col xs={24} lg={8}>
          <Space direction="vertical" style={{ width: "100%" }} size="large">
            {/* Session Info */}
            {currentSession && (
              <Card title="📊 Current Session" size="small">
                <Space direction="vertical" style={{ width: "100%" }}>
                  <div>
                    <Text strong>Subject:</Text> {currentSession.subject}
                  </div>
                  <div>
                    <Text strong>Time:</Text> {currentSession.totalTime} minutes
                  </div>
                  <div>
                    <Text strong>Problems Solved:</Text>{" "}
                    {currentSession.problemsSolved}
                  </div>
                  <div>
                    <Text strong>Accuracy:</Text>{" "}
                    {currentSession.problemsSolved > 0
                      ? `${Math.round(
                          (currentSession.correctAnswers /
                            currentSession.problemsSolved) *
                            100
                        )}%`
                      : "N/A"}
                  </div>
                  <div>
                    <Text strong>Streak:</Text>{" "}
                    <Tag color="gold" icon={<FireOutlined />}>
                      {currentSession.currentStreak}
                    </Tag>
                  </div>
                </Space>
              </Card>
            )}

            {/* Learning Progress */}
            <Card title="📈 Learning Progress" size="small">
              {progress.length > 0 ? (
                <Space direction="vertical" style={{ width: "100%" }}>
                  {progress.map((prog, index) => (
                    <div key={index}>
                      <div
                        style={{
                          display: "flex",
                          justifyContent: "space-between",
                        }}
                      >
                        <Text strong>{prog.subject}</Text>
                        <Text>{prog.masteryLevel}%</Text>
                      </div>
                      <Progress percent={prog.masteryLevel} size="small" />
                      <div
                        style={{
                          display: "flex",
                          justifyContent: "space-between",
                          fontSize: "12px",
                        }}
                      >
                        <Text type="secondary">
                          {prog.problemsSolved} problems
                        </Text>
                        <Text type="secondary">
                          {prog.averageAccuracy}% accuracy
                        </Text>
                      </div>
                    </div>
                  ))}
                </Space>
              ) : (
                <Text type="secondary">
                  Start solving problems to see your progress!
                </Text>
              )}
            </Card>

            {/* Quick Actions */}
            <Card title="⚡ Quick Actions" size="small">
              <Space direction="vertical" style={{ width: "100%" }}>
                <Button block icon={<TrophyOutlined />}>
                  View Achievements
                </Button>
                <Button block icon={<BookOutlined />}>
                  Study Plan
                </Button>
                <Button block icon={<ClockCircleOutlined />}>
                  Study Timer
                </Button>
              </Space>
            </Card>
          </Space>
        </Col>
      </Row>

      {/* Image Upload Modal */}
      <Modal
        title="Upload Problem Image"
        open={imageUploadVisible}
        onCancel={() => setImageUploadVisible(false)}
        footer={null}
      >
        <Upload.Dragger {...uploadProps}>
          <p className="ant-upload-drag-icon">
            <CameraOutlined />
          </p>
          <p className="ant-upload-text">Click or drag image to upload</p>
          <p className="ant-upload-hint">
            Support for JPG, PNG, PDF files. AI will extract and solve the
            problem automatically.
          </p>
        </Upload.Dragger>
      </Modal>
    </div>
  );
};

export default AITutor;
