import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Statistic,
  Progress,
  Tabs,
  Spin,
  Alert,
  Button,
  Select,
  DatePicker,
  Typography,
  Space,
  Tag,
  Divider,
} from "antd";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import {
  RiseOutlined,
  FallOutlined,
  WarningOutlined,
  CheckCircleOutlined,
  BulbOutlined,
  RobotOutlined,
  ReloadOutlined,
  SettingOutlined,
} from "@ant-design/icons";
import styles from "./PredictiveAnalytics.module.css";

const { Title, Text } = Typography;
const { TabPane } = Tabs;
const { Option } = Select;

interface MockData {
  date: string;
  productivity: number;
  confidence: number;
}

const PredictiveAnalytics: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("overview");
  const [forecastDays, setForecastDays] = useState(7);
  const [productivityData, setProductivityData] = useState<MockData[]>([]);

  // Mock data
  const mockSummary = {
    currentProductivity: 85,
    predictedProductivity: 88,
    burnoutRisk: 25,
    completionRate: 92,
    overallHealth: 78,
  };

  useEffect(() => {
    loadData();
  }, [forecastDays]);

  const loadData = async () => {
    setLoading(true);

    // Simulate API delay
    await new Promise((resolve) => setTimeout(resolve, 1000));

    // Generate mock forecast data
    const data = Array.from({ length: forecastDays }, (_, i) => ({
      date: new Date(Date.now() + i * 24 * 60 * 60 * 1000).toLocaleDateString(),
      productivity: 70 + Math.random() * 25,
      confidence: 0.75 + Math.random() * 0.2,
    }));

    setProductivityData(data);
    setLoading(false);
  };

  const renderOverview = () => (
    <div className={styles.overview}>
      <Row gutter={[24, 24]} className={styles.statsRow}>
        <Col xs={24} sm={12} lg={6}>
          <Card className={styles.statCard}>
            <Statistic
              title="Current Productivity"
              value={mockSummary.currentProductivity}
              suffix="%"
              valueStyle={{ color: "#52c41a" }}
              prefix={<RiseOutlined />}
            />
            <Progress
              percent={mockSummary.currentProductivity}
              size="small"
              status="active"
              className={styles.progressBar}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className={styles.statCard}>
            <Statistic
              title="Predicted Productivity"
              value={mockSummary.predictedProductivity}
              suffix="%"
              valueStyle={{ color: "#1890ff" }}
              prefix={<RobotOutlined />}
            />
            <Text type="secondary">
              {mockSummary.predictedProductivity >
              mockSummary.currentProductivity
                ? `↗ +${
                    mockSummary.predictedProductivity -
                    mockSummary.currentProductivity
                  }%`
                : `↘ ${
                    mockSummary.predictedProductivity -
                    mockSummary.currentProductivity
                  }%`}
            </Text>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className={styles.statCard}>
            <Statistic
              title="Burnout Risk"
              value={mockSummary.burnoutRisk}
              suffix="%"
              valueStyle={{
                color:
                  mockSummary.burnoutRisk > 60
                    ? "#f5222d"
                    : mockSummary.burnoutRisk > 30
                    ? "#faad14"
                    : "#52c41a",
              }}
              prefix={
                mockSummary.burnoutRisk > 60 ? (
                  <WarningOutlined />
                ) : (
                  <CheckCircleOutlined />
                )
              }
            />
            <Tag
              color={
                mockSummary.burnoutRisk > 60
                  ? "red"
                  : mockSummary.burnoutRisk > 30
                  ? "orange"
                  : "green"
              }
            >
              {mockSummary.burnoutRisk > 60
                ? "High Risk"
                : mockSummary.burnoutRisk > 30
                ? "Moderate"
                : "Low Risk"}
            </Tag>
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card className={styles.statCard}>
            <Statistic
              title="Completion Rate"
              value={mockSummary.completionRate}
              suffix="%"
              valueStyle={{ color: "#722ed1" }}
              prefix={<CheckCircleOutlined />}
            />
            <Progress
              percent={mockSummary.completionRate}
              size="small"
              strokeColor="#722ed1"
              className={styles.progressBar}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} className={styles.chartsRow}>
        <Col xs={24} lg={16}>
          <Card
            title="Productivity Forecast"
            className={styles.chartCard}
            extra={
              <Select
                value={forecastDays}
                onChange={setForecastDays}
                style={{ width: 120 }}
              >
                <Option value={7}>7 days</Option>
                <Option value={14}>14 days</Option>
                <Option value={30}>30 days</Option>
              </Select>
            }
          >
            <ResponsiveContainer width="100%" height={350}>
              <AreaChart data={productivityData}>
                <defs>
                  <linearGradient
                    id="productivityGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="5%" stopColor="#1890ff" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#1890ff" stopOpacity={0.1} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis domain={[0, 100]} />
                <Tooltip
                  formatter={(value: number, name: string) => [
                    `${value.toFixed(1)}%`,
                    name === "productivity" ? "Productivity" : "Confidence",
                  ]}
                />
                <Area
                  type="monotone"
                  dataKey="productivity"
                  stroke="#1890ff"
                  fill="url(#productivityGradient)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </Card>
        </Col>

        <Col xs={24} lg={8}>
          <Card title="AI Insights" className={styles.insightsCard}>
            <Space direction="vertical" className={styles.insights}>
              <div className={styles.insight}>
                <BulbOutlined className={styles.insightIcon} />
                <div>
                  <Text strong>Peak Performance</Text>
                  <br />
                  <Text type="secondary">
                    Your productivity peaks between 9-11 AM. Schedule important
                    tasks then!
                  </Text>
                </div>
              </div>

              <Divider />

              <div className={styles.insight}>
                <RiseOutlined className={styles.insightIcon} />
                <div>
                  <Text strong>Improving Trend</Text>
                  <br />
                  <Text type="secondary">
                    15% productivity increase over the past week. Great job!
                  </Text>
                </div>
              </div>

              <Divider />

              <div className={styles.insight}>
                <WarningOutlined className={styles.insightIcon} />
                <div>
                  <Text strong>Workload Alert</Text>
                  <br />
                  <Text type="secondary">
                    Consider taking breaks to maintain sustainable performance.
                  </Text>
                </div>
              </div>
            </Space>
          </Card>
        </Col>
      </Row>
    </div>
  );

  const renderForecast = () => (
    <div className={styles.forecast}>
      <Alert
        message="Productivity Forecast"
        description="AI-powered predictions based on your historical performance patterns, current workload, and behavioral analysis."
        type="info"
        showIcon
        className={styles.alert}
      />

      <Card title="Detailed Forecast" className={styles.forecastCard}>
        <ResponsiveContainer width="100%" height={400}>
          <AreaChart data={productivityData}>
            <defs>
              <linearGradient id="forecastGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#52c41a" stopOpacity={0.8} />
                <stop offset="95%" stopColor="#52c41a" stopOpacity={0.1} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis domain={[0, 100]} />
            <Tooltip />
            <Area
              type="monotone"
              dataKey="productivity"
              stroke="#52c41a"
              fill="url(#forecastGradient)"
              strokeWidth={3}
            />
          </AreaChart>
        </ResponsiveContainer>
      </Card>
    </div>
  );

  const renderBurnout = () => (
    <div className={styles.burnout}>
      <Row gutter={[24, 24]}>
        <Col xs={24} lg={12}>
          <Card title="Burnout Assessment" className={styles.burnoutCard}>
            <div className={styles.burnoutScore}>
              <Progress
                type="circle"
                percent={mockSummary.burnoutRisk}
                format={() => `${mockSummary.burnoutRisk}%`}
                strokeColor={
                  mockSummary.burnoutRisk > 60 ? "#f5222d" : "#52c41a"
                }
                size={200}
              />
              <Title level={4} className={styles.burnoutTitle}>
                {mockSummary.burnoutRisk > 60
                  ? "High Risk"
                  : mockSummary.burnoutRisk > 30
                  ? "Moderate Risk"
                  : "Low Risk"}
              </Title>
            </div>
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card title="Risk Factors" className={styles.factorsCard}>
            <Space direction="vertical" className={styles.factors}>
              <div className={styles.factor}>
                <Text strong>Workload Intensity</Text>
                <Progress percent={45} size="small" />
              </div>
              <div className={styles.factor}>
                <Text strong>Work-Life Balance</Text>
                <Progress percent={70} size="small" strokeColor="#52c41a" />
              </div>
              <div className={styles.factor}>
                <Text strong>Stress Level</Text>
                <Progress percent={35} size="small" strokeColor="#faad14" />
              </div>
              <div className={styles.factor}>
                <Text strong>Energy Levels</Text>
                <Progress percent={80} size="small" strokeColor="#52c41a" />
              </div>
            </Space>
          </Card>
        </Col>
      </Row>
    </div>
  );

  return (
    <div className={styles.predictiveAnalytics}>
      <div className={styles.header}>
        <Title level={2} className={styles.title}>
          <RobotOutlined /> Predictive Analytics
        </Title>
        <Space>
          <Button
            icon={<ReloadOutlined />}
            onClick={loadData}
            loading={loading}
          >
            Refresh
          </Button>
          <Button icon={<SettingOutlined />}>Settings</Button>
        </Space>
      </div>

      <Spin spinning={loading} size="large">
        <Tabs
          activeKey={activeTab}
          onChange={setActiveTab}
          className={styles.tabs}
        >
          <TabPane tab="Overview" key="overview">
            {renderOverview()}
          </TabPane>
          <TabPane tab="Forecast" key="forecast">
            {renderForecast()}
          </TabPane>
          <TabPane tab="Burnout Analysis" key="burnout">
            {renderBurnout()}
          </TabPane>
        </Tabs>
      </Spin>
    </div>
  );
};

export default PredictiveAnalytics;
