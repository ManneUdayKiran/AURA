import React, { useState, useEffect } from "react";
import {
  Card,
  Form,
  Input,
  Button,
  Typography,
  Avatar,
  message,
  Divider,
  Row,
  Col,
  Tag,
  Select,
  DatePicker,
  Upload,
  Progress,
  Descriptions,
  Badge,
  Space,
  Tooltip,
} from "antd";
import {
  UserOutlined,
  MailOutlined,
  LockOutlined,
  EditOutlined,
  CameraOutlined,
  PhoneOutlined,
  EnvironmentOutlined,
  BookOutlined,
  HeartOutlined,
  CalendarOutlined,
  BulbOutlined,
  CheckCircleOutlined,
} from "@ant-design/icons";
import { useAppSelector, useAppDispatch } from "../hooks";
import { updateProfile } from "../store/slices/authSlice";
import { authService } from "../services/authService";
import { User } from "../types";
import dayjs from "dayjs";

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;

interface UserProfile {
  id?: string;
  user_id?: string;
  username?: string;
  date_of_birth?: string;
  phone_number?: string;
  role?: string;
  education_level?: string;
  bio?: string;
  interests?: string[];
  location?: string;
  avatar_url?: string;
  onboarding_completed?: boolean;
  created_at?: string;
  updated_at?: string;
}

const Profile: React.FC = () => {
  const [resumeUploading, setResumeUploading] = useState(false);
  const [resumeFileName, setResumeFileName] = useState<string | null>(null);
  const [resumeUploaded, setResumeUploaded] = useState(false);

  // Fetch resume status on mount
  useEffect(() => {
    fetch("/api/v1/user-profile/resume/status")
      .then((res) => res.json())
      .then((data) => {
        if (data && data.file_name) {
          setResumeFileName(data.file_name);
          setResumeUploaded(true);
        }
      });
  }, []);

  const handleResumeUpload = async (file: File) => {
    setResumeUploading(true);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await fetch("/api/v1/user-profile/resume/upload", {
        method: "POST",
        body: formData,
        credentials: "include",
      });
      const result = await response.json();
      if (response.ok) {
        setResumeFileName(file.name);
        setResumeUploaded(true);
        message.success(
          "Resume uploaded successfully! View recommendations on Dashboard."
        );
      } else {
        throw new Error(result.detail || "Upload failed");
      }
    } catch (err: any) {
      message.error("Failed to upload resume. Please try again.");
    } finally {
      setResumeUploading(false);
    }
    return false;
  };
  const [form] = Form.useForm();
  const [passwordForm] = Form.useForm();
  const [profileForm] = Form.useForm();
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);
  const [updating, setUpdating] = useState(false);
  const [changingPassword, setChangingPassword] = useState(false);
  const [editingProfile, setEditingProfile] = useState(false);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [loadingProfile, setLoadingProfile] = useState(false);
  const [roles, setRoles] = useState<any[]>([]);
  const [educationLevels, setEducationLevels] = useState<any[]>([]);

  // Load user profile on component mount
  useEffect(() => {
    loadUserProfile();
    loadRoles();
    loadEducationLevels();
  }, []);

  const loadUserProfile = async () => {
    try {
      setLoadingProfile(true);
      const token = localStorage.getItem("authToken");
      const response = await fetch("/api/v1/user-profile/profile", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const profileData = await response.json();
        setUserProfile(profileData);

        // Set form values if profile exists
        if (profileData.exists !== false) {
          profileForm.setFieldsValue({
            username: profileData.username,
            date_of_birth: profileData.date_of_birth
              ? dayjs(profileData.date_of_birth)
              : null,
            phone_number: profileData.phone_number,
            role: profileData.role,
            education_level: profileData.education_level,
            bio: profileData.bio,
            location: profileData.location,
          });
        }
      }
    } catch (error) {
      console.error("Error loading profile:", error);
    } finally {
      setLoadingProfile(false);
    }
  };

  const loadRoles = async () => {
    try {
      const response = await fetch("/api/v1/user-profile/roles");
      const data = await response.json();
      setRoles(data.roles || []);
    } catch (error) {
      console.error("Error loading roles:", error);
    }
  };

  const loadEducationLevels = async () => {
    try {
      const response = await fetch("/api/v1/user-profile/education-levels");
      const data = await response.json();
      setEducationLevels(data.education_levels || []);
    } catch (error) {
      console.error("Error loading education levels:", error);
    }
  };

  const handleUpdateProfile = async (values: Partial<User>) => {
    try {
      setUpdating(true);
      const updatedUser = await authService.updateProfile(values);
      dispatch(updateProfile(updatedUser));
      message.success("Profile updated successfully!");
    } catch (error: any) {
      message.error(error.message || "Failed to update profile");
    } finally {
      setUpdating(false);
    }
  };

  const handleChangePassword = async (values: any) => {
    try {
      setChangingPassword(true);
      await authService.changePassword(
        values.currentPassword,
        values.newPassword
      );
      message.success("Password changed successfully!");
      passwordForm.resetFields();
    } catch (error: any) {
      message.error(error.message || "Failed to change password");
    } finally {
      setChangingPassword(false);
    }
  };

  const handleUpdateExtendedProfile = async (values: any) => {
    try {
      setUpdating(true);
      const token = localStorage.getItem("authToken");

      // Prepare the data
      const profileData = {
        ...values,
        date_of_birth: values.date_of_birth
          ? values.date_of_birth.format("YYYY-MM-DD")
          : null,
      };

      const response = await fetch("/api/v1/user-profile/profile", {
        method: userProfile?.exists === false ? "POST" : "PATCH",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify(profileData),
      });

      if (response.ok) {
        const updatedProfile = await response.json();
        setUserProfile(updatedProfile);
        setEditingProfile(false);
        message.success("Profile updated successfully!");
      } else {
        const error = await response.json();
        throw new Error(error.detail || "Failed to update profile");
      }
    } catch (error: any) {
      message.error(error.message || "Failed to update profile");
    } finally {
      setUpdating(false);
    }
  };

  const handleAvatarUpload = async (file: File) => {
    try {
      const formData = new FormData();
      formData.append("file", file);

      const token = localStorage.getItem("authToken");
      const response = await fetch("/api/v1/user-profile/avatar/upload", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      });

      const result = await response.json();
      if (response.ok) {
        setUserProfile((prev) =>
          prev ? { ...prev, avatar_url: result.avatar_url } : null
        );
        message.success("Avatar uploaded successfully!");
      } else {
        throw new Error(result.detail || "Upload failed");
      }
    } catch (error: any) {
      message.error("Failed to upload avatar. Please try again.");
    }
  };

  const displayName =
    user?.name || user?.full_name || userProfile?.username || "User";
  const initials = displayName
    .split(" ")
    .map((n) => n.charAt(0))
    .join("")
    .toUpperCase();

  const profileCompletion = userProfile
    ? Math.round(
        (((userProfile.username ? 1 : 0) +
          (userProfile.date_of_birth ? 1 : 0) +
          (userProfile.phone_number ? 1 : 0) +
          (userProfile.role ? 1 : 0) +
          (userProfile.education_level ? 1 : 0) +
          (userProfile.bio ? 1 : 0) +
          (userProfile.location ? 1 : 0) +
          (userProfile.avatar_url ? 1 : 0) +
          (userProfile.interests && userProfile.interests.length > 0 ? 1 : 0)) /
          9) *
          100
      )
    : 0;

  return (
    <div style={{ padding: "24px", maxWidth: "1200px", margin: "0 auto" }}>
      <div style={{ marginBottom: "24px" }}>
        <Title level={2}>
          <UserOutlined style={{ marginRight: "8px" }} />
          My Profile
        </Title>
        <Text type="secondary">
          Manage your personal information and account preferences
        </Text>
      </div>

      {/* Profile Header Card */}
      <Card style={{ marginBottom: "24px" }}>
        <Row align="middle" gutter={[24, 24]}>
          <Col>
            <div style={{ position: "relative" }}>
              <Avatar
                size={120}
                src={userProfile?.avatar_url}
                style={{ backgroundColor: "#1890ff" }}
                icon={<UserOutlined />}
              >
                {!userProfile?.avatar_url && initials}
              </Avatar>
              <Upload
                showUploadList={false}
                beforeUpload={(file) => {
                  handleAvatarUpload(file);
                  return false;
                }}
                accept="image/*"
              >
                <Button
                  size="small"
                  shape="circle"
                  icon={<CameraOutlined />}
                  style={{
                    position: "absolute",
                    bottom: 0,
                    right: 0,
                    backgroundColor: "#fff",
                    boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
                  }}
                />
              </Upload>
            </div>
          </Col>
          <Col flex={1}>
            <Title level={3} style={{ marginBottom: "8px" }}>
              {displayName}
              {userProfile?.onboarding_completed && (
                <Tooltip title="Profile completed">
                  <CheckCircleOutlined
                    style={{ color: "#52c41a", marginLeft: "8px" }}
                  />
                </Tooltip>
              )}
            </Title>
            <Text type="secondary" style={{ fontSize: "16px" }}>
              {user?.email}
            </Text>

            <div style={{ marginTop: "16px" }}>
              <Text strong>Profile Completion</Text>
              <Progress
                percent={profileCompletion}
                strokeColor={profileCompletion === 100 ? "#52c41a" : "#1890ff"}
                style={{ marginBottom: "8px" }}
              />
              <Space>
                {userProfile?.role && (
                  <Tag color="blue" icon={<BulbOutlined />}>
                    {userProfile.role.replace("_", " ").toUpperCase()}
                  </Tag>
                )}
                {userProfile?.location && (
                  <Tag icon={<EnvironmentOutlined />}>
                    {userProfile.location}
                  </Tag>
                )}
              </Space>
            </div>
          </Col>
          <Col>
            <Button
              type="primary"
              icon={<EditOutlined />}
              onClick={() => setEditingProfile(true)}
            >
              Edit Profile
            </Button>
          </Col>
        </Row>
      </Card>

      <Row gutter={[24, 24]}>
        {/* Resume Upload Section */}
        <Col xs={24} lg={16}>
          <Card title="Resume (CV)" style={{ marginBottom: 24 }}>
            <p>
              Upload your resume to get personalized job and course
              recommendations based on your skills and experience. Supported
              formats: PDF, DOCX.
            </p>
            <Upload
              showUploadList={false}
              beforeUpload={handleResumeUpload}
              accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              disabled={resumeUploading}
            >
              <Button loading={resumeUploading} type="primary">
                {resumeUploaded ? "Replace Resume" : "Upload Resume"}
              </Button>
            </Upload>
            {resumeUploaded && resumeFileName && (
              <div style={{ marginTop: 12 }}>
                <strong>Uploaded:</strong> {resumeFileName}
              </div>
            )}
            {!resumeUploaded && (
              <div style={{ marginTop: 12, color: "#888" }}>
                No resume uploaded yet.
              </div>
            )}
          </Card>
        </Col>

        {/* Profile Details */}
        <Col xs={24} lg={16}>
          <Card
            title="Profile Information"
            loading={loadingProfile}
            extra={
              <Button
                type="text"
                icon={<EditOutlined />}
                onClick={() => setEditingProfile(true)}
              >
                Edit
              </Button>
            }
          >
            {userProfile && userProfile.exists !== false ? (
              <Descriptions column={1} bordered>
                <Descriptions.Item label="Username">
                  {userProfile.username || "Not set"}
                </Descriptions.Item>
                <Descriptions.Item label="Date of Birth">
                  {userProfile.date_of_birth
                    ? dayjs(userProfile.date_of_birth).format("MMMM DD, YYYY")
                    : "Not set"}
                </Descriptions.Item>
                <Descriptions.Item label="Phone Number">
                  <Space>
                    <PhoneOutlined />
                    {userProfile.phone_number || "Not set"}
                  </Space>
                </Descriptions.Item>
                <Descriptions.Item label="Role">
                  <Space>
                    <BulbOutlined />
                    {userProfile.role
                      ? userProfile.role.replace("_", " ").toUpperCase()
                      : "Not set"}
                  </Space>
                </Descriptions.Item>
                <Descriptions.Item label="Education Level">
                  <Space>
                    <BookOutlined />
                    {userProfile.education_level
                      ? userProfile.education_level
                          .replace("_", " ")
                          .toUpperCase()
                      : "Not set"}
                  </Space>
                </Descriptions.Item>
                <Descriptions.Item label="Location">
                  <Space>
                    <EnvironmentOutlined />
                    {userProfile.location || "Not set"}
                  </Space>
                </Descriptions.Item>
                <Descriptions.Item label="Bio">
                  {userProfile.bio || "No bio added yet"}
                </Descriptions.Item>
                <Descriptions.Item label="Interests">
                  {userProfile.interests && userProfile.interests.length > 0 ? (
                    <div>
                      {userProfile.interests.map((interest) => (
                        <Tag
                          key={interest}
                          color="geekblue"
                          style={{ marginBottom: "4px" }}
                        >
                          <HeartOutlined style={{ marginRight: "4px" }} />
                          {interest}
                        </Tag>
                      ))}
                    </div>
                  ) : (
                    "No interests added yet"
                  )}
                </Descriptions.Item>
              </Descriptions>
            ) : (
              <div style={{ textAlign: "center", padding: "40px" }}>
                <UserOutlined
                  style={{
                    fontSize: "48px",
                    color: "#ccc",
                    marginBottom: "16px",
                  }}
                />
                <Title level={4} type="secondary">
                  Complete Your Profile
                </Title>
                <Paragraph type="secondary">
                  Add your personal information to get personalized
                  recommendations and features.
                </Paragraph>
                <Button type="primary" onClick={() => setEditingProfile(true)}>
                  Complete Profile
                </Button>
              </div>
            )}
          </Card>
        </Col>

        {/* Account Settings */}
        <Col xs={24} lg={8}>
          {/* Basic Account Info */}
          <Card title="Account Information" style={{ marginBottom: "24px" }}>
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                full_name: user?.full_name || user?.name,
                email: user?.email,
              }}
              onFinish={handleUpdateProfile}
            >
              <Form.Item
                name="full_name"
                label="Full Name"
                rules={[
                  { required: true, message: "Please enter your full name" },
                  { min: 2, message: "Name must be at least 2 characters" },
                ]}
              >
                <Input prefix={<UserOutlined />} />
              </Form.Item>

              <Form.Item
                name="email"
                label="Email"
                rules={[
                  { required: true, message: "Please enter your email" },
                  { type: "email", message: "Please enter a valid email" },
                ]}
              >
                <Input prefix={<MailOutlined />} />
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={updating}
                  block
                >
                  Update Account
                </Button>
              </Form.Item>
            </Form>
          </Card>

          {/* Change Password */}
          <Card title="Security">
            <Form
              form={passwordForm}
              layout="vertical"
              onFinish={handleChangePassword}
            >
              <Form.Item
                name="currentPassword"
                label="Current Password"
                rules={[
                  {
                    required: true,
                    message: "Please enter your current password",
                  },
                ]}
              >
                <Input.Password prefix={<LockOutlined />} />
              </Form.Item>

              <Form.Item
                name="newPassword"
                label="New Password"
                rules={[
                  { required: true, message: "Please enter your new password" },
                  { min: 6, message: "Password must be at least 6 characters" },
                ]}
              >
                <Input.Password prefix={<LockOutlined />} />
              </Form.Item>

              <Form.Item
                name="confirmPassword"
                label="Confirm New Password"
                dependencies={["newPassword"]}
                rules={[
                  {
                    required: true,
                    message: "Please confirm your new password",
                  },
                  ({ getFieldValue }) => ({
                    validator(_, value) {
                      if (!value || getFieldValue("newPassword") === value) {
                        return Promise.resolve();
                      }
                      return Promise.reject(new Error("Passwords don't match"));
                    },
                  }),
                ]}
              >
                <Input.Password prefix={<LockOutlined />} />
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={changingPassword}
                  block
                >
                  Change Password
                </Button>
              </Form.Item>
            </Form>
          </Card>
        </Col>
      </Row>

      {/* Edit Profile Modal */}
      {editingProfile && (
        <Card
          title="Edit Profile"
          style={{
            position: "fixed",
            top: "50%",
            left: "50%",
            transform: "translate(-50%, -50%)",
            width: "90%",
            maxWidth: "600px",
            maxHeight: "80vh",
            overflow: "auto",
            zIndex: 1000,
            boxShadow: "0 4px 20px rgba(0,0,0,0.15)",
          }}
          extra={
            <Button onClick={() => setEditingProfile(false)}>Cancel</Button>
          }
        >
          <Form
            form={profileForm}
            layout="vertical"
            onFinish={handleUpdateExtendedProfile}
          >
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="username"
                  label="Username"
                  rules={[
                    { required: true, message: "Please enter a username" },
                    {
                      min: 3,
                      message: "Username must be at least 3 characters",
                    },
                  ]}
                >
                  <Input prefix={<UserOutlined />} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="date_of_birth" label="Date of Birth">
                  <DatePicker
                    style={{ width: "100%" }}
                    disabledDate={(current) =>
                      current && current > dayjs().endOf("day")
                    }
                  />
                </Form.Item>
              </Col>
            </Row>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item name="phone_number" label="Phone Number">
                  <Input prefix={<PhoneOutlined />} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="location" label="Location">
                  <Input prefix={<EnvironmentOutlined />} />
                </Form.Item>
              </Col>
            </Row>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item name="role" label="Role">
                  <Select placeholder="Select your role">
                    {roles.map((role) => (
                      <Option key={role.value} value={role.value}>
                        {role.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="education_level" label="Education Level">
                  <Select placeholder="Select education level">
                    {educationLevels.map((level) => (
                      <Option key={level.value} value={level.value}>
                        {level.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
            </Row>

            <Form.Item name="bio" label="Bio">
              <Input.TextArea
                rows={4}
                placeholder="Tell us about yourself..."
                maxLength={500}
                showCount
              />
            </Form.Item>

            <Form.Item>
              <Space>
                <Button type="primary" htmlType="submit" loading={updating}>
                  Save Changes
                </Button>
                <Button onClick={() => setEditingProfile(false)}>Cancel</Button>
              </Space>
            </Form.Item>
          </Form>
        </Card>
      )}

      {editingProfile && (
        <div
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: "rgba(0,0,0,0.5)",
            zIndex: 999,
          }}
          onClick={() => setEditingProfile(false)}
        />
      )}
    </div>
  );
};

export default Profile;
