import React from "react";
import { Card, Typography } from "antd";
import { TrophyOutlined } from "@ant-design/icons";

const { Title, Paragraph } = Typography;

const ProductivityDashboardTest: React.FC = () => {
  return (
    <div style={{ padding: "24px" }}>
      <Card>
        <div style={{ textAlign: "center" }}>
          <TrophyOutlined
            style={{ fontSize: "48px", color: "#1890ff", marginBottom: "16px" }}
          />
          <Title level={2}>Productivity Analytics Hub</Title>
          <Paragraph>
            This is the Productivity Analytics component. If you're seeing this,
            the routing is working correctly!
          </Paragraph>
          <Paragraph>
            This component will show your daily metrics, focus sessions, goals,
            and productivity insights.
          </Paragraph>
        </div>
      </Card>
    </div>
  );
};

export default ProductivityDashboardTest;
