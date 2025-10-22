/**
 * Task Orchestrator Component
 * Advanced AI-powered task orchestration and optimization
 */
import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Button,
  Select,
  DatePicker,
  TimePicker,
  Switch,
  Typography,
  Space,
  Alert,
  Spin,
  Timeline,
  Progress,
  Statistic,
  Badge,
  Tag,
  List,
  Divider,
  Modal,
  Tooltip,
  Collapse,
  Tabs,
} from "antd";
import {
  RobotOutlined,
  ClockCircleOutlined,
  ThunderboltOutlined,
  BranchesOutlined,
  BulbOutlined,
  BarChartOutlined,
  PlayCircleOutlined,
  SettingOutlined,
  CheckCircleOutlined,
  FireOutlined,
  LinkOutlined,
  GroupOutlined,
} from "@ant-design/icons";
import dayjs, { Dayjs } from "dayjs";
import styles from "./TaskOrchestrator.module.css";
import { taskOrchestratorService } from "../../services/taskOrchestratorService";

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;
const { Panel } = Collapse;
const { TabPane } = Tabs;

interface ScheduleBlock {
  start_time: string;
  end_time: string;
  task_id?: string;
  task_title: string;
  block_type: string;
  estimated_duration: number;
  required_energy: string;
  complexity: string;
  priority_score: number;
  context_tags: string[];
}

interface BreakBlock {
  start_time: string;
  end_time: string;
  break_type: string;
  purpose: string;
  duration: number;
}

interface OptimizedSchedule {
  date: string;
  schedule_blocks: ScheduleBlock[];
  break_intervals: BreakBlock[];
  metrics: {
    total_productive_time: number;
    estimated_completion_rate: number;
    optimization_score: number;
  };
  energy_distribution: Record<string, number>;
  recommendations: string[];
}

interface TaskDependency {
  from_task_id: string;
  to_task_id: string;
  dependency_type: string;
  strength: number;
  reason: string;
  auto_detected: boolean;
}

interface OptimizationInsights {
  analysis_period: string;
  dependencies_analysis: {
    total_dependencies: number;
    strong_dependencies: number;
    dependency_types: Record<string, number>;
  };
  prioritization_analysis: {
    total_tasks: number;
    bottlenecks_identified: number;
    optimization_confidence: number;
    key_recommendations: string[];
  };
  batching_opportunities: {
    total_batches: number;
    largest_batch_size: number;
    batch_categories: string[];
  };
  schedule_optimization: {
    today_productivity_score: number;
    total_planned_work: number;
    energy_distribution: Record<string, number>;
    key_recommendations: string[];
  };
  overall_insights: string[];
}

const TaskOrchestrator: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [optimizedSchedule, setOptimizedSchedule] =
    useState<OptimizedSchedule | null>(null);
  const [dependencies, setDependencies] = useState<TaskDependency[]>([]);
  const [insights, setInsights] = useState<OptimizationInsights | null>(null);
  const [taskBatches, setTaskBatches] = useState<Record<string, string[]>>({});

  // Configuration state
  const [selectedDate, setSelectedDate] = useState<Dayjs>(dayjs());
  const [workStartHour, setWorkStartHour] = useState(9);
  const [workEndHour, setWorkEndHour] = useState(17);
  const [maxFocusDuration, setMaxFocusDuration] = useState(90);
  const [breakFrequency, setBreakFrequency] = useState(25);

  // UI state
  const [activeTab, setActiveTab] = useState("schedule");
  const [settingsVisible, setSettingsVisible] = useState(false);
  const [optimizationApplied, setOptimizationApplied] = useState(false);

  // Mock user ID - in real app would come from auth
  const userId = "user123";

  useEffect(() => {
    loadOptimizationData();
  }, [
    selectedDate,
    workStartHour,
    workEndHour,
    maxFocusDuration,
    breakFrequency,
  ]);

  const loadOptimizationData = async () => {
    setLoading(true);
    try {
      await Promise.all([
        loadOptimizedSchedule(),
        loadDependencies(),
        loadInsights(),
        loadTaskBatches(),
      ]);
    } catch (error) {
      console.error("Error loading optimization data:", error);
    } finally {
      setLoading(false);
    }
  };

  const loadOptimizedSchedule = async () => {
    try {
      // TODO: Integrate with backend once types are aligned
      // const schedule = await taskOrchestratorService.optimizeSchedule(
      //   userId,
      //   selectedDate.format('YYYY-MM-DD'),
      //   {
      //     startHour: workStartHour,
      //     endHour: workEndHour,
      //     maxFocusDuration,
      //     breakFrequency
      //   }
      // );
      // setOptimizedSchedule(schedule);

      // Use mock data for now
      setOptimizedSchedule(generateMockSchedule());
    } catch (error) {
      console.error("Error loading optimized schedule:", error);
      setOptimizedSchedule(generateMockSchedule());
    }
  };

  const loadDependencies = async () => {
    try {
      const deps = await taskOrchestratorService.getTaskDependencies(userId);
      setDependencies(deps);
    } catch (error) {
      console.error("Error loading dependencies:", error);
      // Use mock data on error for demo
      setDependencies(generateMockDependencies());
    }
  };

  const loadInsights = async () => {
    try {
      const insightsData = await taskOrchestratorService.getInsights(
        userId,
        30
      );
      setInsights(insightsData);
    } catch (error) {
      console.error("Error loading insights:", error);
      // Use mock data on error for demo
      setInsights(generateMockInsights());
    }
  };

  const loadTaskBatches = async () => {
    try {
      const response = await fetch(
        `/api/v1/task-orchestrator/batch-tasks?user_id=${userId}`
      );

      if (response.ok) {
        const batches = await response.json();
        setTaskBatches(batches);
      }
    } catch (error) {
      console.error("Error loading task batches:", error);
    }
  };

  const applyOptimization = async () => {
    setLoading(true);
    try {
      const response = await fetch(
        `/api/v1/task-orchestrator/apply-optimization?` +
          `user_id=${userId}&` +
          `apply_prioritization=true&` +
          `apply_batching=true`,
        { method: "POST" }
      );

      if (response.ok) {
        const result = await response.json();
        setOptimizationApplied(true);

        // Reload data to reflect changes
        await loadOptimizationData();
      }
    } catch (error) {
      console.error("Error applying optimization:", error);
    } finally {
      setLoading(false);
    }
  };

  const getBlockTypeIcon = (blockType: string) => {
    const icons = {
      work: <ClockCircleOutlined className={styles.workIcon} />,
      deep_work: <ThunderboltOutlined className={styles.deepWorkIcon} />,
      admin: <SettingOutlined className={styles.adminIcon} />,
      break: <FireOutlined className={styles.breakIcon} />,
    };
    return icons[blockType] || <ClockCircleOutlined />;
  };

  const getEnergyLevelColor = (energyLevel: string) => {
    const colors = {
      high: "#52c41a",
      medium: "#fa8c16",
      low: "#1890ff",
    };
    return colors[energyLevel] || "#666";
  };

  const getComplexityBadge = (complexity: string) => {
    const configs = {
      simple: { color: "green", text: "Simple" },
      moderate: { color: "blue", text: "Moderate" },
      complex: { color: "orange", text: "Complex" },
      project: { color: "red", text: "Project" },
    };
    const config = configs[complexity] || { color: "default", text: "Unknown" };
    return <Badge color={config.color} text={config.text} />;
  };

  const getDependencyTypeIcon = (type: string) => {
    const icons = {
      blocks: <BranchesOutlined style={{ color: "#ff4d4f" }} />,
      enables: <PlayCircleOutlined style={{ color: "#52c41a" }} />,
      prerequisite: <LinkOutlined style={{ color: "#fa8c16" }} />,
      related: <GroupOutlined style={{ color: "#1890ff" }} />,
    };
    return icons[type] || <LinkOutlined />;
  };

  const renderScheduleTimeline = () => {
    if (!optimizedSchedule?.schedule_blocks.length) {
      return (
        <div className={styles.emptyState}>
          <RobotOutlined className={styles.emptyIcon} />
          <Text type="secondary">
            No optimized schedule available. Add some tasks to get started!
          </Text>
        </div>
      );
    }

    return (
      <Timeline mode="left" className={styles.scheduleTimeline}>
        {optimizedSchedule.schedule_blocks.map((block, index) => (
          <Timeline.Item
            key={index}
            dot={getBlockTypeIcon(block.block_type)}
            label={
              <Space direction="vertical" size={4}>
                <Text strong>{dayjs(block.start_time).format("HH:mm")}</Text>
                <Text type="secondary">{block.estimated_duration}min</Text>
              </Space>
            }
          >
            <Card size="small" className={styles.scheduleBlock}>
              <Space direction="vertical" className={styles.fullWidth}>
                <Space justify="space-between" className={styles.fullWidth}>
                  <Text strong className={styles.taskTitle}>
                    {block.task_title}
                  </Text>
                  <Space>
                    {getComplexityBadge(block.complexity)}
                    <Tag color={getEnergyLevelColor(block.required_energy)}>
                      {block.required_energy} energy
                    </Tag>
                  </Space>
                </Space>

                <Progress
                  percent={Math.round(block.priority_score * 100)}
                  size="small"
                  format={() =>
                    `Priority ${Math.round(block.priority_score * 100)}%`
                  }
                />

                {block.context_tags.length > 0 && (
                  <Space wrap>
                    {block.context_tags.map((tag) => (
                      <Tag key={tag} size="small">
                        {tag}
                      </Tag>
                    ))}
                  </Space>
                )}
              </Space>
            </Card>
          </Timeline.Item>
        ))}

        {/* Add break intervals */}
        {optimizedSchedule.break_intervals.map((breakBlock, index) => (
          <Timeline.Item
            key={`break-${index}`}
            dot={<FireOutlined className={styles.breakIcon} />}
            label={
              <Space direction="vertical" size={4}>
                <Text>{dayjs(breakBlock.start_time).format("HH:mm")}</Text>
                <Text type="secondary">{breakBlock.duration}min</Text>
              </Space>
            }
          >
            <Card size="small" className={styles.breakBlock}>
              <Text type="secondary">{breakBlock.break_type} break</Text>
              <br />
              <Text type="secondary" style={{ fontSize: "12px" }}>
                {breakBlock.purpose}
              </Text>
            </Card>
          </Timeline.Item>
        ))}
      </Timeline>
    );
  };

  const renderDependencyGraph = () => {
    if (!dependencies.length) {
      return (
        <Alert
          message="No Dependencies Detected"
          description="AI analysis found no significant dependencies between your current tasks."
          type="info"
          showIcon
        />
      );
    }

    return (
      <List
        dataSource={dependencies}
        renderItem={(dep) => (
          <List.Item>
            <List.Item.Meta
              avatar={getDependencyTypeIcon(dep.dependency_type)}
              title={
                <Space>
                  <Text>
                    {dep.dependency_type.charAt(0).toUpperCase() +
                      dep.dependency_type.slice(1)}
                  </Text>
                  <Progress
                    type="circle"
                    size={24}
                    percent={Math.round(dep.strength * 100)}
                    format={() => ""}
                  />
                </Space>
              }
              description={
                <Space direction="vertical" size={4}>
                  <Text type="secondary">{dep.reason}</Text>
                  <Space>
                    <Tag color="blue">From: {dep.from_task_id}</Tag>
                    <Tag color="green">To: {dep.to_task_id}</Tag>
                    {dep.auto_detected && (
                      <Tag color="orange">Auto-detected</Tag>
                    )}
                  </Space>
                </Space>
              }
            />
          </List.Item>
        )}
      />
    );
  };

  const renderInsightsSummary = () => {
    if (!insights) return null;

    return (
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Dependencies Found"
              value={insights.dependencies_analysis.total_dependencies}
              prefix={<BranchesOutlined />}
              valueStyle={{ color: "#1890ff" }}
            />
            <Text type="secondary" style={{ fontSize: "12px" }}>
              {insights.dependencies_analysis.strong_dependencies} strong
              relationships
            </Text>
          </Card>
        </Col>

        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Optimization Score"
              value={Math.round(
                insights.prioritization_analysis.optimization_confidence * 100
              )}
              suffix="%"
              prefix={<RobotOutlined />}
              valueStyle={{ color: "#52c41a" }}
            />
            <Text type="secondary" style={{ fontSize: "12px" }}>
              {insights.prioritization_analysis.total_tasks} tasks analyzed
            </Text>
          </Card>
        </Col>

        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Batch Opportunities"
              value={insights.batching_opportunities.total_batches}
              prefix={<GroupOutlined />}
              valueStyle={{ color: "#fa8c16" }}
            />
            <Text type="secondary" style={{ fontSize: "12px" }}>
              Largest batch:{" "}
              {insights.batching_opportunities.largest_batch_size} tasks
            </Text>
          </Card>
        </Col>

        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Today's Productivity"
              value={Math.round(
                insights.schedule_optimization.today_productivity_score * 100
              )}
              suffix="%"
              prefix={<BarChartOutlined />}
              valueStyle={{ color: "#722ed1" }}
            />
            <Text type="secondary" style={{ fontSize: "12px" }}>
              {Math.floor(
                insights.schedule_optimization.total_planned_work / 60
              )}
              h planned work
            </Text>
          </Card>
        </Col>
      </Row>
    );
  };

  const renderBatchingSuggestions = () => {
    if (!Object.keys(taskBatches).length) {
      return (
        <Alert
          message="No Batching Opportunities"
          description="No similar tasks found that could benefit from batch processing."
          type="info"
          showIcon
        />
      );
    }

    return (
      <List
        dataSource={Object.entries(taskBatches)}
        renderItem={([batchKey, taskIds]) => (
          <List.Item>
            <List.Item.Meta
              avatar={<GroupOutlined className={styles.batchIcon} />}
              title={
                <Space>
                  <Text strong>
                    {batchKey.replace(/_/g, " ").toUpperCase()}
                  </Text>
                  <Badge
                    count={taskIds.length}
                    style={{ backgroundColor: "#52c41a" }}
                  />
                </Space>
              }
              description={
                <Space direction="vertical" size={8}>
                  <Text type="secondary">
                    Process these {taskIds.length} similar tasks together for
                    better efficiency
                  </Text>
                  <Space wrap>
                    {taskIds.slice(0, 3).map((taskId) => (
                      <Tag key={taskId}>{taskId}</Tag>
                    ))}
                    {taskIds.length > 3 && (
                      <Tag>+{taskIds.length - 3} more</Tag>
                    )}
                  </Space>
                </Space>
              }
            />
          </List.Item>
        )}
      />
    );
  };

  return (
    <div className={styles.taskOrchestrator}>
      <div className={styles.header}>
        <Title level={2}>
          <RobotOutlined /> AI Task Orchestrator
        </Title>
        <Paragraph>
          Advanced AI-powered task orchestration with dependency detection,
          intelligent scheduling, and productivity optimization.
        </Paragraph>
      </div>

      {/* Control Panel */}
      <Card className={styles.controlPanel}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={8} md={6}>
            <Space>
              <Text strong>Date:</Text>
              <DatePicker
                value={selectedDate}
                onChange={setSelectedDate}
                format="YYYY-MM-DD"
              />
            </Space>
          </Col>

          <Col xs={24} sm={8} md={6}>
            <Space>
              <Text strong>Work Hours:</Text>
              <TimePicker.RangePicker
                value={[dayjs().hour(workStartHour), dayjs().hour(workEndHour)]}
                onChange={(times) => {
                  if (times && times[0] && times[1]) {
                    setWorkStartHour(times[0].hour());
                    setWorkEndHour(times[1].hour());
                  }
                }}
                format="HH:00"
                hourStep={1}
              />
            </Space>
          </Col>

          <Col xs={24} sm={8} md={4}>
            <Button
              type="primary"
              icon={<RobotOutlined />}
              onClick={loadOptimizationData}
              loading={loading}
            >
              Optimize
            </Button>
          </Col>

          <Col xs={24} sm={12} md={4}>
            <Button
              icon={<SettingOutlined />}
              onClick={() => setSettingsVisible(true)}
            >
              Settings
            </Button>
          </Col>

          <Col xs={24} sm={12} md={4}>
            <Button
              type="primary"
              icon={<CheckCircleOutlined />}
              onClick={applyOptimization}
              loading={loading}
              disabled={optimizationApplied}
            >
              Apply Changes
            </Button>
          </Col>
        </Row>
      </Card>

      {/* Success Alert */}
      {optimizationApplied && (
        <Alert
          message="Optimization Applied Successfully"
          description="Your task prioritization and batching suggestions have been applied. Check your updated schedule below."
          type="success"
          showIcon
          closable
          onClose={() => setOptimizationApplied(false)}
          className={styles.successAlert}
        />
      )}

      {/* Insights Summary */}
      {insights && (
        <Card title="Optimization Insights" className={styles.insightsCard}>
          {renderInsightsSummary()}

          <Divider />

          <Collapse defaultActiveKey={["insights"]}>
            <Panel header="Key Insights & Recommendations" key="insights">
              <List
                dataSource={insights.overall_insights}
                renderItem={(insight) => (
                  <List.Item>
                    <List.Item.Meta
                      avatar={<BulbOutlined className={styles.insightIcon} />}
                      description={insight}
                    />
                  </List.Item>
                )}
              />
            </Panel>
          </Collapse>
        </Card>
      )}

      {/* Main Content Tabs */}
      <Card>
        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane
            tab={
              <Space>
                <ClockCircleOutlined />
                Optimized Schedule
              </Space>
            }
            key="schedule"
          >
            {optimizedSchedule && (
              <Row gutter={[24, 24]}>
                <Col xs={24} lg={16}>
                  {renderScheduleTimeline()}
                </Col>

                <Col xs={24} lg={8}>
                  <Space direction="vertical" className={styles.fullWidth}>
                    <Card size="small" title="Schedule Metrics">
                      <Space direction="vertical" className={styles.fullWidth}>
                        <Statistic
                          title="Total Productive Time"
                          value={Math.floor(
                            optimizedSchedule.metrics.total_productive_time / 60
                          )}
                          suffix="hours"
                          precision={1}
                        />
                        <Statistic
                          title="Completion Rate"
                          value={Math.round(
                            optimizedSchedule.metrics
                              .estimated_completion_rate * 100
                          )}
                          suffix="%"
                        />
                        <Statistic
                          title="Optimization Score"
                          value={Math.round(
                            optimizedSchedule.metrics.optimization_score * 100
                          )}
                          suffix="%"
                        />
                      </Space>
                    </Card>

                    <Card size="small" title="Energy Distribution">
                      <Space direction="vertical" className={styles.fullWidth}>
                        {Object.entries(
                          optimizedSchedule.energy_distribution
                        ).map(([level, minutes]) => (
                          <div
                            key={level}
                            className={styles.energyDistribution}
                          >
                            <Text>
                              {level.charAt(0).toUpperCase() + level.slice(1)}{" "}
                              Energy:
                            </Text>
                            <Progress
                              percent={Math.round(
                                (minutes /
                                  optimizedSchedule.metrics
                                    .total_productive_time) *
                                  100
                              )}
                              format={() =>
                                `${Math.floor(minutes / 60)}h ${minutes % 60}m`
                              }
                              strokeColor={getEnergyLevelColor(level)}
                            />
                          </div>
                        ))}
                      </Space>
                    </Card>

                    {optimizedSchedule.recommendations.length > 0 && (
                      <Card size="small" title="AI Recommendations">
                        <List
                          size="small"
                          dataSource={optimizedSchedule.recommendations}
                          renderItem={(rec) => (
                            <List.Item>
                              <Text
                                type="secondary"
                                style={{ fontSize: "13px" }}
                              >
                                {rec}
                              </Text>
                            </List.Item>
                          )}
                        />
                      </Card>
                    )}
                  </Space>
                </Col>
              </Row>
            )}
          </TabPane>

          <TabPane
            tab={
              <Space>
                <BranchesOutlined />
                Dependencies
                {dependencies.length > 0 && (
                  <Badge count={dependencies.length} />
                )}
              </Space>
            }
            key="dependencies"
          >
            {renderDependencyGraph()}
          </TabPane>

          <TabPane
            tab={
              <Space>
                <GroupOutlined />
                Task Batching
                {Object.keys(taskBatches).length > 0 && (
                  <Badge count={Object.keys(taskBatches).length} />
                )}
              </Space>
            }
            key="batching"
          >
            {renderBatchingSuggestions()}
          </TabPane>
        </Tabs>
      </Card>

      {/* Settings Modal */}
      <Modal
        title="Orchestration Settings"
        open={settingsVisible}
        onCancel={() => setSettingsVisible(false)}
        footer={[
          <Button key="cancel" onClick={() => setSettingsVisible(false)}>
            Cancel
          </Button>,
          <Button
            key="save"
            type="primary"
            onClick={() => setSettingsVisible(false)}
          >
            Save Settings
          </Button>,
        ]}
      >
        <Space direction="vertical" className={styles.fullWidth}>
          <div>
            <Text strong>Focus Duration (minutes):</Text>
            <Select
              value={maxFocusDuration}
              onChange={setMaxFocusDuration}
              style={{ width: "100%", marginTop: 8 }}
            >
              <Option value={25}>25 (Pomodoro)</Option>
              <Option value={45}>45 minutes</Option>
              <Option value={60}>1 hour</Option>
              <Option value={90}>90 minutes</Option>
              <Option value={120}>2 hours</Option>
            </Select>
          </div>

          <div>
            <Text strong>Break Frequency (minutes):</Text>
            <Select
              value={breakFrequency}
              onChange={setBreakFrequency}
              style={{ width: "100%", marginTop: 8 }}
            >
              <Option value={15}>15 minutes</Option>
              <Option value={25}>25 minutes</Option>
              <Option value={30}>30 minutes</Option>
              <Option value={45}>45 minutes</Option>
              <Option value={60}>1 hour</Option>
            </Select>
          </div>

          <div>
            <Space justify="space-between" className={styles.fullWidth}>
              <Text strong>Auto-apply Dependencies:</Text>
              <Switch defaultChecked />
            </Space>
          </div>

          <div>
            <Space justify="space-between" className={styles.fullWidth}>
              <Text strong>Smart Batching:</Text>
              <Switch defaultChecked />
            </Space>
          </div>
        </Space>
      </Modal>
    </div>
  );
};

// Mock data generation functions
const generateMockSchedule = () => {
  return [
    {
      id: "1",
      title: "Review Project Requirements",
      startTime: "09:00",
      endTime: "10:30",
      priority: "high",
      estimatedDuration: 90,
      dependencies: [],
      category: "Development",
    },
    {
      id: "2",
      title: "Design Database Schema",
      startTime: "11:00",
      endTime: "12:00",
      priority: "high",
      estimatedDuration: 60,
      dependencies: ["1"],
      category: "Development",
    },
    {
      id: "3",
      title: "Team Standup Meeting",
      startTime: "14:00",
      endTime: "14:30",
      priority: "medium",
      estimatedDuration: 30,
      dependencies: [],
      category: "Meeting",
    },
    {
      id: "4",
      title: "Code Review",
      startTime: "15:00",
      endTime: "16:00",
      priority: "medium",
      estimatedDuration: 60,
      dependencies: [],
      category: "Development",
    },
  ];
};

const generateMockDependencies = () => {
  return [
    {
      id: "dep1",
      fromTask: "Review Project Requirements",
      toTask: "Design Database Schema",
      type: "finish_to_start",
      delay: 0,
    },
    {
      id: "dep2",
      fromTask: "Design Database Schema",
      toTask: "Implement User Authentication",
      type: "finish_to_start",
      delay: 0,
    },
  ];
};

const generateMockInsights = () => {
  return {
    recommendations: [
      "Schedule high-priority tasks during your most productive hours (9-11 AM)",
      "Break down the 'Design Database Schema' task into smaller subtasks",
      "Consider moving the team meeting to align better with your energy levels",
    ],
    optimizationScore: 85,
    timeBlocks: {
      focus: 6,
      meetings: 2,
      breaks: 4,
    },
  };
};

export default TaskOrchestrator;
