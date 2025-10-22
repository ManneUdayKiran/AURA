/**
 * Productivity Heatmaps Component
 * Visual analytics and pattern recognition for productivity tracking
 */
import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Select,
  DatePicker,
  Switch,
  Button,
  Space,
  Typography,
  Tooltip,
  Spin,
  Alert,
  Progress,
  Statistic,
  Badge,
  Tag,
  List,
  Divider,
  Modal,
  Timeline,
} from "antd";
import {
  CalendarOutlined,
  BarChartOutlined,
  TrophyOutlined,
  BulbOutlined,
  FireOutlined,
  ClockCircleOutlined,
  LineChartOutlined,
  AimOutlined,
  ThunderboltOutlined,
  EyeOutlined,
} from "@ant-design/icons";
import dayjs, { Dayjs } from "dayjs";
import styles from "./ProductivityHeatmaps.module.css";

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;
const { RangePicker } = DatePicker;

interface HeatmapCell {
  date: string;
  value: number;
  intensity: number;
  tasks_completed: number;
  total_tasks: number;
  productivity_score: number;
  focus_time: number;
  break_time: number;
  context: {
    day_of_week: string;
    is_weekend: boolean;
    high_priority_tasks: number;
    categories: string[];
  };
}

interface ProductivityPeriod {
  period: string;
  start_date: string;
  end_date: string;
  total_tasks: number;
  completed_tasks: number;
  completion_rate: number;
  avg_daily_productivity: number;
  peak_productivity_day: string;
  low_productivity_day: string;
  most_productive_hour: number;
  least_productive_hour: number;
  weekly_pattern: Record<string, number>;
  category_breakdown: Record<string, number>;
  priority_distribution: Record<string, number>;
}

interface ProductivityInsight {
  type: string;
  title: string;
  description: string;
  confidence: number;
  actionable_tips: string[];
  data_source: string;
}

interface ProductivitySummary {
  period: string;
  date_range: {
    start: string;
    end: string;
    days: number;
  };
  key_metrics: {
    avg_productivity_score: number;
    completion_rate: number;
    total_tasks: number;
    completed_tasks: number;
    productive_days: number;
    productivity_percentage: number;
  };
  highlights: {
    best_day: {
      date: string;
      score: number;
      tasks_completed: number;
    };
    total_focus_time: number;
    longest_streak: number;
    peak_hour: number;
  };
  achievements: Array<{
    title: string;
    description: string;
    confidence: number;
  }>;
  recommendations: Array<{
    title: string;
    description: string;
    tips: string[];
  }>;
  patterns: Array<{
    title: string;
    description: string;
  }>;
  productivity_grade: {
    grade: string;
    score: number;
    description: string;
    improvement_potential: number;
  };
  generated_at: string;
}

const ProductivityHeatmaps: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [heatmapData, setHeatmapData] = useState<HeatmapCell[]>([]);
  const [periods, setPeriods] = useState<ProductivityPeriod[]>([]);
  const [insights, setInsights] = useState<ProductivityInsight[]>([]);
  const [summary, setSummary] = useState<ProductivitySummary | null>(null);
  const [focusAnalysis, setFocusAnalysis] = useState<any>(null);
  const [trends, setTrends] = useState<any>(null);

  // Configuration state
  const [dateRange, setDateRange] = useState<[Dayjs, Dayjs]>([
    dayjs().subtract(3, "month"),
    dayjs(),
  ]);
  const [metricType, setMetricType] = useState("score");
  const [colorScheme, setColorScheme] = useState("green");
  const [includeWeekends, setIncludeWeekends] = useState(true);
  const [periodType, setPeriodType] = useState("monthly");
  const [summaryPeriod, setSummaryPeriod] = useState("month");

  // UI state
  const [detailsVisible, setDetailsVisible] = useState(false);
  const [selectedCell, setSelectedCell] = useState<HeatmapCell | null>(null);
  const [activeTab, setActiveTab] = useState("heatmap");

  // Mock user ID - in real app this would come from auth context
  const userId = "user123";

  useEffect(() => {
    loadProductivityData();
  }, [
    dateRange,
    metricType,
    colorScheme,
    includeWeekends,
    periodType,
    summaryPeriod,
  ]);

  const loadProductivityData = async () => {
    setLoading(true);
    try {
      await Promise.all([
        loadHeatmap(),
        loadPeriods(),
        loadInsights(),
        loadSummary(),
        loadFocusAnalysis(),
        loadTrends(),
      ]);
    } catch (error) {
      console.error("Error loading productivity data:", error);
    } finally {
      setLoading(false);
    }
  };

  const loadHeatmap = async () => {
    try {
      const [startDate, endDate] = dateRange;
      const response = await fetch(
        `/api/v1/productivity-heatmaps/heatmap?` +
          `user_id=${userId}&` +
          `start_date=${startDate.format("YYYY-MM-DD")}&` +
          `end_date=${endDate.format("YYYY-MM-DD")}&` +
          `metric_type=${metricType}&` +
          `include_weekends=${includeWeekends}&` +
          `color_scheme=${colorScheme}`
      );

      if (response.ok) {
        const data = await response.json();
        setHeatmapData(data);
      }
    } catch (error) {
      console.error("Error loading heatmap:", error);
    }
  };

  const loadPeriods = async () => {
    try {
      const response = await fetch(
        `/api/v1/productivity-heatmaps/periods?user_id=${userId}&period_type=${periodType}`
      );

      if (response.ok) {
        const data = await response.json();
        // Ensure data is always an array
        setPeriods(Array.isArray(data) ? data : []);
      }
    } catch (error) {
      console.error("Error loading periods:", error);
    }
  };

  const loadInsights = async () => {
    try {
      const response = await fetch(
        `/api/v1/productivity-heatmaps/insights?user_id=${userId}&days=30`
      );

      if (response.ok) {
        const data = await response.json();
        // Ensure data is always an array
        setInsights(Array.isArray(data) ? data : []);
      }
    } catch (error) {
      console.error("Error loading insights:", error);
    }
  };

  const loadSummary = async () => {
    try {
      const response = await fetch(
        `/api/v1/productivity-heatmaps/summary?user_id=${userId}&period=${summaryPeriod}`
      );

      if (response.ok) {
        const data = await response.json();
        setSummary(data);
      }
    } catch (error) {
      console.error("Error loading summary:", error);
    }
  };

  const loadFocusAnalysis = async () => {
    try {
      const response = await fetch(
        `/api/v1/productivity-heatmaps/focus-analysis?user_id=${userId}&days=30`
      );

      if (response.ok) {
        const data = await response.json();
        setFocusAnalysis(data);
      }
    } catch (error) {
      console.error("Error loading focus analysis:", error);
    }
  };

  const loadTrends = async () => {
    try {
      const response = await fetch(
        `/api/v1/productivity-heatmaps/trends?user_id=${userId}&days=90`
      );

      if (response.ok) {
        const data = await response.json();
        setTrends(data);
      }
    } catch (error) {
      console.error("Error loading trends:", error);
    }
  };

  const getIntensityColor = (intensity: number) => {
    const colors = {
      green: ["#ebedf0", "#c6e48b", "#7bc96f", "#239a3b", "#196127"],
      blue: ["#ebedf0", "#c0d6e8", "#73a9d5", "#3182bd", "#08519c"],
      thermal: ["#313695", "#4575b4", "#74add1", "#abd9e9", "#e0f3f8"],
    };

    const scheme = colors[colorScheme as keyof typeof colors] || colors.green;
    return scheme[Math.min(intensity, 4)];
  };

  const renderHeatmapCell = (cell: HeatmapCell, index: number) => {
    const cellDate = dayjs(cell.date);
    const isToday = cellDate.isSame(dayjs(), "day");
    const isWeekend = cell.context.is_weekend;

    return (
      <Tooltip
        key={index}
        title={
          <div>
            <div>
              <strong>{cellDate.format("MMM DD, YYYY")}</strong>
            </div>
            <div>
              Productivity Score: {(cell.productivity_score * 100).toFixed(1)}%
            </div>
            <div>
              Tasks: {cell.tasks_completed}/{cell.total_tasks}
            </div>
            <div>
              Focus Time: {Math.floor(cell.focus_time / 60)}h{" "}
              {cell.focus_time % 60}m
            </div>
            {cell.context.categories.length > 0 && (
              <div>Categories: {cell.context.categories.join(", ")}</div>
            )}
          </div>
        }
      >
        <div
          className={`${styles.heatmapCell} ${isToday ? styles.today : ""} ${
            isWeekend ? styles.weekend : ""
          }`}
          style={
            {
              "--cell-bg-color": getIntensityColor(cell.intensity),
            } as React.CSSProperties
          }
          onClick={() => {
            setSelectedCell(cell);
            setDetailsVisible(true);
          }}
        >
          <div className={styles.cellContent}>
            <div className={styles.cellDate}>{cellDate.format("DD")}</div>
            {cell.tasks_completed > 0 && (
              <div className={styles.cellBadge}>{cell.tasks_completed}</div>
            )}
          </div>
        </div>
      </Tooltip>
    );
  };

  const renderHeatmapGrid = () => {
    if (!heatmapData.length) {
      return (
        <div className={styles.emptyState}>
          No productivity data available for this period.
        </div>
      );
    }

    // Group cells by week
    const weeks: HeatmapCell[][] = [];
    let currentWeek: HeatmapCell[] = [];

    heatmapData.forEach((cell, index) => {
      const cellDate = dayjs(cell.date);

      if (currentWeek.length === 0) {
        // Start new week, pad with empty cells if needed
        const dayOfWeek = cellDate.day();
        for (let i = 0; i < dayOfWeek; i++) {
          currentWeek.push({} as HeatmapCell);
        }
      }

      currentWeek.push(cell);

      if (currentWeek.length === 7) {
        weeks.push(currentWeek);
        currentWeek = [];
      }
    });

    // Add remaining week if it has cells
    if (currentWeek.length > 0) {
      // Pad with empty cells
      while (currentWeek.length < 7) {
        currentWeek.push({} as HeatmapCell);
      }
      weeks.push(currentWeek);
    }

    return (
      <div className={styles.heatmapGrid}>
        <div className={styles.weekdays}>
          {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((day) => (
            <div key={day} className={styles.weekday}>
              {day}
            </div>
          ))}
        </div>
        <div className={styles.weeks}>
          {weeks.map((week, weekIndex) => (
            <div key={weekIndex} className={styles.week}>
              {week.map((cell, cellIndex) =>
                cell.date ? (
                  renderHeatmapCell(cell, weekIndex * 7 + cellIndex)
                ) : (
                  <div key={cellIndex} className={styles.emptyCell} />
                )
              )}
            </div>
          ))}
        </div>
      </div>
    );
  };

  const getInsightIcon = (type: string) => {
    const icons = {
      pattern: <BarChartOutlined className={styles.insightIcon} />,
      achievement: <TrophyOutlined className={styles.insightIcon} />,
      recommendation: <BulbOutlined className={styles.insightIcon} />,
      warning: <FireOutlined className={styles.insightIcon} />,
    };
    return icons[type] || <BulbOutlined className={styles.insightIcon} />;
  };

  const getInsightColor = (type: string) => {
    const colors = {
      pattern: "#1890ff",
      achievement: "#52c41a",
      recommendation: "#fa8c16",
      warning: "#ff4d4f",
    };
    return colors[type] || "#666";
  };

  const getGradeColor = (grade: string) => {
    if (grade === "N/A") return "#d9d9d9";
    if (grade.startsWith("A")) return "#52c41a";
    if (grade.startsWith("B")) return "#1890ff";
    if (grade.startsWith("C")) return "#fa8c16";
    return "#ff4d4f";
  };

  return (
    <div className={styles.productivityHeatmaps}>
      <div className={styles.header}>
        <Title level={2}>
          <BarChartOutlined /> Productivity Heatmaps
        </Title>
        <Paragraph>
          Visual analytics and pattern recognition to understand your
          productivity patterns, identify peak performance times, and optimize
          your workflow for maximum efficiency.
        </Paragraph>
      </div>

      {/* Quick Summary Card */}
      {summary && (
        <Card className={styles.summaryCard} loading={loading}>
          <Row gutter={24}>
            <Col xs={24} sm={12} md={6}>
              <Statistic
                title="Productivity Grade"
                value={summary.productivity_grade?.grade || "N/A"}
                valueStyle={{
                  color: getGradeColor(
                    summary.productivity_grade?.grade || "N/A"
                  ),
                }}
                prefix={<TrophyOutlined />}
                suffix={
                  <Text type="secondary" className={styles.gradeScore}>
                    ({summary.productivity_grade?.score || 0}%)
                  </Text>
                }
              />
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Statistic
                title="Completion Rate"
                value={Math.round(
                  (summary.key_metrics?.completion_rate || 0) * 100
                )}
                suffix="%"
                prefix={<AimOutlined />}
                valueStyle={{ color: "#52c41a" }}
              />
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Statistic
                title="Focus Time"
                value={Math.floor(
                  (summary.highlights?.total_focus_time || 0) / 60
                )}
                suffix="hours"
                prefix={<ClockCircleOutlined />}
                valueStyle={{ color: "#1890ff" }}
              />
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Statistic
                title="Peak Hour"
                value={`${summary.highlights?.peak_hour || 0}:00`}
                prefix={<ThunderboltOutlined />}
                valueStyle={{ color: "#fa8c16" }}
              />
            </Col>
          </Row>

          {summary.productivity_grade?.description && (
            <Alert
              message={summary.productivity_grade?.description}
              type={
                (summary.productivity_grade?.score || 0) >= 80
                  ? "success"
                  : (summary.productivity_grade?.score || 0) >= 60
                  ? "info"
                  : "warning"
              }
              showIcon
              className={styles.gradeAlert}
            />
          )}
        </Card>
      )}

      {/* Controls */}
      <Card className={styles.controlsCard}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={12} md={8}>
            <Space>
              <Text strong>Date Range:</Text>
              <RangePicker
                value={dateRange}
                onChange={(dates) => dates && setDateRange(dates)}
                format="YYYY-MM-DD"
              />
            </Space>
          </Col>

          <Col xs={24} sm={12} md={4}>
            <Space>
              <Text>Metric:</Text>
              <Select
                value={metricType}
                onChange={setMetricType}
                className={styles.select}
              >
                <Option value="score">Productivity Score</Option>
                <Option value="tasks">Task Count</Option>
                <Option value="time">Focus Time</Option>
                <Option value="efficiency">Efficiency</Option>
              </Select>
            </Space>
          </Col>

          <Col xs={24} sm={12} md={4}>
            <Space>
              <Text>Colors:</Text>
              <Select
                value={colorScheme}
                onChange={setColorScheme}
                className={styles.select}
              >
                <Option value="green">GitHub Green</Option>
                <Option value="blue">Ocean Blue</Option>
                <Option value="thermal">Thermal</Option>
              </Select>
            </Space>
          </Col>

          <Col xs={24} sm={12} md={4}>
            <Space>
              <Text>Weekends:</Text>
              <Switch
                checked={includeWeekends}
                onChange={setIncludeWeekends}
                checkedChildren="Show"
                unCheckedChildren="Hide"
              />
            </Space>
          </Col>

          <Col xs={24} sm={12} md={4}>
            <Button
              type="primary"
              icon={<LineChartOutlined />}
              onClick={loadProductivityData}
              loading={loading}
            >
              Refresh
            </Button>
          </Col>
        </Row>
      </Card>

      <Row gutter={[24, 24]}>
        {/* Heatmap Visualization */}
        <Col span={24}>
          <Card
            title={
              <Space>
                <CalendarOutlined />
                Productivity Heatmap
                <Badge
                  count={heatmapData.length}
                  style={{ backgroundColor: "#52c41a" }}
                />
              </Space>
            }
            loading={loading}
            className={styles.heatmapCard}
          >
            {renderHeatmapGrid()}

            <div className={styles.heatmapLegend}>
              <Text type="secondary">Less</Text>
              <Space>
                {[0, 1, 2, 3, 4].map((intensity) => (
                  <div
                    key={intensity}
                    className={styles.legendCell}
                    style={
                      {
                        "--legend-bg-color": getIntensityColor(intensity),
                      } as React.CSSProperties
                    }
                  />
                ))}
              </Space>
              <Text type="secondary">More</Text>
            </div>
          </Card>
        </Col>

        {/* Insights */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <BulbOutlined />
                AI Insights & Recommendations
              </Space>
            }
            loading={loading}
          >
            <List
              dataSource={Array.isArray(insights) ? insights : []}
              locale={{
                emptyText:
                  "No insights available yet. Keep using AURA to generate personalized recommendations!",
              }}
              renderItem={(insight) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={getInsightIcon(insight.type)}
                    title={
                      <Space>
                        <Text strong>{insight.title}</Text>
                        <Tag color={getInsightColor(insight.type)}>
                          {Math.round(insight.confidence * 100)}% confidence
                        </Tag>
                      </Space>
                    }
                    description={
                      <div>
                        <Paragraph className={styles.insightDescription}>
                          {insight.description}
                        </Paragraph>
                        {insight.actionable_tips.length > 0 && (
                          <div className={styles.actionableTips}>
                            <Text strong>💡 Tips:</Text>
                            <ul>
                              {Array.isArray(insight.actionable_tips)
                                ? insight.actionable_tips
                                    .slice(0, 2)
                                    .map((tip, index) => (
                                      <li key={index}>{tip}</li>
                                    ))
                                : []}
                            </ul>
                          </div>
                        )}
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        </Col>

        {/* Period Statistics */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <BarChartOutlined />
                Period Analysis
                <Select
                  value={periodType}
                  onChange={setPeriodType}
                  size="small"
                >
                  <Option value="weekly">Weekly</Option>
                  <Option value="monthly">Monthly</Option>
                </Select>
              </Space>
            }
            loading={loading}
          >
            <List
              dataSource={Array.isArray(periods) ? periods.slice(0, 6) : []}
              locale={{ emptyText: "No period data available yet." }}
              renderItem={(period) => (
                <List.Item>
                  <List.Item.Meta
                    title={period.period}
                    description={
                      <Row gutter={16}>
                        <Col span={12}>
                          <Progress
                            percent={Math.round(period.completion_rate * 100)}
                            size="small"
                            format={(percent) => `${percent}% complete`}
                          />
                        </Col>
                        <Col span={12}>
                          <Text type="secondary">
                            {period.completed_tasks}/{period.total_tasks} tasks
                          </Text>
                        </Col>
                      </Row>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        </Col>

        {/* Achievements */}
        {summary?.achievements && summary.achievements?.length > 0 && (
          <Col xs={24} lg={12}>
            <Card
              title={
                <Space>
                  <TrophyOutlined />
                  Recent Achievements
                </Space>
              }
            >
              <Timeline>
                {summary.achievements?.map((achievement, index) => (
                  <Timeline.Item
                    key={index}
                    color="green"
                    dot={<TrophyOutlined className={styles.achievementIcon} />}
                  >
                    <div>
                      <Text strong>{achievement.title}</Text>
                      <br />
                      <Text type="secondary">{achievement.description}</Text>
                      <br />
                      <Badge
                        count={`${Math.round(
                          achievement.confidence * 100
                        )}% confidence`}
                        style={{ backgroundColor: "#52c41a", marginTop: 4 }}
                      />
                    </div>
                  </Timeline.Item>
                ))}
              </Timeline>
            </Card>
          </Col>
        )}

        {/* Focus Analysis */}
        {focusAnalysis && Object.keys(focusAnalysis).length > 1 && (
          <Col xs={24} lg={12}>
            <Card
              title={
                <Space>
                  <AimOutlined />
                  Focus Time Analysis
                </Space>
              }
            >
              <Space direction="vertical" className={styles.fullWidth}>
                <Row gutter={16}>
                  <Col span={8}>
                    <Statistic
                      title="Total Focus"
                      value={Math.floor(focusAnalysis.total_focus_time / 60)}
                      suffix="hours"
                      valueStyle={{ fontSize: "16px" }}
                    />
                  </Col>
                  <Col span={8}>
                    <Statistic
                      title="Avg Session"
                      value={Math.round(focusAnalysis.average_session_length)}
                      suffix="min"
                      valueStyle={{ fontSize: "16px" }}
                    />
                  </Col>
                  <Col span={8}>
                    <Statistic
                      title="Efficiency"
                      value={Math.round(focusAnalysis.focus_efficiency * 100)}
                      suffix="%"
                      valueStyle={{ fontSize: "16px" }}
                    />
                  </Col>
                </Row>

                {focusAnalysis.recommendations &&
                  focusAnalysis.recommendations.length > 0 && (
                    <Alert
                      message="Focus Recommendations"
                      description={
                        <ul className={styles.recommendationsList}>
                          {Array.isArray(focusAnalysis.recommendations)
                            ? focusAnalysis.recommendations
                                .slice(0, 2)
                                .map((rec: string, index: number) => (
                                  <li key={index}>{rec}</li>
                                ))
                            : []}
                        </ul>
                      }
                      type="info"
                      showIcon
                    />
                  )}
              </Space>
            </Card>
          </Col>
        )}
      </Row>

      {/* Cell Details Modal */}
      <Modal
        title={
          selectedCell
            ? `${dayjs(selectedCell.date).format(
                "MMMM DD, YYYY"
              )} - Detailed View`
            : "Details"
        }
        open={detailsVisible}
        onCancel={() => setDetailsVisible(false)}
        footer={[
          <Button key="close" onClick={() => setDetailsVisible(false)}>
            Close
          </Button>,
        ]}
        width={600}
      >
        {selectedCell && (
          <Space direction="vertical" className={styles.fullWidth}>
            <Row gutter={16}>
              <Col span={8}>
                <Card size="small">
                  <Statistic
                    title="Productivity Score"
                    value={Math.round(selectedCell.productivity_score * 100)}
                    suffix="%"
                    valueStyle={{ color: "#52c41a" }}
                  />
                </Card>
              </Col>
              <Col span={8}>
                <Card size="small">
                  <Statistic
                    title="Tasks Completed"
                    value={`${selectedCell.tasks_completed}/${selectedCell.total_tasks}`}
                    valueStyle={{ color: "#1890ff" }}
                  />
                </Card>
              </Col>
              <Col span={8}>
                <Card size="small">
                  <Statistic
                    title="Focus Time"
                    value={Math.floor(selectedCell.focus_time / 60)}
                    suffix={`h ${selectedCell.focus_time % 60}m`}
                    valueStyle={{ color: "#fa8c16" }}
                  />
                </Card>
              </Col>
            </Row>

            <Divider />

            <div>
              <Text strong>Day Context:</Text>
              <div className={styles.contextInfo}>
                <Tag color="blue">{selectedCell.context.day_of_week}</Tag>
                {selectedCell.context.is_weekend && (
                  <Tag color="orange">Weekend</Tag>
                )}
                {selectedCell.context.high_priority_tasks > 0 && (
                  <Tag color="red">
                    {selectedCell.context.high_priority_tasks} High Priority
                  </Tag>
                )}
              </div>
            </div>

            {selectedCell.context.categories.length > 0 && (
              <div>
                <Text strong>Categories:</Text>
                <div className={styles.categoriesList}>
                  {Array.isArray(selectedCell.context?.categories)
                    ? selectedCell.context.categories.map((category) => (
                        <Tag key={category}>{category}</Tag>
                      ))
                    : []}
                </div>
              </div>
            )}
          </Space>
        )}
      </Modal>
    </div>
  );
};

export default ProductivityHeatmaps;
