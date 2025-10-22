import React, { useState, useEffect } from "react";
import {
  Card,
  Button,
  Input,
  Select,
  DatePicker,
  Form,
  List,
  Tag,
  Modal,
  message,
  Tooltip,
  Space,
  Progress,
  Tabs,
  Badge,
  Avatar,
  Switch,
  Divider,
  Typography,
  Row,
  Col,
  Statistic,
  Alert,
} from "antd";
import {
  PlusOutlined,
  PlayCircleOutlined,
  PauseCircleOutlined,
  StopOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  ExclamationCircleOutlined,
  BulbOutlined,
  RobotOutlined,
  MailOutlined,
  TrophyOutlined,
  CalendarOutlined,
  FilterOutlined,
  SortAscendingOutlined,
} from "@ant-design/icons";
import dayjs from "dayjs";
import { taskService } from "../services/taskService";
import NaturalLanguageTaskCreator from "./Tasks/NaturalLanguageTaskCreator";
import TaskNotifications from "./Tasks/TaskNotifications/TaskNotifications";
import { MultiModalProcessor } from "./MultiModal";
import styles from "./TaskManagement.module.css";

const { Option } = Select;
const { TextArea } = Input;
const { Title, Text } = Typography;
const { TabPane } = Tabs;

interface Task {
  id: string;
  title: string;
  description?: string;
  status: "pending" | "in_progress" | "completed" | "cancelled";
  priority: "low" | "medium" | "high" | "urgent";
  due_date?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  tags: string[];
  time_tracking?: {
    total_time: number;
    sessions: Array<{
      start_time: string;
      end_time?: string;
      duration?: number;
    }>;
  };
  ai_generated: boolean;
  source: "user" | "ai_suggestion" | "recurring";
}

interface TaskSuggestion {
  title: string;
  description: string;
  priority: string;
  estimated_duration: number;
  tags: string[];
  reasoning: string;
}

const TaskManagement: React.FC = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("all");
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [aiSuggestions, setAiSuggestions] = useState<TaskSuggestion[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [taskForm] = Form.useForm();
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [timeTracking, setTimeTracking] = useState<Record<string, number>>({});
  const [filterStatus, setFilterStatus] = useState<string>("all");
  const [filterPriority, setFilterPriority] = useState<string>("all");
  const [sortBy, setSortBy] = useState<string>("created_at");

  useEffect(() => {
    loadTasks();
    loadActiveTask();

    // Update time tracking every second for active tasks
    const interval = setInterval(() => {
      updateTimeTracking();
    }, 1000);

    // Auto-refresh tasks every 30 seconds to catch AI-created tasks
    const refreshInterval = setInterval(() => {
      console.log("🔄 Auto-refreshing tasks to catch AI-created tasks...");
      loadTasks();
    }, 30000);

    // Refresh tasks when window gets focus (user comes back from other tab/component)
    const handleWindowFocus = () => {
      console.log("🔍 Window focused - refreshing tasks...");
      loadTasks();
    };

    window.addEventListener("focus", handleWindowFocus);

    return () => {
      clearInterval(interval);
      clearInterval(refreshInterval);
      window.removeEventListener("focus", handleWindowFocus);
    };
  }, []);

  // Utility function to normalize task data and ensure valid IDs
  const normalizeTask = (task: any) => {
    // Handle both id and _id fields, prioritizing id
    const taskId = task.id || task._id;
    if (!taskId) {
      console.error("Task missing ID field:", task);
      return null;
    }

    return {
      ...task,
      id: typeof taskId === "object" ? taskId.toString() : taskId,
    };
  };

  const loadTasks = async () => {
    try {
      setLoading(true);
      const tasksArray = await taskService.getTasks();
      console.log("Tasks API response:", tasksArray); // Debug log

      // Debug task IDs
      if (tasksArray && tasksArray.length > 0) {
        console.log("First task structure:", tasksArray[0]);
        console.log("First task ID:", tasksArray[0].id);
        console.log("First task ID type:", typeof tasksArray[0].id);
        console.log(
          "Task IDs:",
          tasksArray.map((t) => ({
            title: t.title,
            id: t.id,
            idType: typeof t.id,
          }))
        );
      }

      // Normalize tasks and filter out any without valid IDs
      const normalizedTasks = (Array.isArray(tasksArray) ? tasksArray : [])
        .map(normalizeTask)
        .filter((task) => task !== null);

      console.log(
        "Normalized tasks:",
        normalizedTasks.length,
        "out of",
        tasksArray?.length || 0
      );
      setTasks(normalizedTasks);
    } catch (error) {
      message.error("Failed to load tasks");
      console.error("Load tasks error:", error);
      setTasks([]); // Ensure tasks is always an array
    } finally {
      setLoading(false);
    }
  };

  const loadActiveTask = async () => {
    try {
      const activeTasks = await taskService.getActiveTasks();
      if (activeTasks && activeTasks.length > 0) {
        setActiveTaskId(activeTasks[0].id);
      }
    } catch (error) {
      console.error("Load active task error:", error);
    }
  };

  const updateTimeTracking = async () => {
    if (activeTaskId) {
      try {
        const task = tasks.find((t) => t.id === activeTaskId);
        if (task && task.time_tracking) {
          const activeSession = task.time_tracking.sessions.find(
            (s) => !s.end_time
          );
          if (activeSession) {
            const elapsed = Math.floor(
              (Date.now() - new Date(activeSession.start_time).getTime()) / 1000
            );
            setTimeTracking((prev) => ({
              ...prev,
              [activeTaskId]: (task.time_tracking?.total_time || 0) + elapsed,
            }));
          }
        }
      } catch (error) {
        console.error("Time tracking update error:", error);
      }
    }
  };

  const createTask = async (values: any) => {
    try {
      const taskData = {
        ...values,
        due_date: values.due_date
          ? dayjs(values.due_date).format("YYYY-MM-DD")
          : undefined,
        tags: values.tags || [],
      };

      await taskService.createTask(taskData);
      message.success("Task created successfully");
      setIsModalVisible(false);
      taskForm.resetFields();
      loadTasks();
    } catch (error) {
      message.error("Failed to create task");
      console.error("Create task error:", error);
    }
  };

  const updateTaskStatus = async (taskId: string, status: string) => {
    if (!taskId || taskId === "undefined") {
      message.error("Invalid task ID");
      console.error("Task ID is undefined or invalid:", taskId);
      return;
    }

    try {
      await taskService.updateTask(taskId, { status });
      message.success(
        `Task ${status === "completed" ? "completed" : "updated"}`
      );
      loadTasks();
    } catch (error) {
      message.error("Failed to update task");
      console.error("Update task error:", error);
    }
  };

  const deleteTask = async (taskId: string) => {
    console.log("Attempting to delete task with ID:", taskId);
    console.log("Task ID type:", typeof taskId);
    console.log("Task ID length:", taskId?.length);

    if (
      !taskId ||
      taskId === "undefined" ||
      taskId === "" ||
      taskId === "null"
    ) {
      message.error("Invalid task ID - cannot delete task");
      console.error("Task ID is undefined or invalid:", taskId);
      return;
    }

    // Validate ObjectId format (24 character hex string)
    if (!/^[0-9a-fA-F]{24}$/.test(taskId)) {
      message.error("Invalid task ID format - please refresh and try again");
      console.error("Task ID format is invalid:", taskId);
      return;
    }

    try {
      console.log("Calling taskService.deleteTask with ID:", taskId);
      const result = await taskService.deleteTask(taskId);
      console.log("Delete task result:", result);
      message.success("Task deleted successfully");
      loadTasks();
    } catch (error: any) {
      console.error("Delete task error:", error);

      if (error?.response?.status === 400) {
        message.error("Invalid task ID format");
      } else if (error?.response?.status === 404) {
        message.error("Task not found or already deleted");
      } else {
        message.error("Failed to delete task");
      }
    }
  };

  const generateAISuggestions = async () => {
    try {
      setLoading(true);
      console.log("Starting AI suggestions request...");

      const requestData = {
        user_context:
          "Looking for productivity improvements and better task organization",
        preferences: {
          focus_areas: ["productivity", "health", "learning"],
          time_availability: "1-2 hours daily",
          difficulty_level: "moderate",
        },
        num_suggestions: 5,
      };

      console.log("Request data:", requestData);
      const response = await taskService.getTaskSuggestions(requestData);
      console.log("AI suggestions response:", response);
      console.log("Suggestions array:", response.suggestions);
      console.log("Number of suggestions:", response.suggestions?.length);

      setAiSuggestions(response.suggestions);
      setShowSuggestions(true);
      message.success(
        `Generated ${response.suggestions?.length || 0} AI suggestions`
      );
    } catch (error: any) {
      console.error("AI suggestions error:", error);
      console.error("Error message:", error?.message);
      console.error("Error response:", error?.response);
      console.error("Error response data:", error?.response?.data);
      console.error("Error status:", error?.response?.status);

      if (error?.response?.status) {
        message.error(
          `Failed to generate AI suggestions (${error.response.status})`
        );
      } else {
        message.error("Failed to generate AI suggestions - Network error");
      }
    } finally {
      setLoading(false);
    }
  };

  const createTaskFromSuggestion = async (suggestion: TaskSuggestion) => {
    try {
      await taskService.createTaskFromSuggestion(suggestion);
      message.success("Task created from AI suggestion");
      setShowSuggestions(false);
      loadTasks();
    } catch (error) {
      message.error("Failed to create task from suggestion");
      console.error("Create from suggestion error:", error);
    }
  };

  const startTaskTracking = async (taskId: string) => {
    if (!taskId || taskId === "undefined") {
      message.error("Invalid task ID");
      console.error("Task ID is undefined or invalid:", taskId);
      return;
    }

    try {
      // Stop current active task if any
      if (activeTaskId && activeTaskId !== taskId) {
        await taskService.trackTask(activeTaskId, "stop");
      }

      await taskService.trackTask(taskId, "start");
      setActiveTaskId(taskId);
      message.success("Task tracking started");
      loadTasks();
    } catch (error) {
      message.error("Failed to start task tracking");
      console.error("Start tracking error:", error);
    }
  };

  const pauseTaskTracking = async (taskId: string) => {
    if (!taskId || taskId === "undefined") {
      message.error("Invalid task ID");
      console.error("Task ID is undefined or invalid:", taskId);
      return;
    }

    try {
      await taskService.trackTask(taskId, "pause");
      message.success("Task tracking paused");
      loadTasks();
    } catch (error) {
      message.error("Failed to pause task tracking");
      console.error("Pause tracking error:", error);
    }
  };

  const stopTaskTracking = async (taskId: string) => {
    if (!taskId || taskId === "undefined") {
      message.error("Invalid task ID");
      console.error("Task ID is undefined or invalid:", taskId);
      return;
    }

    try {
      await taskService.trackTask(taskId, "stop");
      setActiveTaskId(null);
      message.success("Task tracking stopped");
      loadTasks();
    } catch (error) {
      message.error("Failed to stop task tracking");
      console.error("Stop tracking error:", error);
    }
  };

  const formatTime = (seconds: number): string => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
      return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
      return `${minutes}m ${secs}s`;
    } else {
      return `${secs}s`;
    }
  };

  const getTaskStatusColor = (status: string): string => {
    switch (status) {
      case "pending":
        return "orange";
      case "in_progress":
        return "blue";
      case "completed":
        return "green";
      case "cancelled":
        return "red";
      default:
        return "default";
    }
  };

  const getPriorityColor = (priority: string): string => {
    switch (priority) {
      case "urgent":
        return "red";
      case "high":
        return "orange";
      case "medium":
        return "blue";
      case "low":
        return "green";
      default:
        return "default";
    }
  };

  const filteredTasks = (tasks || [])
    .filter((task) => {
      if (filterStatus !== "all" && task.status !== filterStatus) return false;
      if (filterPriority !== "all" && task.priority !== filterPriority)
        return false;
      return true;
    })
    .sort((a, b) => {
      switch (sortBy) {
        case "priority":
          const priorityOrder = { urgent: 4, high: 3, medium: 2, low: 1 };
          return (
            priorityOrder[b.priority as keyof typeof priorityOrder] -
            priorityOrder[a.priority as keyof typeof priorityOrder]
          );
        case "due_date":
          if (!a.due_date && !b.due_date) return 0;
          if (!a.due_date) return 1;
          if (!b.due_date) return -1;
          return (
            new Date(a.due_date).getTime() - new Date(b.due_date).getTime()
          );
        default:
          return (
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
          );
      }
    });

  const getTabTasks = (tab: string) => {
    switch (tab) {
      case "pending":
        return filteredTasks.filter((task) => task.status === "pending");
      case "in_progress":
        return filteredTasks.filter((task) => task.status === "in_progress");
      case "completed":
        return filteredTasks.filter((task) => task.status === "completed");
      case "overdue":
        return filteredTasks.filter(
          (task) =>
            task.due_date &&
            new Date(task.due_date) < new Date() &&
            task.status !== "completed"
        );
      default:
        return filteredTasks;
    }
  };

  const taskStats = {
    total: (tasks || []).length,
    pending: (tasks || []).filter((t) => t.status === "pending").length,
    in_progress: (tasks || []).filter((t) => t.status === "in_progress").length,
    completed: (tasks || []).filter((t) => t.status === "completed").length,
    overdue: (tasks || []).filter(
      (t) =>
        t.due_date &&
        new Date(t.due_date) < new Date() &&
        t.status !== "completed"
    ).length,
  };

  // Handler for MultiModalProcessor actions
  const handleMultiModalActions = (actions: any[]) => {
    actions.forEach((action) => {
      if (action.type === "task") {
        createTask({
          title: action.title,
          description: action.description,
          priority: action.priority || "medium",
          due_date: action.due_date,
          tags: action.tags || [],
        });
      }
    });
  };

  return (
    <div className={styles.container}>
      {/* Multi-Modal Document Processor */}
      <Card className={styles.multiModalCard}>
        <Title level={4} className={styles.multiModalTitle}>
          Multi-Modal Document Processor
        </Title>
        <MultiModalProcessor onActionsGenerated={handleMultiModalActions} />
      </Card>
      {/* Natural Language Task Creator */}
      <NaturalLanguageTaskCreator />

      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="Total Tasks"
              value={taskStats.total}
              prefix={<CalendarOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Pending"
              value={taskStats.pending}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="In Progress"
              value={taskStats.in_progress}
              prefix={<PlayCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Completed"
              value={taskStats.completed}
              prefix={<TrophyOutlined />}
              valueStyle={{ color: "#3f8600" }}
            />
          </Card>
        </Col>
      </Row>

      {taskStats.overdue > 0 && (
        <Alert
          message={`You have ${taskStats.overdue} overdue task${
            taskStats.overdue > 1 ? "s" : ""
          }`}
          type="warning"
          showIcon
          closable
          style={{ marginBottom: 16 }}
        />
      )}

      <Card
        title={
          <div className={styles.headerContainer}>
            <Title level={2} className={styles.headerTitle}>
              Task Management
            </Title>
            <Space>
              <Button
                type="dashed"
                icon={<BulbOutlined />}
                onClick={generateAISuggestions}
                loading={loading}
              >
                AI Suggestions
              </Button>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => setIsModalVisible(true)}
              >
                Add Task
              </Button>
            </Space>
          </div>
        }
      >
        <Space className={styles.filtersContainer}>
          <Space>
            <Text>Filters:</Text>
            <Select
              value={filterStatus}
              onChange={setFilterStatus}
              style={{ width: 120 }}
            >
              <Option value="all">All Status</Option>
              <Option value="pending">Pending</Option>
              <Option value="in_progress">In Progress</Option>
              <Option value="completed">Completed</Option>
            </Select>
            <Select
              value={filterPriority}
              onChange={setFilterPriority}
              style={{ width: 120 }}
            >
              <Option value="all">All Priority</Option>
              <Option value="urgent">Urgent</Option>
              <Option value="high">High</Option>
              <Option value="medium">Medium</Option>
              <Option value="low">Low</Option>
            </Select>
          </Space>
          <Space>
            <Text>Sort by:</Text>
            <Select value={sortBy} onChange={setSortBy} style={{ width: 120 }}>
              <Option value="created_at">Created</Option>
              <Option value="priority">Priority</Option>
              <Option value="due_date">Due Date</Option>
            </Select>
          </Space>
        </Space>

        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane
            tab={
              <Badge count={taskStats.total} showZero>
                <span>All Tasks</span>
              </Badge>
            }
            key="all"
          />
          <TabPane
            tab={
              <Badge count={taskStats.pending} showZero>
                <span>Pending</span>
              </Badge>
            }
            key="pending"
          />
          <TabPane
            tab={
              <Badge count={taskStats.in_progress} showZero>
                <span>In Progress</span>
              </Badge>
            }
            key="in_progress"
          />
          <TabPane
            tab={
              <Badge count={taskStats.completed} showZero>
                <span>Completed</span>
              </Badge>
            }
            key="completed"
          />
          <TabPane
            tab={
              <Badge count={taskStats.overdue} showZero>
                <span>Overdue</span>
              </Badge>
            }
            key="overdue"
          />
          <TabPane
            tab={
              <span>
                <MailOutlined /> SMS Notifications
              </span>
            }
            key="notifications"
          />
        </Tabs>

        {activeTab === "notifications" ? (
          <TaskNotifications />
        ) : (
          <List
            itemLayout="vertical"
            loading={loading}
            dataSource={getTabTasks(activeTab)}
            renderItem={(task) => (
              <List.Item
                key={task.id}
                actions={[
                  task.status !== "completed" && (
                    <Tooltip title="Mark as completed">
                      <Button
                        type="text"
                        icon={<CheckCircleOutlined />}
                        onClick={() => updateTaskStatus(task.id, "completed")}
                      />
                    </Tooltip>
                  ),
                  task.status !== "completed" && activeTaskId !== task.id && (
                    <Tooltip title="Start tracking">
                      <Button
                        type="text"
                        icon={<PlayCircleOutlined />}
                        onClick={() => startTaskTracking(task.id)}
                      />
                    </Tooltip>
                  ),
                  activeTaskId === task.id && (
                    <Tooltip title="Pause tracking">
                      <Button
                        type="text"
                        icon={<PauseCircleOutlined />}
                        onClick={() => pauseTaskTracking(task.id)}
                      />
                    </Tooltip>
                  ),
                  activeTaskId === task.id && (
                    <Tooltip title="Stop tracking">
                      <Button
                        type="text"
                        icon={<StopOutlined />}
                        onClick={() => stopTaskTracking(task.id)}
                      />
                    </Tooltip>
                  ),
                  <Button
                    type="text"
                    danger
                    onClick={() => {
                      Modal.confirm({
                        title: "Delete Task",
                        content: "Are you sure you want to delete this task?",
                        onOk: () => deleteTask(task.id),
                      });
                    }}
                  >
                    Delete
                  </Button>,
                ].filter(Boolean)}
              >
                <List.Item.Meta
                  avatar={
                    <Avatar
                      icon={
                        task.ai_generated ? (
                          <RobotOutlined />
                        ) : (
                          <CalendarOutlined />
                        )
                      }
                      style={{
                        backgroundColor: task.ai_generated
                          ? "#722ed1"
                          : "#1890ff",
                      }}
                    />
                  }
                  title={
                    <div
                      style={{ display: "flex", alignItems: "center", gap: 8 }}
                    >
                      <span>{task.title}</span>
                      {activeTaskId === task.id && (
                        <Badge status="processing" text="Active" />
                      )}
                      <Tag color={getTaskStatusColor(task.status)}>
                        {task.status.replace("_", " ")}
                      </Tag>
                      <Tag color={getPriorityColor(task.priority)}>
                        {task.priority}
                      </Tag>
                      {task.ai_generated && (
                        <Tag color="purple">AI Generated</Tag>
                      )}
                    </div>
                  }
                  description={
                    <div>
                      {task.description && (
                        <Text type="secondary">{task.description}</Text>
                      )}
                      <div className={styles.taskMeta}>
                        {task.due_date && (
                          <Text
                            type={
                              new Date(task.due_date) < new Date()
                                ? "danger"
                                : "secondary"
                            }
                          >
                            Due: {dayjs(task.due_date).format("MMM D, YYYY")}
                          </Text>
                        )}
                        {task.time_tracking && (
                          <div className={styles.taskTime}>
                            <ClockCircleOutlined /> Time spent:{" "}
                            <Text strong>
                              {formatTime(
                                activeTaskId === task.id &&
                                  timeTracking[task.id]
                                  ? timeTracking[task.id]
                                  : task.time_tracking.total_time || 0
                              )}
                            </Text>
                          </div>
                        )}
                        {task.tags && task.tags.length > 0 && (
                          <div className={styles.taskActions}>
                            {task.tags.map((tag) => (
                              <Tag key={tag} size="small">
                                {tag}
                              </Tag>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  }
                />
              </List.Item>
            )}
          />
        )}
      </Card>

      {/* Create Task Modal */}
      <Modal
        title="Create New Task"
        visible={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false);
          taskForm.resetFields();
        }}
        footer={null}
        width={600}
      >
        <Form form={taskForm} layout="vertical" onFinish={createTask}>
          <Form.Item
            name="title"
            label="Task Title"
            rules={[{ required: true, message: "Please enter task title" }]}
          >
            <Input placeholder="Enter task title" />
          </Form.Item>

          <Form.Item name="description" label="Description">
            <TextArea
              rows={3}
              placeholder="Enter task description (optional)"
            />
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="priority"
                label="Priority"
                rules={[{ required: true, message: "Please select priority" }]}
              >
                <Select placeholder="Select priority">
                  <Option value="low">Low</Option>
                  <Option value="medium">Medium</Option>
                  <Option value="high">High</Option>
                  <Option value="urgent">Urgent</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="due_date" label="Due Date">
                <DatePicker style={{ width: "100%" }} />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="tags" label="Tags">
            <Select
              mode="tags"
              placeholder="Add tags (optional)"
              style={{ width: "100%" }}
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit">
                Create Task
              </Button>
              <Button
                onClick={() => {
                  setIsModalVisible(false);
                  taskForm.resetFields();
                }}
              >
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      {/* AI Suggestions Modal */}
      <Modal
        title={
          <div className={styles.aiSuggestionsHeader}>
            <RobotOutlined style={{ color: "#722ed1" }} />
            <span>AI Task Suggestions</span>
          </div>
        }
        visible={showSuggestions}
        onCancel={() => setShowSuggestions(false)}
        footer={null}
        width={800}
      >
        <List
          dataSource={aiSuggestions}
          renderItem={(suggestion, index) => (
            <List.Item
              actions={[
                <Button
                  type="primary"
                  onClick={() => createTaskFromSuggestion(suggestion)}
                >
                  Create Task
                </Button>,
              ]}
            >
              <List.Item.Meta
                avatar={
                  <Avatar
                    icon={<BulbOutlined />}
                    style={{ backgroundColor: "#722ed1" }}
                  />
                }
                title={suggestion.title}
                description={
                  <div>
                    <Text>{suggestion.description}</Text>
                    <div className={styles.suggestionMeta}>
                      <Tag color={getPriorityColor(suggestion.priority)}>
                        {suggestion.priority}
                      </Tag>
                      <Tag>~{suggestion.estimated_duration}min</Tag>
                      {suggestion.tags.map((tag) => (
                        <Tag key={tag} size="small">
                          {tag}
                        </Tag>
                      ))}
                    </div>
                    {suggestion.reasoning && (
                      <div className={styles.suggestionReasoning}>
                        <Text type="secondary" italic>
                          💡 {suggestion.reasoning}
                        </Text>
                      </div>
                    )}
                  </div>
                }
              />
            </List.Item>
          )}
        />
      </Modal>
    </div>
  );
};

export default TaskManagement;
