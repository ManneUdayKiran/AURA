import React, { useState } from "react";
import { Layout, Menu } from "antd";
import { useNavigate, useLocation } from "react-router-dom";
import {
  DashboardOutlined,
  MessageOutlined,
  CheckSquareOutlined,
  CalendarOutlined,
  BellOutlined,
  SettingOutlined,
  RobotOutlined,
  FileTextOutlined,
  BulbOutlined,
  TrophyOutlined,
  BookOutlined,
  ReadOutlined,
  BankOutlined,
  ThunderboltOutlined,
} from "@ant-design/icons";
import type { MenuProps } from "antd";

const { Sider } = Layout;

type MenuItem = Required<MenuProps>["items"][number];

const Sidebar: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems: MenuItem[] = [
    {
      key: "/",
      icon: <DashboardOutlined />,
      label: "Dashboard",
    },
    {
      key: "/ai-assistant",
      icon: <RobotOutlined />,
      label: "AI Assistant",
    },
    {
      key: "/tasks",
      icon: <CheckSquareOutlined />,
      label: "Tasks",
    },
    {
      key: "/calendar",
      icon: <CalendarOutlined />,
      label: "Calendar",
    },
    {
      key: "/learning-hub",
      icon: <ReadOutlined />,
      label: "Learning Hub",
    },
    {
      key: "knowledge-hub",
      icon: <BookOutlined />,
      label: "Knowledge Hub",
      children: [
        {
          key: "/knowledge-hub",
          icon: <FileTextOutlined />,
          label: "Document Processor",
        },
        {
          key: "/ai-tutor",
          icon: <BulbOutlined />,
          label: "AI Tutor",
        },
        {
          key: "/productivity-hub",
          icon: <TrophyOutlined />,
          label: "Productivity Analytics",
        },
      ],
    },
    {
      key: "/smart-reminders",
      icon: <BellOutlined />,
      label: "Smart Reminders",
    },
    // Removed Productivity Heatmaps, Task Orchestrator, Predictive Analytics from sidebar
    {
      key: "/settings",
      icon: <SettingOutlined />,
      label: "Settings",
    },
  ];

  const handleMenuClick: MenuProps["onClick"] = (e) => {
    navigate(e.key);
  };

  return (
    <Sider
      collapsible
      collapsed={collapsed}
      onCollapse={setCollapsed}
      style={{
        overflow: "auto",
        height: "100vh",
        position: "fixed",
        left: 0,
        top: 0,
        bottom: 0,
      }}
    >
      <div
        className="logo"
        style={{
          height: "64px",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          borderBottom: "1px solid #001529",
        }}
      >
        <RobotOutlined style={{ fontSize: "24px", color: "#1890ff" }} />
        {!collapsed && (
          <span
            style={{
              color: "#fff",
              marginLeft: "8px",
              fontSize: "16px",
              fontWeight: "bold",
            }}
          >
            AURA
          </span>
        )}
      </div>

      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={[location.pathname]}
        items={menuItems}
        onClick={handleMenuClick}
        style={{ marginTop: "16px" }}
      />
    </Sider>
  );
};

export default Sidebar;
