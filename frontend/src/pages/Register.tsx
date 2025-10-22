import React, { useEffect } from "react";
import { Form, Input, Button, Card, Typography, message, Divider } from "antd";
import { LockOutlined, MailOutlined, UserOutlined } from "@ant-design/icons";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAppDispatch, useAppSelector } from "../hooks";
import {
  loginStart,
  loginSuccess,
  loginFailure,
  clearError,
} from "../store/slices/authSlice";
import { authService } from "../services/authService";
import { RegisterCredentials } from "../types";

const { Title, Text } = Typography;

const Register: React.FC = () => {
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

  // Clear errors when component unmounts
  useEffect(() => {
    return () => {
      if (error) {
        dispatch(clearError());
      }
    };
  }, [dispatch, error]);

  const handleRegister = async (values: RegisterCredentials) => {
    try {
      dispatch(loginStart());
      const authData = await authService.register(values);
      dispatch(loginSuccess(authData.user));

      message.success("Registration successful! Welcome to AURA!");

      // Redirect to dashboard
      navigate("/", { replace: true });
    } catch (error: any) {
      dispatch(loginFailure(error.message));
      message.error(error.message || "Registration failed");
    }
  };

  return (
    <div className="auth-container">
      <Card className="auth-card">
        <div className="auth-header">
          <div className="auth-logo">
            <span
              style={{ color: "white", fontSize: "24px", fontWeight: "bold" }}
            >
              A
            </span>
          </div>
          <Title level={2} style={{ marginBottom: "8px", color: "#1f2937" }}>
            Join AURA
          </Title>
          <Text type="secondary" style={{ fontSize: "16px" }}>
            Create your account to get started
          </Text>
        </div>

        <Form
          form={form}
          name="register"
          onFinish={handleRegister}
          autoComplete="off"
          layout="vertical"
          size="large"
        >
          <Form.Item
            name="name"
            label="Full Name"
            rules={[
              { required: true, message: "Please input your name!" },
              { min: 2, message: "Name must be at least 2 characters!" },
            ]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="Enter your full name"
              autoComplete="name"
            />
          </Form.Item>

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
            rules={[
              { required: true, message: "Please input your password!" },
              { min: 6, message: "Password must be at least 6 characters!" },
              {
                pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
                message:
                  "Password must contain at least one uppercase letter, one lowercase letter, and one number!",
              },
            ]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="Enter your password"
              autoComplete="new-password"
            />
          </Form.Item>

          <Form.Item
            name="confirmPassword"
            label="Confirm Password"
            dependencies={["password"]}
            rules={[
              { required: true, message: "Please confirm your password!" },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue("password") === value) {
                    return Promise.resolve();
                  }
                  return Promise.reject(new Error("Passwords don't match!"));
                },
              }),
            ]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="Confirm your password"
              autoComplete="new-password"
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
              {loading ? "Creating Account..." : "Create Account"}
            </Button>
          </Form.Item>

          {error && (
            <Form.Item>
              <div className="auth-error">{error}</div>
            </Form.Item>
          )}
        </Form>

        <Divider style={{ margin: "24px 0" }} />

        <div className="auth-link">
          <Text type="secondary" style={{ fontSize: "15px" }}>
            Already have an account?{" "}
            <Link
              to="/login"
              style={{
                color: "#1890ff",
                textDecoration: "none",
                fontWeight: 500,
              }}
            >
              Sign in
            </Link>
          </Text>
        </div>
      </Card>
    </div>
  );
};

export default Register;
