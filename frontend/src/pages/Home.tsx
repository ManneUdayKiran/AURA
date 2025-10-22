import React from "react";
import { Button, Typography, Card, Row, Col, Space, Layout } from "antd";
import {
  RobotOutlined,
  MessageOutlined,
  ScheduleOutlined,
  SettingOutlined,
  StarOutlined,
  SafetyOutlined,
} from "@ant-design/icons";
import { Link } from "react-router-dom";

const { Title, Paragraph, Text } = Typography;
const { Header: AntHeader, Content, Footer } = Layout;

const Home: React.FC = () => {
  const features = [
    {
      icon: <RobotOutlined style={{ fontSize: "48px", color: "#1890ff" }} />,
      title: "AI-Powered Assistant",
      description:
        "Get intelligent responses powered by advanced AI technology including Google Gemini and OpenAI.",
    },
    {
      icon: <MessageOutlined style={{ fontSize: "48px", color: "#52c41a" }} />,
      title: "Smart Chat",
      description:
        "Natural conversations with context awareness and multi-modal input support.",
    },
    {
      icon: <ScheduleOutlined style={{ fontSize: "48px", color: "#fa8c16" }} />,
      title: "Task Management",
      description:
        "Organize and track your tasks with AI-assisted prioritization and scheduling.",
    },
    {
      icon: <SettingOutlined style={{ fontSize: "48px", color: "#722ed1" }} />,
      title: "Personalized Settings",
      description:
        "Customize your experience with themes, notifications, and preferences.",
    },
    {
      icon: <StarOutlined style={{ fontSize: "48px", color: "#fadb14" }} />,
      title: "Premium Features",
      description:
        "Advanced integrations with Google Workspace, Notion, and more productivity tools.",
    },
    {
      icon: <SafetyOutlined style={{ fontSize: "48px", color: "#f5222d" }} />,
      title: "Secure & Private",
      description:
        "Your data is protected with enterprise-grade security and privacy controls.",
    },
  ];

  return (
    <Layout style={{ minHeight: "100vh" }}>
      {/* Header */}
      <AntHeader
        style={{
          background: "#fff",
          boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
          padding: "0 24px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          position: "sticky",
          top: 0,
          zIndex: 1000,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
          <div
            style={{
              width: 40,
              height: 40,
              background: "#1890ff",
              borderRadius: "50%",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <span
              style={{ color: "white", fontSize: "18px", fontWeight: "bold" }}
            >
              A
            </span>
          </div>
          <Title level={3} style={{ margin: 0, color: "#1890ff" }}>
            AURA
          </Title>
        </div>
        <Space size="middle">
          <Link to="/login">
            <Button type="default" size="large">
              Sign In
            </Button>
          </Link>
          <Link to="/register">
            <Button type="primary" size="large">
              Get Started
            </Button>
          </Link>
        </Space>
      </AntHeader>

      <Content
        style={{
          background: "linear-gradient(135deg, #f0f9ff 0%, #e0e7ff 100%)",
          minHeight: "calc(100vh - 64px)",
        }}
      >
        {/* Hero Section */}
        <div
          style={{
            maxWidth: 1200,
            margin: "0 auto",
            padding: "80px 24px",
            textAlign: "center",
          }}
        >
          <Title
            level={1}
            style={{
              fontSize: "3.5rem",
              marginBottom: "24px",
              color: "#1f2937",
            }}
          >
            Meet Your AI
            <span style={{ color: "#1890ff" }}> Unified Responsive </span>
            Assistant
          </Title>
          <Paragraph
            style={{
              fontSize: "20px",
              color: "#6b7280",
              maxWidth: 800,
              margin: "0 auto 40px",
              lineHeight: 1.6,
            }}
          >
            AURA combines the power of artificial intelligence with intuitive
            design to help you manage tasks, have meaningful conversations, and
            boost your productivity like never before.
          </Paragraph>
          <Space size="large">
            <Link to="/register">
              <Button
                type="primary"
                size="large"
                style={{ height: 48, padding: "0 32px", fontSize: "16px" }}
              >
                Start Your Journey
              </Button>
            </Link>
            <Link to="/login">
              <Button
                type="default"
                size="large"
                style={{ height: 48, padding: "0 32px", fontSize: "16px" }}
              >
                Sign In
              </Button>
            </Link>
          </Space>
        </div>

        {/* Features Section */}
        <div style={{ background: "#fff", padding: "80px 0" }}>
          <div style={{ maxWidth: 1200, margin: "0 auto", padding: "0 24px" }}>
            <div style={{ textAlign: "center", marginBottom: "60px" }}>
              <Title level={2} style={{ marginBottom: "16px" }}>
                Why Choose AURA?
              </Title>
              <Paragraph style={{ fontSize: "18px", color: "#6b7280" }}>
                Discover the features that make AURA your perfect AI companion
              </Paragraph>
            </div>

            <Row gutter={[24, 24]}>
              {features.map((feature, index) => (
                <Col xs={24} sm={12} lg={8} key={index}>
                  <Card
                    style={{
                      height: "100%",
                      borderRadius: "12px",
                      transition: "box-shadow 0.3s ease",
                    }}
                    bodyStyle={{ padding: "32px", textAlign: "center" }}
                    hoverable
                  >
                    <div style={{ marginBottom: "20px" }}>{feature.icon}</div>
                    <Title level={4} style={{ marginBottom: "12px" }}>
                      {feature.title}
                    </Title>
                    <Paragraph
                      type="secondary"
                      style={{ fontSize: "15px", lineHeight: 1.6 }}
                    >
                      {feature.description}
                    </Paragraph>
                  </Card>
                </Col>
              ))}
            </Row>
          </div>
        </div>

        {/* CTA Section */}
        <div
          style={{
            background: "linear-gradient(135deg, #1890ff 0%, #722ed1 100%)",
            padding: "80px 0",
          }}
        >
          <div
            style={{
              maxWidth: 800,
              margin: "0 auto",
              padding: "0 24px",
              textAlign: "center",
            }}
          >
            <Title level={2} style={{ color: "#fff", marginBottom: "20px" }}>
              Ready to Transform Your Productivity?
            </Title>
            <Paragraph
              style={{
                color: "#e6f7ff",
                fontSize: "18px",
                marginBottom: "40px",
              }}
            >
              Join thousands of users who are already experiencing the power of
              AI-driven assistance.
            </Paragraph>
            <Link to="/register">
              <Button
                type="primary"
                size="large"
                style={{
                  height: 48,
                  padding: "0 32px",
                  backgroundColor: "#fff",
                  borderColor: "#fff",
                  color: "#1890ff",
                  fontSize: "16px",
                  fontWeight: 600,
                }}
              >
                Get Started Free
              </Button>
            </Link>
          </div>
        </div>
      </Content>

      {/* Footer */}
      <Footer
        style={{
          background: "#1f2937",
          color: "#fff",
          textAlign: "center",
          padding: "40px 0",
        }}
      >
        <div style={{ marginBottom: "20px" }}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: "12px",
              marginBottom: "16px",
            }}
          >
            <div
              style={{
                width: 32,
                height: 32,
                background: "#1890ff",
                borderRadius: "50%",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <span
                style={{ color: "white", fontSize: "14px", fontWeight: "bold" }}
              >
                A
              </span>
            </div>
            <Text style={{ color: "#fff", fontSize: "18px", fontWeight: 600 }}>
              AURA
            </Text>
          </div>
          <Text style={{ color: "#9ca3af" }}>
            © 2025 AURA - AI Unified Responsive Assistant. All rights reserved.
          </Text>
        </div>
      </Footer>
    </Layout>
  );
};

export default Home;
