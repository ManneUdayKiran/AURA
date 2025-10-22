import React, { useState, useEffect } from "react";
import {
  Modal,
  Steps,
  Form,
  Input,
  Select,
  DatePicker,
  Upload,
  Button,
  Typography,
  Space,
  Row,
  Col,
  Tag,
  Avatar,
  Progress,
  message,
  Divider,
} from "antd";
import {
  UserOutlined,
  CameraOutlined,
  HeartOutlined,
  BookOutlined,
  BulbOutlined,
  RocketOutlined,
  CalendarOutlined,
  PhoneOutlined,
  EnvironmentOutlined,
  EditOutlined,
  CheckCircleOutlined,
  ArrowRightOutlined,
  ArrowLeftOutlined,
} from "@ant-design/icons";
import { motion, AnimatePresence } from "framer-motion";
import dayjs from "dayjs";
import "./UserOnboarding.css";

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;
const { TextArea } = Input;

interface OnboardingProps {
  visible: boolean;
  onComplete: (profileData: any) => void;
  onSkip: () => void;
}

interface ProfileData {
  username?: string;
  date_of_birth?: string;
  phone_number?: string;
  role?: string;
  education_level?: string;
  bio?: string;
  interests?: string[];
  location?: string;
  avatar_url?: string;
}

const UserOnboarding: React.FC<OnboardingProps> = ({
  visible,
  onComplete,
  onSkip,
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [profileData, setProfileData] = useState<ProfileData>({});
  const [availableInterests, setAvailableInterests] = useState<string[]>([]);
  const [selectedInterests, setSelectedInterests] = useState<string[]>([]);
  const [avatarUrl, setAvatarUrl] = useState<string>("");
  const [roles, setRoles] = useState<any[]>([]);
  const [educationLevels, setEducationLevels] = useState<any[]>([]);

  // Animation variants for smooth transitions
  const stepVariants = {
    initial: { opacity: 0, x: 100, scale: 0.95 },
    animate: { opacity: 1, x: 0, scale: 1 },
    exit: { opacity: 0, x: -100, scale: 0.95 },
  };

  const containerVariants = {
    initial: { opacity: 0 },
    animate: {
      opacity: 1,
      transition: {
        duration: 0.5,
        when: "beforeChildren",
        staggerChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
  };

  // Load initial data
  useEffect(() => {
    if (visible) {
      loadInterestSuggestions();
      loadRoles();
      loadEducationLevels();
    }
  }, [visible]);

  const loadInterestSuggestions = async () => {
    try {
      const token = localStorage.getItem("authToken");
      const response = await fetch(
        "/api/v1/user-profile/interests/suggestions",
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );
      const data = await response.json();
      setAvailableInterests(data.suggestions || []);
    } catch (error) {
      console.error("Error loading interests:", error);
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

  const handleNext = async () => {
    try {
      const values = await form.validateFields();

      // Update profile data with current step data
      const updatedData = { ...profileData, ...values };
      if (selectedInterests.length > 0) {
        updatedData.interests = selectedInterests;
      }
      if (avatarUrl) {
        updatedData.avatar_url = avatarUrl;
      }

      setProfileData(updatedData);

      // Save current step to backend
      await saveStep(currentStep, values);

      if (currentStep < steps.length - 1) {
        setCurrentStep(currentStep + 1);
        form.resetFields();
      } else {
        // Final step - complete onboarding
        await completeOnboarding(updatedData);
      }
    } catch (error) {
      console.error("Validation failed:", error);
    }
  };

  const handlePrev = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const saveStep = async (step: number, data: any) => {
    try {
      const token = localStorage.getItem("authToken");
      await fetch("/api/v1/user-profile/onboarding/step", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          step,
          data,
          completed: true,
        }),
      });
    } catch (error) {
      console.error("Error saving step:", error);
    }
  };

  const completeOnboarding = async (finalData: ProfileData) => {
    try {
      setLoading(true);
      const token = localStorage.getItem("authToken");

      // Create/update profile
      const response = await fetch("/api/v1/user-profile/profile", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          ...finalData,
          onboarding_completed: true,
        }),
      });

      if (response.ok) {
        // Mark onboarding as complete
        await fetch("/api/v1/user-profile/onboarding/complete", {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        message.success(
          "Welcome to AURA! Your profile has been set up successfully."
        );
        onComplete(finalData);
      } else {
        throw new Error("Failed to save profile");
      }
    } catch (error) {
      console.error("Error completing onboarding:", error);
      message.error(
        "There was an error setting up your profile. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleAvatarUpload = async (file: File) => {
    try {
      setLoading(true);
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
        setAvatarUrl(result.avatar_url);
        message.success("Avatar uploaded successfully!");
      } else {
        throw new Error(result.detail || "Upload failed");
      }
    } catch (error) {
      console.error("Error uploading avatar:", error);
      message.error("Failed to upload avatar. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleInterestToggle = (interest: string) => {
    const newInterests = selectedInterests.includes(interest)
      ? selectedInterests.filter((i) => i !== interest)
      : [...selectedInterests, interest];
    setSelectedInterests(newInterests);
  };

  // Onboarding steps configuration
  const steps = [
    {
      title: "Welcome!",
      icon: <RocketOutlined />,
      content: (
        <motion.div
          variants={containerVariants}
          initial="initial"
          animate="animate"
          className="onboarding-welcome"
        >
          <motion.div variants={itemVariants} className="welcome-content">
            <Avatar
              size={80}
              icon={<UserOutlined />}
              className="welcome-avatar"
            />
            <Title level={2}>Welcome to AURA! 🎉</Title>
            <Paragraph>
              Let's set up your profile to personalize your experience. This
              will only take a few minutes and help us provide better
              recommendations and features tailored just for you.
            </Paragraph>
            <Progress percent={0} showInfo={false} strokeColor="#1890ff" />
          </motion.div>
        </motion.div>
      ),
    },
    {
      title: "Basic Info",
      icon: <UserOutlined />,
      content: (
        <motion.div
          variants={containerVariants}
          initial="initial"
          animate="animate"
        >
          <motion.div variants={itemVariants}>
            <Title level={3}>Tell us about yourself</Title>
            <Form form={form} layout="vertical" className="onboarding-form">
              <motion.div variants={itemVariants}>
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
                  <Input
                    prefix={<UserOutlined />}
                    placeholder="Enter your username"
                    size="large"
                  />
                </Form.Item>
              </motion.div>

              <motion.div variants={itemVariants}>
                <Form.Item name="date_of_birth" label="Date of Birth">
                  <DatePicker
                    prefix={<CalendarOutlined />}
                    placeholder="Select your birth date"
                    size="large"
                    style={{ width: "100%" }}
                    disabledDate={(current) =>
                      current && current > dayjs().endOf("day")
                    }
                  />
                </Form.Item>
              </motion.div>

              <motion.div variants={itemVariants}>
                <Form.Item name="phone_number" label="Phone Number">
                  <Input
                    prefix={<PhoneOutlined />}
                    placeholder="Enter your phone number"
                    size="large"
                  />
                </Form.Item>
              </motion.div>
            </Form>
            <Progress percent={25} showInfo={false} strokeColor="#1890ff" />
          </motion.div>
        </motion.div>
      ),
    },
    {
      title: "Avatar",
      icon: <CameraOutlined />,
      content: (
        <motion.div
          variants={containerVariants}
          initial="initial"
          animate="animate"
        >
          <motion.div variants={itemVariants} className="avatar-step">
            <Title level={3}>Choose your avatar</Title>
            <Paragraph>
              Upload a profile picture or choose from our collection
            </Paragraph>

            <div className="avatar-selection">
              <div className="current-avatar">
                <Avatar
                  size={120}
                  src={avatarUrl}
                  icon={<UserOutlined />}
                  className="profile-avatar"
                />
              </div>

              <Upload
                showUploadList={false}
                beforeUpload={(file) => {
                  handleAvatarUpload(file);
                  return false;
                }}
                accept="image/*"
              >
                <Button
                  icon={<CameraOutlined />}
                  size="large"
                  loading={loading}
                >
                  Upload Photo
                </Button>
              </Upload>
            </div>
            <Progress percent={50} showInfo={false} strokeColor="#1890ff" />
          </motion.div>
        </motion.div>
      ),
    },
    {
      title: "Role & Education",
      icon: <BookOutlined />,
      content: (
        <motion.div
          variants={containerVariants}
          initial="initial"
          animate="animate"
        >
          <motion.div variants={itemVariants}>
            <Title level={3}>Your background</Title>
            <Form form={form} layout="vertical" className="onboarding-form">
              <motion.div variants={itemVariants}>
                <Form.Item
                  name="role"
                  label="What best describes your role?"
                  rules={[
                    { required: true, message: "Please select your role" },
                  ]}
                >
                  <Select placeholder="Select your role" size="large">
                    {roles.map((role) => (
                      <Option key={role.value} value={role.value}>
                        {role.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </motion.div>

              <motion.div variants={itemVariants}>
                <Form.Item name="education_level" label="Education Level">
                  <Select
                    placeholder="Select your education level"
                    size="large"
                  >
                    {educationLevels.map((level) => (
                      <Option key={level.value} value={level.value}>
                        {level.label}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </motion.div>

              <motion.div variants={itemVariants}>
                <Form.Item name="location" label="Location">
                  <Input
                    prefix={<EnvironmentOutlined />}
                    placeholder="Enter your city/country"
                    size="large"
                  />
                </Form.Item>
              </motion.div>
            </Form>
            <Progress percent={75} showInfo={false} strokeColor="#1890ff" />
          </motion.div>
        </motion.div>
      ),
    },
    {
      title: "Interests",
      icon: <HeartOutlined />,
      content: (
        <motion.div
          variants={containerVariants}
          initial="initial"
          animate="animate"
        >
          <motion.div variants={itemVariants}>
            <Title level={3}>What are you interested in?</Title>
            <Paragraph>
              Select topics that interest you to get personalized
              recommendations
            </Paragraph>

            <div className="interests-grid">
              {availableInterests.map((interest, index) => (
                <motion.div
                  key={interest}
                  variants={itemVariants}
                  transition={{ delay: index * 0.05 }}
                >
                  <Tag.CheckableTag
                    checked={selectedInterests.includes(interest)}
                    onChange={() => handleInterestToggle(interest)}
                    className={`interest-tag ${
                      selectedInterests.includes(interest) ? "selected" : ""
                    }`}
                  >
                    {interest}
                  </Tag.CheckableTag>
                </motion.div>
              ))}
            </div>

            <Form form={form} layout="vertical" style={{ marginTop: 24 }}>
              <motion.div variants={itemVariants}>
                <Form.Item name="bio" label="Tell us a bit about yourself">
                  <TextArea
                    placeholder="Write a short bio..."
                    rows={4}
                    maxLength={500}
                    showCount
                  />
                </Form.Item>
              </motion.div>
            </Form>
            <Progress percent={100} showInfo={false} strokeColor="#52c41a" />
          </motion.div>
        </motion.div>
      ),
    },
  ];

  return (
    <Modal
      open={visible}
      title={null}
      footer={null}
      width={600}
      centered
      closable={false}
      className="onboarding-modal"
    >
      <div className="onboarding-container">
        <Steps current={currentStep} className="onboarding-steps">
          {steps.map((step, index) => (
            <Steps.Step
              key={index}
              title={step.title}
              icon={step.icon}
              status={
                index < currentStep
                  ? "finish"
                  : index === currentStep
                  ? "process"
                  : "wait"
              }
            />
          ))}
        </Steps>

        <div className="step-content">
          <AnimatePresence mode="wait">
            <motion.div
              key={currentStep}
              variants={stepVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.3 }}
            >
              {steps[currentStep].content}
            </motion.div>
          </AnimatePresence>
        </div>

        <Divider />

        <div className="onboarding-actions">
          <Space>
            {currentStep > 0 && (
              <Button
                icon={<ArrowLeftOutlined />}
                onClick={handlePrev}
                size="large"
              >
                Previous
              </Button>
            )}

            <Button type="text" onClick={onSkip} disabled={loading}>
              Skip for now
            </Button>

            <Button
              type="primary"
              icon={
                currentStep === steps.length - 1 ? (
                  <CheckCircleOutlined />
                ) : (
                  <ArrowRightOutlined />
                )
              }
              onClick={handleNext}
              loading={loading}
              size="large"
            >
              {currentStep === steps.length - 1 ? "Complete Setup" : "Next"}
            </Button>
          </Space>
        </div>
      </div>
    </Modal>
  );
};

export default UserOnboarding;
