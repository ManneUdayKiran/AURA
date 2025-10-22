/**
 * Auth Debug Component - Check authentication status
 */
import React, { useState, useEffect } from "react";
import { Card, Button, Space, Typography, Alert, Divider, Tag } from "antd";
import {
  BugOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
} from "@ant-design/icons";
import apiClient from "../services/api";
import { authService } from "../services/authService";

const { Text, Paragraph } = Typography;

const AuthDebug: React.FC = () => {
  const [debugInfo, setDebugInfo] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      setLoading(true);

      // Get local storage data
      const token = localStorage.getItem("authToken");
      const userData = localStorage.getItem("userData");
      const refreshToken = localStorage.getItem("refreshToken");

      // Check service status
      const isAuthenticated = authService.isAuthenticated();
      const isTokenExpired = authService.isTokenExpired();

      // Try to call debug endpoint
      let debugResponse = null;
      try {
        const response = await apiClient.get("/debug/auth");
        debugResponse = response.data;
      } catch (error: any) {
        debugResponse = {
          status: "error",
          message: error.message,
          response_status: error.response?.status,
        };
      }

      // Try to call auth-required endpoint
      let authRequiredResponse = null;
      try {
        const response = await apiClient.get("/debug/auth-required");
        authRequiredResponse = response.data;
      } catch (error: any) {
        authRequiredResponse = {
          status: "error",
          message: error.message,
          response_status: error.response?.status,
        };
      }

      setDebugInfo({
        localStorage: {
          hasToken: !!token,
          tokenPreview: token ? token.substring(0, 20) + "..." : null,
          hasUserData: !!userData,
          userData: userData ? JSON.parse(userData) : null,
          hasRefreshToken: !!refreshToken,
        },
        authService: {
          isAuthenticated,
          isTokenExpired,
        },
        apiCalls: {
          debug: debugResponse,
          authRequired: authRequiredResponse,
        },
      });
    } catch (error) {
      console.error("Auth debug error:", error);
    } finally {
      setLoading(false);
    }
  };

  const clearAuth = () => {
    localStorage.removeItem("authToken");
    localStorage.removeItem("userData");
    localStorage.removeItem("refreshToken");
    checkAuthStatus();
  };

  const testCalendarAPI = async () => {
    try {
      setLoading(true);
      const response = await apiClient.get("/calendar/events");
      alert("Calendar API Success: " + JSON.stringify(response.data));
    } catch (error: any) {
      alert(
        "Calendar API Error: " +
          error.message +
          " (Status: " +
          error.response?.status +
          ")"
      );
    } finally {
      setLoading(false);
    }
  };

  if (!debugInfo) {
    return <Card loading={true} title="Checking Authentication..." />;
  }

  return (
    <Card
      title={
        <Space>
          <BugOutlined />
          Authentication Debug
        </Space>
      }
      style={{ maxWidth: 800, margin: "20px auto" }}
    >
      <Space direction="vertical" style={{ width: "100%" }}>
        {/* Local Storage Status */}
        <Alert
          message="Local Storage Status"
          description={
            <Space direction="vertical" style={{ width: "100%" }}>
              <div>
                <Text strong>Token: </Text>
                {debugInfo.localStorage.hasToken ? (
                  <Tag color="green" icon={<CheckCircleOutlined />}>
                    Present ({debugInfo.localStorage.tokenPreview})
                  </Tag>
                ) : (
                  <Tag color="red" icon={<CloseCircleOutlined />}>
                    Missing
                  </Tag>
                )}
              </div>
              <div>
                <Text strong>User Data: </Text>
                {debugInfo.localStorage.hasUserData ? (
                  <Tag color="green" icon={<CheckCircleOutlined />}>
                    Present ({debugInfo.localStorage.userData?.email})
                  </Tag>
                ) : (
                  <Tag color="red" icon={<CloseCircleOutlined />}>
                    Missing
                  </Tag>
                )}
              </div>
              <div>
                <Text strong>Refresh Token: </Text>
                {debugInfo.localStorage.hasRefreshToken ? (
                  <Tag color="green" icon={<CheckCircleOutlined />}>
                    Present
                  </Tag>
                ) : (
                  <Tag color="red" icon={<CloseCircleOutlined />}>
                    Missing
                  </Tag>
                )}
              </div>
            </Space>
          }
          type={debugInfo.localStorage.hasToken ? "success" : "error"}
        />

        {/* Auth Service Status */}
        <Alert
          message="Auth Service Status"
          description={
            <Space direction="vertical">
              <div>
                <Text strong>Is Authenticated: </Text>
                <Tag
                  color={
                    debugInfo.authService.isAuthenticated ? "green" : "red"
                  }
                >
                  {debugInfo.authService.isAuthenticated ? "Yes" : "No"}
                </Tag>
              </div>
              <div>
                <Text strong>Token Expired: </Text>
                <Tag
                  color={debugInfo.authService.isTokenExpired ? "red" : "green"}
                >
                  {debugInfo.authService.isTokenExpired ? "Yes" : "No"}
                </Tag>
              </div>
            </Space>
          }
          type={
            debugInfo.authService.isAuthenticated &&
            !debugInfo.authService.isTokenExpired
              ? "success"
              : "warning"
          }
        />

        {/* API Call Results */}
        <Alert
          message="API Debug Results"
          description={
            <Space direction="vertical" style={{ width: "100%" }}>
              <div>
                <Text strong>Debug Endpoint: </Text>
                <Tag
                  color={
                    debugInfo.apiCalls.debug.status === "valid_token"
                      ? "green"
                      : "red"
                  }
                >
                  {debugInfo.apiCalls.debug.status}
                </Tag>
                <Paragraph code style={{ fontSize: "12px", marginTop: 8 }}>
                  {JSON.stringify(debugInfo.apiCalls.debug, null, 2)}
                </Paragraph>
              </div>
              <div>
                <Text strong>Auth Required Endpoint: </Text>
                <Tag
                  color={
                    debugInfo.apiCalls.authRequired.status === "authenticated"
                      ? "green"
                      : "red"
                  }
                >
                  {debugInfo.apiCalls.authRequired.status}
                </Tag>
                <Paragraph code style={{ fontSize: "12px", marginTop: 8 }}>
                  {JSON.stringify(debugInfo.apiCalls.authRequired, null, 2)}
                </Paragraph>
              </div>
            </Space>
          }
          type="info"
        />

        <Divider />

        <Space wrap>
          <Button type="primary" onClick={checkAuthStatus} loading={loading}>
            Refresh Debug Info
          </Button>

          <Button onClick={testCalendarAPI} loading={loading}>
            Test Calendar API
          </Button>

          <Button danger onClick={clearAuth}>
            Clear Auth Data
          </Button>

          <Button onClick={() => (window.location.href = "/login")}>
            Go to Login
          </Button>
        </Space>
      </Space>
    </Card>
  );
};

export default AuthDebug;
