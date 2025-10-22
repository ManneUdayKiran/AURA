import React, { useEffect } from "react";
import { Form, Input, Button, Card, Typography, message, Divider } from "antd";
import { LockOutlined, MailOutlined } from "@ant-design/icons";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAppDispatch, useAppSelector } from "../hooks";
import {
  loginStart,
  loginSuccess,
  loginFailure,
  clearError,
} from "../store/slices/authSlice";
import { authService } from "../services/authService";
import { LoginCredentials } from "../types";

const { Title, Text } = Typography;

const Login: React.FC = () => {
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useAppDispatch();
  const { loading, error, isAuthenticated } = useAppSelector(
    (state) => state.auth
  );

  // Redirect if already authenticated
  useEffect(() => {
    if (isAuthenticated) {
      const from = location.state?.from?.pathname || "/";
      navigate(from, { replace: true });
    }
  }, [isAuthenticated, navigate, location]);

  // Clear errors when component unmounts or error changes
  useEffect(() => {
    return () => {
      if (error) {
        dispatch(clearError());
      }
    };
  }, [dispatch, error]);

  const handleLogin = async (values: LoginCredentials) => {
    try {
      dispatch(loginStart());
      const authData = await authService.login(values);
      dispatch(loginSuccess(authData.user));

      message.success("Login successful!");

      // Redirect to intended page or dashboard
      const from = location.state?.from?.pathname || "/";
      navigate(from, { replace: true });
    } catch (error: any) {
      dispatch(loginFailure(error.message));
      message.error(error.message || "Login failed");
    }
  };

  return (
    <div className="auth-container">
      <Card className="auth-card login-card">
        <div className="auth-header">
          <div className="auth-logo">
            <span
              style={{ color: "white", fontSize: "24px", fontWeight: "bold" }}
            >
              A
            </span>
          </div>
          <Title level={2} style={{ marginBottom: "8px", color: "#1f2937" }}>
            Welcome to AURA
          </Title>
          <Text type="secondary" style={{ fontSize: "16px" }}>
            Your AI Unified Responsive Assistant
          </Text>
        </div>

        <Form
          form={form}
          name="login"
          onFinish={handleLogin}
          autoComplete="off"
          layout="vertical"
          size="large"
        >
          <Form.Item
            name="email"
            label="Email"
            rules={[
              { required: true, message: "Please input your email!" },
              { type: "email", message: "Please enter a valid email!" },
            ]}
          >
            <Input
              prefix={<MailOutlined />}
              placeholder="Enter your email"
              autoComplete="email"
            />
          </Form.Item>

          <Form.Item
            name="password"
            label="Password"
            rules={[{ required: true, message: "Please input your password!" }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="Enter your password"
              autoComplete="current-password"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              size="large"
              block
              className="auth-button"
            >
              {loading ? "Signing in..." : "Sign In"}
            </Button>
          </Form.Item>

          {error && (
            <Form.Item>
              <div className="auth-error">{error}</div>
            </Form.Item>
          )}
        </Form>

        <Divider style={{ margin: "24px 0" }} />

        <div className="auth-link" style={{ marginBottom: "16px" }}>
          <Text type="secondary" style={{ fontSize: "15px" }}>
            Don't have an account?{" "}
            <Link
              to="/register"
              style={{
                color: "#1890ff",
                textDecoration: "none",
                fontWeight: 500,
              }}
            >
              Sign up
            </Link>
          </Text>
        </div>

        <div className="auth-link">
          <Link
            to="/forgot-password"
            style={{
              fontSize: "14px",
              color: "#8c8c8c",
              textDecoration: "none",
            }}
          >
            Forgot your password?
          </Link>
        </div>
      </Card>
    </div>
  );
};

export default Login;
