import React, { useState } from "react";
import {
  Card,
  Form,
  Input,
  Switch,
  Button,
  Divider,
  Space,
  Select,
  message,
  Row,
  Col,
  Avatar,
  Upload,
} from "antd";
import {
  UserOutlined,
  BellOutlined,
  LockOutlined,
  GlobalOutlined,
  UploadOutlined,
  SaveOutlined,
} from "@ant-design/icons";
import type { UploadProps } from "antd";

const { Option } = Select;
const { TextArea } = Input;

const Settings: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const initialValues = {
    name: "John Doe",
    email: "john.doe@example.com",
    bio: "AI enthusiast and productivity lover",
    notifications: {
      email: true,
      push: true,
      sms: false,
      taskReminders: true,
      dailySummary: true,
    },
    privacy: {
      dataCollection: false,
      analytics: true,
      personalizedAds: false,
    },
    preferences: {
      theme: "light",
      language: "en",
      timezone: "UTC",
      dateFormat: "MM/DD/YYYY",
    },
  };

  const handleSave = async (values: any) => {
    setLoading(true);
    try {
      // Simulate API call
      await new Promise((resolve) => setTimeout(resolve, 1000));
      console.log("Settings saved:", values);
      message.success("Settings saved successfully!");
    } catch (error) {
      message.error("Failed to save settings");
    } finally {
      setLoading(false);
    }
  };

  const uploadProps: UploadProps = {
    name: "avatar",
    listType: "picture-card",
    className: "avatar-uploader",
    showUploadList: false,
    beforeUpload: (file) => {
      const isJpgOrPng =
        file.type === "image/jpeg" || file.type === "image/png";
      if (!isJpgOrPng) {
        message.error("You can only upload JPG/PNG file!");
      }
      const isLt2M = file.size / 1024 / 1024 < 2;
      if (!isLt2M) {
        message.error("Image must smaller than 2MB!");
      }
      return isJpgOrPng && isLt2M;
    },
    onChange: (info) => {
      if (info.file.status === "done") {
        message.success("Avatar updated successfully!");
      }
    },
  };

  return (
    <div>
      <h1 style={{ marginBottom: "24px", fontSize: "28px" }}>Settings</h1>

      <Form
        form={form}
        layout="vertical"
        initialValues={initialValues}
        onFinish={handleSave}
      >
        <Row gutter={[24, 24]}>
          {/* Profile Settings */}
          <Col xs={24} lg={12}>
            <Card
              title={
                <>
                  <UserOutlined /> Profile
                </>
              }
            >
              <div style={{ textAlign: "center", marginBottom: "24px" }}>
                <Upload {...uploadProps}>
                  <Avatar size={80} icon={<UserOutlined />} />
                  <div style={{ marginTop: "8px" }}>
                    <Button icon={<UploadOutlined />} size="small">
                      Upload Avatar
                    </Button>
                  </div>
                </Upload>
              </div>

              <Form.Item
                name="name"
                label="Full Name"
                rules={[{ required: true, message: "Please enter your name" }]}
              >
                <Input placeholder="Enter your full name" />
              </Form.Item>

              <Form.Item
                name="email"
                label="Email"
                rules={[
                  { required: true, message: "Please enter your email" },
                  { type: "email", message: "Please enter a valid email" },
                ]}
              >
                <Input placeholder="Enter your email" />
              </Form.Item>

              <Form.Item name="bio" label="Bio">
                <TextArea
                  rows={3}
                  placeholder="Tell us about yourself"
                  maxLength={200}
                  showCount
                />
              </Form.Item>
            </Card>
          </Col>

          {/* Notification Settings */}
          <Col xs={24} lg={12}>
            <Card
              title={
                <>
                  <BellOutlined /> Notifications
                </>
              }
            >
              <Form.Item
                name={["notifications", "email"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Email Notifications</span>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                name={["notifications", "push"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Push Notifications</span>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                name={["notifications", "sms"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>SMS Notifications</span>
                  <Switch />
                </div>
              </Form.Item>

              <Divider />

              <Form.Item
                name={["notifications", "taskReminders"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Task Reminders</span>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                name={["notifications", "dailySummary"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Daily Summary</span>
                  <Switch />
                </div>
              </Form.Item>
            </Card>
          </Col>

          {/* Privacy Settings */}
          <Col xs={24} lg={12}>
            <Card
              title={
                <>
                  <LockOutlined /> Privacy
                </>
              }
            >
              <Form.Item
                name={["privacy", "dataCollection"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Allow Data Collection</span>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                name={["privacy", "analytics"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Usage Analytics</span>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                name={["privacy", "personalizedAds"]}
                valuePropName="checked"
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span>Personalized Ads</span>
                  <Switch />
                </div>
              </Form.Item>
            </Card>
          </Col>

          {/* Preferences */}
          <Col xs={24} lg={12}>
            <Card
              title={
                <>
                  <GlobalOutlined /> Preferences
                </>
              }
            >
              <Form.Item name={["preferences", "theme"]} label="Theme">
                <Select>
                  <Option value="light">Light</Option>
                  <Option value="dark">Dark</Option>
                  <Option value="auto">Auto</Option>
                </Select>
              </Form.Item>

              <Form.Item name={["preferences", "language"]} label="Language">
                <Select>
                  <Option value="en">English</Option>
                  <Option value="es">Spanish</Option>
                  <Option value="fr">French</Option>
                  <Option value="de">German</Option>
                </Select>
              </Form.Item>

              <Form.Item name={["preferences", "timezone"]} label="Timezone">
                <Select>
                  <Option value="UTC">UTC</Option>
                  <Option value="EST">Eastern Time</Option>
                  <Option value="PST">Pacific Time</Option>
                  <Option value="CET">Central European Time</Option>
                </Select>
              </Form.Item>

              <Form.Item
                name={["preferences", "dateFormat"]}
                label="Date Format"
              >
                <Select>
                  <Option value="MM/DD/YYYY">MM/DD/YYYY</Option>
                  <Option value="DD/MM/YYYY">DD/MM/YYYY</Option>
                  <Option value="YYYY-MM-DD">YYYY-MM-DD</Option>
                </Select>
              </Form.Item>
            </Card>
          </Col>
        </Row>

        <Divider />

        <div style={{ textAlign: "center" }}>
          <Space>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              icon={<SaveOutlined />}
              size="large"
            >
              Save Settings
            </Button>
            <Button size="large" onClick={() => form.resetFields()}>
              Reset
            </Button>
          </Space>
        </div>
      </Form>
    </div>
  );
};

export default Settings;
