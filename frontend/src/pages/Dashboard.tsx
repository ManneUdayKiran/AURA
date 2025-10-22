import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  Row,
  Col,
  Card,
  Statistic,
  Progress,
  List,
  Avatar,
  Badge,
  Spin,
  message,
  Typography,
  Tag,
  Button,
  Empty,
  Space,
  Descriptions,
} from "antd";
import {
  CheckCircleOutlined,
  ClockCircleOutlined,
  MessageOutlined,
  TrophyOutlined,
  CalendarOutlined,
  UserOutlined,
  ExclamationCircleOutlined,
  RocketOutlined,
  BookOutlined,
  BulbOutlined,
  LinkOutlined,
  FileTextOutlined,
} from "@ant-design/icons";
import {
  taskService,
  Task,
  TaskStatistics,
  TaskAnalytics,
} from "../services/taskService";
import recommendationService, {
  RecommendationsResponse,
  JobRecommendation,
  CourseRecommendation,
} from "../services/recommendationService";
import { useAppSelector } from "../hooks";
import styles from "./Dashboard.module.css";

const { Title, Text } = Typography;

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAppSelector((state) => state.auth);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState<TaskStatistics | null>(null);
  const [analytics, setAnalytics] = useState<TaskAnalytics | null>(null);
  const [recentTasks, setRecentTasks] = useState<Task[]>([]);
  const [upcomingTasks, setUpcomingTasks] = useState<Task[]>([]);
  const [overdueTasks, setOverdueTasks] = useState<Task[]>([]);
  const [activeTasks, setActiveTasks] = useState<Task[]>([]);
  const [recommendations, setRecommendations] =
    useState<RecommendationsResponse | null>(null);
  const [loadingRecommendations, setLoadingRecommendations] = useState(false);

  useEffect(() => {
    loadDashboardData();
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    setLoadingRecommendations(true);
    try {
      const data = await recommendationService.getRecommendations();
      setRecommendations(data);
    } catch (error) {
      console.error("Failed to load recommendations", error);
    } finally {
      setLoadingRecommendations(false);
    }
  };

  const loadDashboardData = async () => {
    try {
      setLoading(true);

      // Load all dashboard data with individual error handling
      let statisticsData = null;
      let analyticsData = null;
      let allTasks: Task[] = [];
      let upcoming: Task[] = [];
      let overdue: Task[] = [];
      let active: Task[] = [];

      try {
        console.log("Fetching task statistics...");
        statisticsData = await taskService.getTaskStatistics();
        console.log("Statistics loaded successfully:", statisticsData);
      } catch (error) {
        console.error("Failed to load statistics:", error);
      }

      try {
        console.log("Fetching task analytics...");
        analyticsData = await taskService.getTaskAnalytics();
        console.log("Analytics loaded successfully:", analyticsData);
      } catch (error) {
        console.error("Failed to load analytics:", error);
      }

      try {
        console.log("Fetching all tasks...");
        allTasks = await taskService.getTasks();
        console.log(
          "Tasks loaded successfully:",
          (allTasks || []).length,
          "tasks"
        );
      } catch (error) {
        console.error("Failed to load tasks:", error);
        allTasks = []; // Ensure allTasks is always an array
      }

      try {
        console.log("Fetching upcoming tasks...");
        upcoming = await taskService.getUpcomingTasks(7);
        console.log(
          "Upcoming tasks loaded successfully:",
          upcoming.length,
          "tasks"
        );
      } catch (error) {
        console.error("Failed to load upcoming tasks:", error);
        upcoming = []; // Ensure upcoming is always an array
      }

      try {
        console.log("Fetching overdue tasks...");
        overdue = await taskService.getOverdueTasks();
        console.log(
          "Overdue tasks loaded successfully:",
          overdue.length,
          "tasks"
        );
      } catch (error) {
        console.error("Failed to load overdue tasks:", error);
        overdue = []; // Ensure overdue is always an array
      }

      try {
        console.log("Fetching active tasks...");
        active = await taskService.getActiveTasks();
        console.log(
          "Active tasks loaded successfully:",
          active.length,
          "tasks"
        );
      } catch (error) {
        console.error("Failed to load active tasks:", error);
      }

      setStats(statisticsData);
      setAnalytics(analyticsData);

      // Get recent tasks (last 5 tasks, sorted by updated_at)
      const sortedTasks = allTasks
        .sort(
          (a, b) =>
            new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
        )
        .slice(0, 5);
      setRecentTasks(sortedTasks);

      setUpcomingTasks(upcoming);
      setOverdueTasks(overdue);
      setActiveTasks(active);
    } catch (error) {
      console.error("Error loading dashboard data:", error);

      // Log more details about the error
      if (error instanceof Error) {
        console.error("Error message:", error.message);
        console.error("Error stack:", error.stack);
      }

      // Check if it's an authentication error
      if (
        error instanceof Error &&
        (error.message.includes("401") ||
          error.message.includes("Not authenticated"))
      ) {
        message.error(
          "Please log in to access the dashboard. Click 'Sign In' to continue."
        );
      } else if (
        error instanceof Error &&
        error.message.includes("Network Error")
      ) {
        message.error(
          "Cannot connect to server. Please ensure the backend is running."
        );
      } else {
        message.error(
          `Failed to load dashboard data: ${
            error instanceof Error ? error.message : "Unknown error"
          }`
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const formatTimeAgo = (dateString: string): string => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInMinutes = Math.floor(
      (now.getTime() - date.getTime()) / (1000 * 60)
    );

    if (diffInMinutes < 1) return "Just now";
    if (diffInMinutes < 60) return `${diffInMinutes} minutes ago`;

    const diffInHours = Math.floor(diffInMinutes / 60);
    if (diffInHours < 24) return `${diffInHours} hours ago`;

    const diffInDays = Math.floor(diffInHours / 24);
    return `${diffInDays} days ago`;
  };

  const getTaskStatusBadge = (status: string) => {
    switch (status) {
      case "completed":
        return "success";
      case "in_progress":
        return "processing";
      case "cancelled":
        return "error";
      default:
        return "default";
    }
  };

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <Spin size="large" />
        <p className={styles.loadingText}>Loading dashboard...</p>
      </div>
    );
  }

  // Show welcome message if no data loaded (likely due to no authentication or no tasks)
  const hasNoData =
    !stats &&
    (recentTasks || []).length === 0 &&
    (upcomingTasks || []).length === 0;

  if (hasNoData) {
    return (
      <div className={styles.dashboardContainer}>
        <h1 className={styles.dashboardTitle}>Welcome to Your Dashboard</h1>

        <Card className={styles.welcomeCard}>
          <div className={styles.welcomeContent}>
            <h2>Get Started with AURA</h2>
            <p>
              It looks like you don't have any tasks yet or you may need to log
              in to see your data.
            </p>
            <div className={styles.welcomeActions}>
              <p>
                <strong>To get started:</strong>
              </p>
              <ul>
                <li>Make sure you're logged in to your account</li>
                <li>Create your first task in the Tasks section</li>
                <li>
                  Use AI suggestions to get personalized task recommendations
                </li>
              </ul>
            </div>
          </div>
        </Card>

        <Row gutter={[16, 16]} style={{ marginTop: "24px" }}>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Total Tasks"
                value={0}
                prefix={<CheckCircleOutlined style={{ color: "#52c41a" }} />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Completed"
                value={0}
                prefix={<CheckCircleOutlined style={{ color: "#52c41a" }} />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="In Progress"
                value={0}
                prefix={<ClockCircleOutlined style={{ color: "#1890ff" }} />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="Productivity"
                value={0}
                suffix="%"
                prefix={<TrophyOutlined style={{ color: "#fa8c16" }} />}
              />
            </Card>
          </Col>
        </Row>
      </div>
    );
  }

  return (
    <div className={styles.dashboardContainer}>
      <h1 className={styles.dashboardTitle}>Dashboard</h1>

      {/* Statistics Cards */}
      <Row gutter={[16, 16]} style={{ marginBottom: "32px" }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Tasks Completed"
              value={stats?.completed_tasks || 0}
              prefix={<CheckCircleOutlined style={{ color: "#52c41a" }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="In Progress"
              value={stats?.in_progress_tasks || 0}
              prefix={<ClockCircleOutlined style={{ color: "#1890ff" }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Overdue Tasks"
              value={(overdueTasks || []).length}
              prefix={
                <ExclamationCircleOutlined style={{ color: "#ff4d4f" }} />
              }
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Productivity Score"
              value={Math.round(stats?.productivity_score || 0)}
              suffix="%"
              prefix={<TrophyOutlined style={{ color: "#fa8c16" }} />}
            />
            <Progress
              percent={Math.round(stats?.productivity_score || 0)}
              showInfo={false}
              strokeColor="#fa8c16"
              style={{ marginTop: "8px" }}
            />
          </Card>
        </Col>
      </Row>

      {/* User Info Card */}
      <Row gutter={[16, 16]} style={{ marginTop: "24px" }}>
        <Col xs={24}>
          <Card
            title={
              <Space>
                <UserOutlined />
                <span>
                  Welcome back, {user?.full_name || user?.name || user?.email}!
                </span>
              </Space>
            }
          >
            <Descriptions column={{ xs: 1, sm: 2, md: 3 }} bordered>
              <Descriptions.Item label="Email">{user?.email}</Descriptions.Item>
              <Descriptions.Item label="Account Status">
                <Badge status="success" text="Active" />
              </Descriptions.Item>
              <Descriptions.Item label="Member Since">
                {user?.created_at
                  ? new Date(user.created_at).toLocaleDateString()
                  : "N/A"}
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>
      </Row>

      {/* Job and Course Recommendations */}
      <Row gutter={[16, 16]} style={{ marginTop: "24px" }}>
        <Col xs={24}>
          <Card
            title={
              <Space>
                <RocketOutlined />
                <span>Personalized Recommendations</span>
              </Space>
            }
            extra={
              <Button
                icon={<RocketOutlined />}
                onClick={loadRecommendations}
                loading={loadingRecommendations}
              >
                Refresh
              </Button>
            }
          >
            {loadingRecommendations ? (
              <div style={{ textAlign: "center", padding: "40px" }}>
                <Spin size="large" />
                <p style={{ marginTop: "16px" }}>
                  Analyzing your profile and generating recommendations...
                </p>
              </div>
            ) : recommendations ? (
              <>
                {recommendations.fallback_mode && (
                  <Badge.Ribbon
                    text="Upload Resume for Better Recommendations"
                    color="orange"
                  >
                    <div
                      style={{
                        padding: "16px",
                        marginBottom: "16px",
                        background: "#fff7e6",
                        border: "1px solid #ffd591",
                        borderRadius: "8px",
                      }}
                    >
                      <FileTextOutlined style={{ marginRight: "8px" }} />
                      {recommendations.message}
                      <Button type="link" onClick={() => navigate("/profile")}>
                        Go to Profile to Upload Resume
                      </Button>
                    </div>
                  </Badge.Ribbon>
                )}

                {/* Skill Gap Analysis */}
                {recommendations.skill_gap_analysis && (
                  <Card
                    title={
                      <Space>
                        <TrophyOutlined />
                        <span>Skill Gap Analysis</span>
                      </Space>
                    }
                    style={{ marginBottom: 24 }}
                  >
                    <Row gutter={16}>
                      <Col span={12}>
                        <Descriptions column={1}>
                          <Descriptions.Item label="Skills Matched">
                            <Tag color="success">
                              {
                                recommendations.skill_gap_analysis
                                  .skill_match_count
                              }{" "}
                              /{" "}
                              {
                                recommendations.skill_gap_analysis
                                  .total_required
                              }
                            </Tag>
                          </Descriptions.Item>
                          <Descriptions.Item label="Skill Coverage">
                            <Progress
                              percent={
                                100 -
                                recommendations.skill_gap_analysis
                                  .gap_percentage
                              }
                              status={
                                recommendations.skill_gap_analysis
                                  .gap_percentage > 50
                                  ? "exception"
                                  : "success"
                              }
                            />
                          </Descriptions.Item>
                        </Descriptions>
                      </Col>
                      <Col span={12}>
                        <div>
                          <Text strong>Missing Skills:</Text>
                          <div style={{ marginTop: 8 }}>
                            {recommendations.skill_gap_analysis.missing_skills
                              .slice(0, 8)
                              .map((skill) => (
                                <Tag
                                  key={skill}
                                  color="red"
                                  style={{ marginBottom: 4 }}
                                >
                                  {skill}
                                </Tag>
                              ))}
                            {recommendations.skill_gap_analysis.missing_skills
                              .length > 8 && (
                              <Tag>
                                +
                                {recommendations.skill_gap_analysis
                                  .missing_skills.length - 8}{" "}
                                more
                              </Tag>
                            )}
                          </div>
                        </div>
                      </Col>
                    </Row>
                  </Card>
                )}

                <Row gutter={[16, 16]}>
                  {/* Job Recommendations */}
                  <Col xs={24} lg={12}>
                    <Card
                      title={
                        <Space>
                          <BulbOutlined />
                          <span>Top Job Matches</span>
                        </Space>
                      }
                      style={{ height: "100%" }}
                    >
                      {recommendations.job_recommendations.length > 0 ? (
                        <List
                          dataSource={recommendations.job_recommendations.slice(
                            0,
                            3
                          )}
                          renderItem={(job: JobRecommendation) => (
                            <List.Item
                              actions={[
                                <Button
                                  type="link"
                                  href={job.url}
                                  target="_blank"
                                  icon={<LinkOutlined />}
                                >
                                  View
                                </Button>,
                              ]}
                            >
                              <List.Item.Meta
                                title={
                                  <Space>
                                    <span>{job.title}</span>
                                    <Tag color="blue">
                                      {job.match_score}% Match
                                    </Tag>
                                  </Space>
                                }
                                description={
                                  <div>
                                    <div>
                                      <strong>{job.company}</strong> -{" "}
                                      {job.location}
                                    </div>
                                    <div style={{ marginTop: 8 }}>
                                      <Text type="success">Matching: </Text>
                                      {job.matching_skills
                                        .slice(0, 3)
                                        .map((skill) => (
                                          <Tag
                                            key={skill}
                                            color="green"
                                            size="small"
                                          >
                                            {skill}
                                          </Tag>
                                        ))}
                                      {job.matching_skills.length > 3 && (
                                        <Tag size="small">
                                          +{job.matching_skills.length - 3}
                                        </Tag>
                                      )}
                                    </div>
                                  </div>
                                }
                              />
                            </List.Item>
                          )}
                        />
                      ) : (
                        <Empty
                          description="No job recommendations available. Upload your resume in Profile to get personalized job matches!"
                          image={Empty.PRESENTED_IMAGE_SIMPLE}
                        />
                      )}
                      {recommendations.job_recommendations.length > 3 && (
                        <Button
                          type="link"
                          onClick={() => navigate("/profile")}
                          block
                        >
                          View All {recommendations.job_recommendations.length}{" "}
                          Recommendations
                        </Button>
                      )}
                    </Card>
                  </Col>

                  {/* Course Recommendations */}
                  <Col xs={24} lg={12}>
                    <Card
                      title={
                        <Space>
                          <BookOutlined />
                          <span>Recommended Courses</span>
                        </Space>
                      }
                      style={{ height: "100%" }}
                    >
                      {recommendations.course_recommendations.length > 0 ? (
                        <List
                          dataSource={recommendations.course_recommendations.slice(
                            0,
                            3
                          )}
                          renderItem={(course: CourseRecommendation) => (
                            <List.Item
                              actions={[
                                <Button
                                  type="link"
                                  href={course.url}
                                  target="_blank"
                                  icon={<LinkOutlined />}
                                >
                                  Enroll
                                </Button>,
                              ]}
                            >
                              <List.Item.Meta
                                avatar={
                                  course.image_url && (
                                    <Avatar
                                      src={course.image_url}
                                      shape="square"
                                      size={64}
                                    />
                                  )
                                }
                                title={course.name}
                                description={
                                  <div>
                                    <div>
                                      <Tag color="blue">{course.partner}</Tag>
                                      {course.fills_skill_gap && (
                                        <Tag color="orange">
                                          Fills: {course.fills_skill_gap}
                                        </Tag>
                                      )}
                                    </div>
                                    {course.workload && (
                                      <div
                                        style={{
                                          marginTop: 4,
                                          fontSize: "12px",
                                        }}
                                      >
                                        <CalendarOutlined /> {course.workload}
                                      </div>
                                    )}
                                  </div>
                                }
                              />
                            </List.Item>
                          )}
                        />
                      ) : (
                        <Empty
                          description="No course recommendations available."
                          image={Empty.PRESENTED_IMAGE_SIMPLE}
                        />
                      )}
                      {recommendations.course_recommendations.length > 3 && (
                        <Button
                          type="link"
                          onClick={() => navigate("/profile")}
                          block
                        >
                          View All{" "}
                          {recommendations.course_recommendations.length}{" "}
                          Courses
                        </Button>
                      )}
                    </Card>
                  </Col>
                </Row>
              </>
            ) : (
              <Empty
                description="Unable to load recommendations. Please try again later."
                image={Empty.PRESENTED_IMAGE_SIMPLE}
              />
            )}
          </Card>
        </Col>
      </Row>

      {/* Additional Analytics Section */}
      {analytics && (
        <Row gutter={[16, 16]} style={{ marginTop: "24px" }}>
          <Col xs={24}>
            <Card title="Productivity Insights">
              <Row gutter={[16, 16]}>
                <Col xs={24} sm={8}>
                  <Statistic
                    title="Total Tasks"
                    value={stats?.total_tasks || 0}
                    prefix={<MessageOutlined />}
                  />
                </Col>
                <Col xs={24} sm={8}>
                  <Statistic
                    title="Completion Rate"
                    value={Math.round(stats?.completion_rate || 0)}
                    suffix="%"
                    prefix={<CheckCircleOutlined />}
                  />
                </Col>
                <Col xs={24} sm={8}>
                  <Statistic
                    title="Average Completion Time"
                    value={Math.round(stats?.average_completion_time || 0)}
                    suffix=" hours"
                    prefix={<ClockCircleOutlined />}
                  />
                </Col>
              </Row>

              {(overdueTasks || []).length > 0 && (
                <div style={{ marginTop: "16px" }}>
                  <h4 style={{ color: "#ff4d4f", marginBottom: "8px" }}>
                    ⚠️ {(overdueTasks || []).length} Overdue Task(s) - Needs
                    Attention!
                  </h4>
                  <List
                    size="small"
                    dataSource={(overdueTasks || []).slice(0, 3)}
                    renderItem={(task) => {
                      const dueDate = new Date(task.due_date || "");
                      const daysOverdue = Math.ceil(
                        (Date.now() - dueDate.getTime()) / (1000 * 60 * 60 * 24)
                      );

                      return (
                        <List.Item style={{ padding: "4px 0" }}>
                          <span>
                            <Badge status="error" />
                            {task.title} -
                            <span
                              style={{ color: "#ff4d4f", fontWeight: "bold" }}
                            >
                              {daysOverdue} day(s) overdue
                            </span>
                          </span>
                        </List.Item>
                      );
                    }}
                  />
                  {(overdueTasks || []).length > 3 && (
                    <p style={{ marginTop: "8px", color: "#666" }}>
                      And {(overdueTasks || []).length - 3} more overdue
                      tasks...
                    </p>
                  )}
                </div>
              )}
            </Card>
          </Col>
        </Row>
      )}
    </div>
  );
};

export default Dashboard;
