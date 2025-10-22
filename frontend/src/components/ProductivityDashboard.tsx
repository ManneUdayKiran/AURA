import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Statistic,
  Progress,
  Table,
  Typography,
  Space,
  Select,
  DatePicker,
  Button,
  List,
  Tag,
  Avatar,
  Alert,
  Tooltip,
  Divider,
  Modal,
  Timeline,
  message,
} from "antd";
import {
  TrophyOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  FireOutlined,
  CalendarOutlined,
  LineChartOutlined,
  BulbOutlined,
  ThunderboltOutlined,
  EyeOutlined,
  BarChartOutlined,
  WarningOutlined,
  RiseOutlined,
  FallOutlined,
  FileTextOutlined,
} from "@ant-design/icons";
import dayjs from "dayjs";
import { taskService } from "../services/taskService";
import productivityAnalyticsService, {
  ProductivityMetrics,
  WeeklyReport,
  FocusSession,
  GoalProgress,
} from "../services/productivityAnalyticsService";

const { Title, Text } = Typography;
const { RangePicker } = DatePicker;

interface ProductivityData {
  date: string;
  completed: number;
  created: number;
  productivity_score: number;
}

interface TaskPattern {
  category: string;
  count: number;
  completion_rate: number;
  average_time: number;
}

interface TimeDistribution {
  hour: string;
  tasks_completed: number;
  productivity_level: string;
}

const ProductivityDashboard: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs, dayjs.Dayjs]>([
    dayjs().subtract(30, "days"),
    dayjs(),
  ]);
  const [productivityData, setProductivityData] = useState<ProductivityData[]>(
    []
  );
  const [taskPatterns, setTaskPatterns] = useState<TaskPattern[]>([]);
  const [timeDistribution, setTimeDistribution] = useState<TimeDistribution[]>(
    []
  );
  const [analytics, setAnalytics] = useState<any>(null);
  const [statistics, setStatistics] = useState<any>(null);

  useEffect(() => {
    loadAnalytics();
  }, [dateRange]);

  const loadAnalytics = async () => {
    try {
      setLoading(true);

      // Load task analytics
      const analyticsResponse = await taskService.getTaskAnalytics();
      setAnalytics(analyticsResponse);

      // Load task statistics
      const statsResponse = await taskService.getTaskStatistics();
      setStatistics(statsResponse);

      // Generate mock productivity data for chart (in real app, this would come from API)
      generateProductivityData();
      generateTaskPatterns();
      generateTimeDistribution();
    } catch (error) {
      console.error("Analytics loading error:", error);
    } finally {
      setLoading(false);
    }
  };

  const generateProductivityData = () => {
    const data: ProductivityData[] = [];
    const startDate = dateRange[0];
    const endDate = dateRange[1];

    for (
      let d = startDate.clone();
      d.isBefore(endDate) || d.isSame(endDate, "day");
      d = d.add(1, "day")
    ) {
      data.push({
        date: d.format("YYYY-MM-DD"),
        completed: Math.floor(Math.random() * 10) + 1,
        created: Math.floor(Math.random() * 15) + 3,
        productivity_score: Math.floor(Math.random() * 40) + 60,
      });
    }
    setProductivityData(data);
  };

  const generateTaskPatterns = () => {
    const patterns: TaskPattern[] = [
      {
        category: "Development",
        count: 45,
        completion_rate: 85,
        average_time: 120,
      },
      {
        category: "Meetings",
        count: 32,
        completion_rate: 95,
        average_time: 60,
      },
      {
        category: "Research",
        count: 28,
        completion_rate: 70,
        average_time: 180,
      },
      {
        category: "Documentation",
        count: 22,
        completion_rate: 80,
        average_time: 90,
      },
      { category: "Review", count: 19, completion_rate: 90, average_time: 45 },
    ];
    setTaskPatterns(patterns);
  };

  const generateTimeDistribution = () => {
    const distribution: TimeDistribution[] = [
      { hour: "09:00", tasks_completed: 8, productivity_level: "High" },
      { hour: "10:00", tasks_completed: 12, productivity_level: "High" },
      { hour: "11:00", tasks_completed: 10, productivity_level: "High" },
      { hour: "14:00", tasks_completed: 6, productivity_level: "Medium" },
      { hour: "15:00", tasks_completed: 9, productivity_level: "High" },
      { hour: "16:00", tasks_completed: 7, productivity_level: "Medium" },
      { hour: "17:00", tasks_completed: 4, productivity_level: "Low" },
    ];
    setTimeDistribution(distribution);
  };

  // Chart configurations commented out for now - will be implemented with recharts
  /*
  const productivityTrendConfig = {
    data: productivityData,
    xField: 'date',
    yField: 'productivity_score',
    smooth: true,
    color: '#1890ff',
    point: {
      size: 4,
      shape: 'circle',
    },
    tooltip: {
      formatter: (datum: any) => ({
        name: 'Productivity Score',
        value: `${datum.productivity_score}%`
      }),
    },
  };

  const taskCompletionConfig = {
    data: productivityData,
    xField: 'date',
    yField: 'completed',
    color: '#52c41a',
    columnWidthRatio: 0.6,
    tooltip: {
      formatter: (datum: any) => ({
        name: 'Tasks Completed',
        value: datum.completed
      }),
    },
  };

  const taskPatternConfig = {
    data: taskPatterns,
    angleField: 'count',
    colorField: 'category',
    radius: 0.8,
    label: {
      type: 'outer',
      content: '{name} ({percentage})',
    },
    interactions: [
      { type: 'element-selected' },
      { type: 'element-active' },
    ],
  };
  */

  const getProductivityLevel = (score: number) => {
    if (score >= 80)
      return { level: "Excellent", color: "#52c41a", icon: <FireOutlined /> };
    if (score >= 60)
      return { level: "Good", color: "#1890ff", icon: <ThunderboltOutlined /> };
    if (score >= 40)
      return {
        level: "Average",
        color: "#fa8c16",
        icon: <ClockCircleOutlined />,
      };
    return {
      level: "Needs Improvement",
      color: "#ff4d4f",
      icon: <BulbOutlined />,
    };
  };

  const currentProductivityScore = statistics?.productivity_score || 75;
  const productivityInfo = getProductivityLevel(currentProductivityScore);

  const columns = [
    {
      title: "Task Category",
      dataIndex: "category",
      key: "category",
      render: (text: string) => <Text strong>{text}</Text>,
    },
    {
      title: "Total Tasks",
      dataIndex: "count",
      key: "count",
      render: (count: number) => <Statistic value={count} />,
    },
    {
      title: "Completion Rate",
      dataIndex: "completion_rate",
      key: "completion_rate",
      render: (rate: number) => (
        <Progress
          percent={rate}
          size="small"
          strokeColor={
            rate >= 80 ? "#52c41a" : rate >= 60 ? "#1890ff" : "#fa8c16"
          }
        />
      ),
    },
    {
      title: "Avg. Time (min)",
      dataIndex: "average_time",
      key: "average_time",
      render: (time: number) => <Text>{time} min</Text>,
    },
  ];

  return (
    <div style={{ padding: "24px" }}>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>Productivity Analytics</Title>
        <Space>
          <Text>Date Range:</Text>
          <RangePicker
            value={dateRange}
            onChange={(dates) =>
              dates && setDateRange(dates as [dayjs.Dayjs, dayjs.Dayjs])
            }
            format="YYYY-MM-DD"
          />
          <Button type="primary" onClick={loadAnalytics} loading={loading}>
            Refresh Analytics
          </Button>
        </Space>
      </div>

      {/* Key Metrics */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="Overall Productivity"
              value={currentProductivityScore}
              suffix="%"
              prefix={productivityInfo.icon}
              valueStyle={{ color: productivityInfo.color }}
            />
            <Tag color={productivityInfo.color} style={{ marginTop: 8 }}>
              {productivityInfo.level}
            </Tag>
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Tasks Completed"
              value={statistics?.completed_tasks || 0}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: "#52c41a" }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Total Time Tracked"
              value={statistics?.average_completion_time || 0}
              suffix="hrs"
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: "#1890ff" }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Completion Rate"
              value={statistics?.completion_rate || 0}
              suffix="%"
              prefix={<TrophyOutlined />}
              valueStyle={{ color: "#fa8c16" }}
            />
          </Card>
        </Col>
      </Row>

      {/* Productivity Trends */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={12}>
          <Card title="Productivity Trend" loading={loading}>
            <div style={{ textAlign: "center", padding: "60px 0" }}>
              <LineChartOutlined
                style={{ fontSize: "48px", color: "#1890ff" }}
              />
              <p>Productivity trend chart will be displayed here</p>
            </div>
          </Card>
        </Col>
        <Col span={12}>
          <Card title="Daily Task Completion" loading={loading}>
            <div style={{ textAlign: "center", padding: "60px 0" }}>
              <BarChartOutlined
                style={{ fontSize: "48px", color: "#52c41a" }}
              />
              <p>Task completion chart will be displayed here</p>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Task Analysis */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={16}>
          <Card title="Task Category Analysis" loading={loading}>
            <Table
              dataSource={taskPatterns}
              columns={columns}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="Task Distribution" loading={loading}>
            <div style={{ textAlign: "center", padding: "60px 0" }}>
              <TrophyOutlined style={{ fontSize: "48px", color: "#faad14" }} />
              <p>Task distribution pie chart will be displayed here</p>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Insights and Recommendations */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={12}>
          <Card title="Productivity Insights" loading={loading}>
            <List
              size="small"
              dataSource={
                analytics?.patterns?.productivity_insights || [
                  "Your most productive hours are 9-11 AM",
                  "Development tasks have the highest completion rate",
                  "Consider breaking down larger research tasks",
                  "Afternoon productivity could be improved",
                ]
              }
              renderItem={(item) => (
                <List.Item>
                  <BulbOutlined style={{ color: "#fa8c16", marginRight: 8 }} />
                  <Text>{item}</Text>
                </List.Item>
              )}
            />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="Recommendations" loading={loading}>
            <List
              size="small"
              dataSource={
                analytics?.recommendations || [
                  "Schedule important tasks during your peak hours (9-11 AM)",
                  "Take breaks between intensive research sessions",
                  "Use time blocking for better focus",
                  "Set realistic daily task limits",
                ]
              }
              renderItem={(item) => (
                <List.Item>
                  <ThunderboltOutlined
                    style={{ color: "#52c41a", marginRight: 8 }}
                  />
                  <Text>{item}</Text>
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>

      {/* Peak Performance Times */}
      <Card title="Peak Performance Times" loading={loading}>
        <Row gutter={16}>
          {timeDistribution.map((time) => (
            <Col span={3} key={time.hour}>
              <Card size="small" style={{ textAlign: "center" }}>
                <Text strong>{time.hour}</Text>
                <br />
                <Text type="secondary">{time.tasks_completed} tasks</Text>
                <br />
                <Tag
                  color={
                    time.productivity_level === "High"
                      ? "green"
                      : time.productivity_level === "Medium"
                      ? "orange"
                      : "red"
                  }
                  style={{ marginTop: 4 }}
                >
                  {time.productivity_level}
                </Tag>
              </Card>
            </Col>
          ))}
        </Row>
      </Card>

      {/* Achievement Alerts */}
      {currentProductivityScore >= 80 && (
        <Alert
          message="🎉 Excellent Productivity!"
          description="You're performing exceptionally well. Keep up the great work!"
          type="success"
          showIcon
          closable
          style={{ marginTop: 16 }}
        />
      )}

      {statistics?.completion_rate >= 90 && (
        <Alert
          message="🏆 High Task Completion Rate!"
          description="You're completing tasks at an impressive rate. Consider taking on more challenging goals."
          type="info"
          showIcon
          closable
          style={{ marginTop: 16 }}
        />
      )}
    </div>
  );
};

export default ProductivityDashboard;
