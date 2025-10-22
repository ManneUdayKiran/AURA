import React from "react";
import { Layout, Avatar, Dropdown, Space, Badge, message } from "antd";
import {
  BellOutlined,
  UserOutlined,
  SettingOutlined,
  LogoutOutlined,
} from "@ant-design/icons";
import { useNavigate } from "react-router-dom";
import type { MenuProps } from "antd";
import { useAppDispatch, useAppSelector } from "../../hooks";
import { logout } from "../../store/slices/authSlice";
import { authService } from "../../services/authService";
import ChatStorageService from "../../services/chatStorageService";

const { Header: AntHeader } = Layout;

const Header: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);

  const userMenuItems: MenuProps["items"] = [
    {
      key: "profile",
      icon: <UserOutlined />,
      label: "Profile",
    },
    {
      key: "settings",
      icon: <SettingOutlined />,
      label: "Settings",
    },
    {
      type: "divider",
    },
    {
      key: "logout",
      icon: <LogoutOutlined />,
      label: "Logout",
      danger: true,
    },
  ];

  const handleMenuClick: MenuProps["onClick"] = async (e) => {
    switch (e.key) {
      case "profile":
        navigate("/profile");
        break;
      case "settings":
        navigate("/settings");
        break;
      case "logout":
        try {
          await authService.logout();
          dispatch(logout());
          message.success("Logged out successfully");
          navigate("/login");
          // Clear chat and conversation storage
          ChatStorageService.clearMessages();
          localStorage.removeItem("aura_conversations");
          localStorage.removeItem("aura_active_conversation_id");
        } catch (error) {
          message.error("Logout failed");
        }
        break;
      default:
        break;
    }
  };

  return (
    <AntHeader
      style={{
        padding: "0 24px",
        background: "#fff",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
      }}
    >
      <div style={{ fontSize: "18px", fontWeight: "bold", color: "#1890ff" }}>
        AURA Assistant
      </div>

      <Space size="large">
        <Badge count={3} size="small">
          <BellOutlined style={{ fontSize: "18px", cursor: "pointer" }} />
        </Badge>

        <Dropdown
          menu={{ items: userMenuItems, onClick: handleMenuClick }}
          placement="bottomRight"
          arrow
        >
          <Avatar
            style={{ cursor: "pointer", backgroundColor: "#1890ff" }}
            icon={<UserOutlined />}
          >
            {(user?.name || user?.full_name)?.charAt(0).toUpperCase()}
          </Avatar>
        </Dropdown>
      </Space>
    </AntHeader>
  );
};

export default Header;
