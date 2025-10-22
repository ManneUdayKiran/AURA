import React, { useState, useEffect } from "react";
import {
  Card,
  Calendar,
  Badge,
  Modal,
  Button,
  List,
  Switch,
  message,
  Tooltip,
  Space,
  Tag,
  Divider,
  Typography,
  Row,
  Col,
  Statistic,
  Timeline,
} from "antd";
import {
  CalendarOutlined,
  ClockCircleOutlined,
  SyncOutlined,
  SettingOutlined,
  PlusOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
} from "@ant-design/icons";
import { Moment } from "moment";
import dayjs from "dayjs";
import { taskService, Task } from "../../services/taskService";
import {
  calendarService,
  CalendarEvent as CalEvent,
} from "../../services/calendarService";
import styles from "./TaskCalendar.module.css";

const { Title, Text } = Typography;

interface CalendarEvent {
  id: string;
  title: string;
  description: string;
  start_time: string;
  end_time: string;
  type: "task" | "meeting" | "deadline" | "time_block";
  priority?: string;
  status?: string;
}

interface TimeBlock {
  id: string;
  task_id: string;
  task_title: string;
  start_time: string;
  end_time: string;
  duration: number;
  confidence: number;
}

const TaskCalendar: React.FC = () => {
  const [selectedDate, setSelectedDate] = useState<dayjs.Dayjs>(dayjs());
  const [tasks, setTasks] = useState<Task[]>([]);
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [calendarEvents, setCalendarEvents] = useState<CalEvent[]>([]);
  const [timeBlocks, setTimeBlocks] = useState<TimeBlock[]>([]);
  const [loading, setLoading] = useState(false);
  const [syncEnabled, setSyncEnabled] = useState(true);
  const [showTimeBlocks, setShowTimeBlocks] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedDateEvents, setSelectedDateEvents] = useState<CalendarEvent[]>(
    []
  );

  useEffect(() => {
    loadCalendarData();
  }, []);

  useEffect(() => {
    if (showTimeBlocks) {
      generateTimeBlocks(selectedDate);
    }
  }, [selectedDate, tasks, showTimeBlocks]);

  const loadCalendarData = async () => {
    setLoading(true);
    try {
      // Load tasks
      const tasksData = await taskService.getTasks();
      setTasks(tasksData);

      // Load calendar events (birthdays, meetings, etc.)
      const calendarData = await calendarService.getEvents();
      setCalendarEvents(calendarData.events);

      // Convert tasks to calendar events
      const taskEvents = convertTasksToEvents(tasksData);

      // Convert calendar events to the format expected by the calendar
      const calEvents = convertCalendarEventsToEvents(calendarData.events);

      // Combine both types of events
      setEvents([...taskEvents, ...calEvents]);
    } catch (error) {
      console.error("Error loading calendar data:", error);
      message.error("Failed to load calendar data");
    } finally {
      setLoading(false);
    }
  };

  const convertTasksToEvents = (tasks: Task[]): CalendarEvent[] => {
    return tasks
      .filter((task) => task.due_date && task.status !== "completed")
      .map((task) => ({
        id: task.id,
        title: task.title,
        description: task.description || "",
        start_time: task.due_date!,
        end_time: task.due_date!,
        type: task.priority === "urgent" ? "deadline" : "task",
        priority: task.priority,
        status: task.status,
      }));
  };

  const convertCalendarEventsToEvents = (
    calEvents: CalEvent[]
  ): CalendarEvent[] => {
    return calEvents.map((calEvent) => ({
      id: calEvent.id,
      title: calEvent.title,
      description: calEvent.description || "",
      start_time: calEvent.start_date,
      end_time: calEvent.end_date || calEvent.start_date,
      type: (calEvent.event_type as any) || "meeting",
      priority: calEvent.priority || "medium",
      status: "active",
    }));
  };

  const generateTimeBlocks = async (date: dayjs.Dayjs) => {
    try {
      setLoading(true);

      // Get pending and in-progress tasks
      const pendingTasks = tasks.filter(
        (task) => task.status === "pending" || task.status === "in_progress"
      );

      if (pendingTasks.length === 0) {
        setTimeBlocks([]);
        return;
      }

      // Simple time blocking algorithm
      const blocks: TimeBlock[] = [];
      let currentTime = date.clone().hour(9).minute(0).second(0);
      const endOfDay = date.clone().hour(18).minute(0).second(0);

      // Sort tasks by priority and due date
      const sortedTasks = [...pendingTasks].sort((a, b) => {
        const priorityOrder = { urgent: 4, high: 3, medium: 2, low: 1 };
        const aPriority =
          priorityOrder[a.priority as keyof typeof priorityOrder] || 2;
        const bPriority =
          priorityOrder[b.priority as keyof typeof priorityOrder] || 2;

        if (aPriority !== bPriority) {
          return bPriority - aPriority; // Higher priority first
        }

        // If same priority, sort by due date
        if (a.due_date && b.due_date) {
          return (
            new Date(a.due_date).getTime() - new Date(b.due_date).getTime()
          );
        }

        return 0;
      });

      for (const task of sortedTasks.slice(0, 6)) {
        // Limit to 6 tasks per day
        if (currentTime.isAfter(endOfDay)) break;

        const duration = 90; // Default 1.5 hours per task
        const blockEnd = currentTime.clone().add(duration, "minutes");

        if (blockEnd.isAfter(endOfDay)) {
          // Adjust to fit within working hours
          const remainingMinutes = endOfDay.diff(currentTime, "minutes");
          if (remainingMinutes < 30) break; // Skip if less than 30 minutes

          blocks.push({
            id: `block_${task.id}_${currentTime.format("HHmm")}`,
            task_id: task.id,
            task_title: task.title,
            start_time: currentTime.toISOString(),
            end_time: endOfDay.toISOString(),
            duration: remainingMinutes,
            confidence: 0.7,
          });
          break;
        } else {
          blocks.push({
            id: `block_${task.id}_${currentTime.format("HHmm")}`,
            task_id: task.id,
            task_title: task.title,
            start_time: currentTime.toISOString(),
            end_time: blockEnd.toISOString(),
            duration: duration,
            confidence: 0.85,
          });

          // Add 15-minute break
          currentTime = blockEnd.add(15, "minutes");
        }
      }

      setTimeBlocks(blocks);
    } catch (error) {
      console.error("Error generating time blocks:", error);
    } finally {
      setLoading(false);
    }
  };

  const dateCellRender = (value: dayjs.Dayjs) => {
    const dateStr = value.format("YYYY-MM-DD");

    // Get all events (tasks + calendar events) for this date
    const dayEvents = events.filter((event) => {
      const eventDate = dayjs(event.start_time).format("YYYY-MM-DD");
      return eventDate === dateStr;
    });

    // Get time blocks for this date
    const dayBlocks = timeBlocks.filter((block) => {
      const blockDate = dayjs(block.start_time).format("YYYY-MM-DD");
      return blockDate === dateStr;
    });

    return (
      <div className={styles.calendarCell}>
        {dayEvents.map((event) => (
          <Badge
            key={event.id}
            status={getEventBadgeStatus(event)}
            text={
              <span className={styles.eventText}>
                {event.title.length > 15
                  ? `${event.title.substring(0, 15)}...`
                  : event.title}
              </span>
            }
          />
        ))}

        {showTimeBlocks && dayBlocks.length > 0 && (
          <Badge
            count={dayBlocks.length}
            style={{ backgroundColor: "#52c41a" }}
            title={`${dayBlocks.length} time blocks scheduled`}
          />
        )}
      </div>
    );
  };

  const getEventBadgeStatus = (event: CalendarEvent) => {
    if (event.type === "birthday") {
      return "success"; // Green for birthdays
    } else if (event.type === "deadline" || event.priority === "urgent") {
      return "error";
    } else if (event.priority === "high") {
      return "warning";
    } else if (event.status === "in_progress") {
      return "processing";
    } else {
      return "default";
    }
  };

  const onDateSelect = (value: dayjs.Dayjs) => {
    setSelectedDate(value);

    // Get events for selected date
    const dateStr = value.format("YYYY-MM-DD");
    const dayEvents = events.filter((event) => {
      const eventDate = dayjs(event.start_time).format("YYYY-MM-DD");
      return eventDate === dateStr;
    });

    setSelectedDateEvents(dayEvents);
    setModalVisible(true);
  };

  const syncCalendar = async () => {
    setLoading(true);
    try {
      await loadCalendarData();
      message.success("Calendar synced successfully!");
    } catch (error) {
      message.error("Failed to sync calendar");
    } finally {
      setLoading(false);
    }
  };

  const createTimeBlockTask = async (block: TimeBlock) => {
    try {
      // This would integrate with your task creation logic
      message.success(`Time block created for: ${block.task_title}`);
    } catch (error) {
      message.error("Failed to create time block");
    }
  };

  const getUpcomingEvents = () => {
    const today = dayjs();
    return events
      .filter((event) => dayjs(event.start_time).isAfter(today))
      .sort(
        (a, b) => dayjs(a.start_time).valueOf() - dayjs(b.start_time).valueOf()
      )
      .slice(0, 5);
  };

  const getTodaySchedule = () => {
    const today = selectedDate.format("YYYY-MM-DD");
    const todayBlocks = timeBlocks
      .filter((block) => dayjs(block.start_time).format("YYYY-MM-DD") === today)
      .sort(
        (a, b) => dayjs(a.start_time).valueOf() - dayjs(b.start_time).valueOf()
      );

    return todayBlocks;
  };

  const formatTime = (dateString: string) => {
    return dayjs(dateString).format("HH:mm");
  };

  const formatDuration = (minutes: number) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    if (hours > 0) {
      return `${hours}h ${mins}m`;
    }
    return `${mins}m`;
  };

  return (
    <div className={styles.calendarContainer}>
      <Row gutter={24}>
        {/* Main Calendar */}
        <Col xs={24} lg={16}>
          <Card
            title={
              <div className={styles.calendarHeader}>
                <div>
                  <CalendarOutlined className={styles.headerIcon} />
                  Task Calendar
                </div>
                <Space>
                  <Tooltip title="Sync calendar">
                    <Button
                      icon={<SyncOutlined />}
                      onClick={syncCalendar}
                      loading={loading}
                      size="small"
                    />
                  </Tooltip>
                  <Tooltip title="Calendar settings">
                    <Button icon={<SettingOutlined />} size="small" />
                  </Tooltip>
                </Space>
              </div>
            }
            extra={
              <Space>
                <Text>Time Blocks:</Text>
                <Switch
                  checked={showTimeBlocks}
                  onChange={setShowTimeBlocks}
                  size="small"
                />
              </Space>
            }
          >
            <Calendar
              value={selectedDate}
              onSelect={onDateSelect}
              dateCellRender={dateCellRender}
              className={styles.taskCalendar}
            />
          </Card>
        </Col>

        {/* Sidebar */}
        <Col xs={24} lg={8}>
          <Space direction="vertical" size="large" style={{ width: "100%" }}>
            {/* Today's Schedule */}
            <Card
              title="Today's Schedule"
              size="small"
              extra={<Tag color="blue">{selectedDate.format("MMM DD")}</Tag>}
            >
              {getTodaySchedule().length > 0 ? (
                <Timeline size="small">
                  {getTodaySchedule().map((block) => (
                    <Timeline.Item
                      key={block.id}
                      dot={<ClockCircleOutlined style={{ fontSize: "12px" }} />}
                      color="blue"
                    >
                      <div className={styles.scheduleItem}>
                        <div className={styles.scheduleTime}>
                          {formatTime(block.start_time)} -{" "}
                          {formatTime(block.end_time)}
                        </div>
                        <div className={styles.scheduleTitle}>
                          {block.task_title}
                        </div>
                        <div className={styles.scheduleMeta}>
                          <Tag size="small" color="green">
                            {formatDuration(block.duration)}
                          </Tag>
                          <Tag size="small" color="orange">
                            {Math.round(block.confidence * 100)}% confidence
                          </Tag>
                        </div>
                      </div>
                    </Timeline.Item>
                  ))}
                </Timeline>
              ) : (
                <Text type="secondary">No time blocks scheduled for today</Text>
              )}

              {showTimeBlocks && getTodaySchedule().length > 0 && (
                <Button
                  type="dashed"
                  icon={<PlusOutlined />}
                  onClick={() => generateTimeBlocks(selectedDate)}
                  size="small"
                  style={{ marginTop: 12, width: "100%" }}
                >
                  Regenerate Schedule
                </Button>
              )}
            </Card>

            {/* Calendar Stats */}
            <Card title="Calendar Overview" size="small">
              <Row gutter={16}>
                <Col span={12}>
                  <Statistic
                    title="This Week"
                    value={
                      events.filter((e) => {
                        const eventWeek = dayjs(e.start_time).isoWeek();
                        const currentWeek = dayjs().isoWeek();
                        return eventWeek === currentWeek;
                      }).length
                    }
                    prefix={<CalendarOutlined />}
                    suffix="events"
                  />
                </Col>
                <Col span={12}>
                  <Statistic
                    title="Birthdays"
                    value={events.filter((e) => e.type === "birthday").length}
                    prefix={<CheckCircleOutlined />}
                    suffix="this month"
                    valueStyle={{ color: "#52c41a" }}
                  />
                </Col>
              </Row>
            </Card>

            {/* Upcoming Events */}
            <Card
              title="Upcoming Events"
              size="small"
              extra={
                <Button
                  type="text"
                  size="small"
                  onClick={() => setModalVisible(true)}
                >
                  View All
                </Button>
              }
            >
              <List
                size="small"
                dataSource={getUpcomingEvents()}
                renderItem={(event) => (
                  <List.Item className={styles.upcomingItem}>
                    <List.Item.Meta
                      avatar={
                        <Badge
                          status={getEventBadgeStatus(event)}
                          style={{ marginTop: 4 }}
                        />
                      }
                      title={
                        <div className={styles.eventTitle}>
                          {event.title}
                          <Tag
                            color={
                              event.type === "birthday"
                                ? "green"
                                : getEventBadgeStatus(event) === "error"
                                ? "red"
                                : "blue"
                            }
                          >
                            {event.type === "birthday"
                              ? "Birthday"
                              : event.priority}
                          </Tag>
                        </div>
                      }
                      description={
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          {dayjs(event.start_time).format("MMM DD, HH:mm")}
                        </Text>
                      }
                    />
                  </List.Item>
                )}
              />
            </Card>
          </Space>
        </Col>
      </Row>

      {/* Date Details Modal */}
      <Modal
        title={`Tasks for ${selectedDate.format("MMMM DD, YYYY")}`}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        width={600}
      >
        <div>
          {selectedDateEvents.length > 0 ? (
            <List
              dataSource={selectedDateEvents}
              renderItem={(event) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={<Badge status={getEventBadgeStatus(event)} />}
                    title={event.title}
                    description={
                      <div>
                        <div>{event.description}</div>
                        <div className={styles.eventMeta}>
                          <Tag color="blue">
                            {dayjs(event.start_time).format("HH:mm")}
                          </Tag>
                          <Tag color="orange">{event.priority}</Tag>
                          <Tag color="green">{event.status}</Tag>
                        </div>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          ) : (
            <div className={styles.modalEmpty}>
              <CalendarOutlined className={styles.modalEmptyIcon} />
              <div className={styles.modalEmptyText}>
                <Text type="secondary">No tasks scheduled for this date</Text>
              </div>
            </div>
          )}

          {/* Time blocks for selected date */}
          {showTimeBlocks && getTodaySchedule().length > 0 && (
            <>
              <Divider>Suggested Time Blocks</Divider>
              <Timeline>
                {getTodaySchedule().map((block) => (
                  <Timeline.Item key={block.id}>
                    <div>
                      <strong>
                        {formatTime(block.start_time)} -{" "}
                        {formatTime(block.end_time)}
                      </strong>
                      <br />
                      {block.task_title} ({formatDuration(block.duration)})
                    </div>
                  </Timeline.Item>
                ))}
              </Timeline>
            </>
          )}
        </div>
      </Modal>
    </div>
  );
};

export default TaskCalendar;
