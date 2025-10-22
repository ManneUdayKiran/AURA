import React, { useState, useEffect } from "react";
import {
  Calendar,
  Badge,
  Card,
  Typography,
  Row,
  Col,
  Button,
  Modal,
  Form,
  Input,
  Select,
  DatePicker,
  message,
} from "antd";
import {
  CalendarOutlined,
  ClockCircleOutlined,
  PlusOutlined,
  UserOutlined,
} from "@ant-design/icons";
import {
  calendarService,
  CalendarEvent,
  EventCreate,
} from "../../services/calendarService";
import dayjs, { Dayjs } from "dayjs";
import "./CalendarView.css";

const { Title, Text } = Typography;
const { Option } = Select;

interface CalendarViewProps {
  className?: string;
}

const CalendarView: React.FC<CalendarViewProps> = ({ className }) => {
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedDate, setSelectedDate] = useState<Dayjs | null>(null);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();
  const [currentMonth, setCurrentMonth] = useState(dayjs());

  // Load events for the current month
  const loadEvents = async (date: Dayjs) => {
    setLoading(true);
    try {
      const startDate = date.startOf("month").toISOString();
      const endDate = date.endOf("month").toISOString();
      const { events: monthEvents } = await calendarService.getEvents(
        startDate,
        endDate
      );
      setEvents(monthEvents);
    } catch (error) {
      console.error("Error loading events:", error);
      message.error("Failed to load calendar events");
    } finally {
      setLoading(false);
    }
  };

  // Load events when component mounts or month changes
  useEffect(() => {
    loadEvents(currentMonth);
  }, [currentMonth]);

  // Get events for a specific date
  const getEventsForDate = (date: Dayjs): CalendarEvent[] => {
    const dateStr = date.format("YYYY-MM-DD");
    return events.filter((event) => {
      const eventDate = dayjs(event.start_date).format("YYYY-MM-DD");
      return eventDate === dateStr;
    });
  };

  // Custom cell render function for calendar
  const dateCellRender = (date: Dayjs) => {
    const dayEvents = getEventsForDate(date);

    return (
      <div className="calendar-cell">
        {dayEvents.map((event, index) => {
          const eventTypeColors: Record<string, string> = {
            birthday: "#ff4d4f",
            meeting: "#1890ff",
            appointment: "#52c41a",
            reminder: "#faad14",
            event: "#722ed1",
          };

          const color = eventTypeColors[event.event_type] || "#d9d9d9";

          return (
            <Badge
              key={event.id}
              color={color}
              text={
                <span className="event-text" title={event.title}>
                  {event.title.length > 15
                    ? `${event.title.substring(0, 15)}...`
                    : event.title}
                </span>
              }
              className="event-badge"
            />
          );
        })}
      </div>
    );
  };

  // Handle date selection
  const onDateSelect = (date: Dayjs) => {
    setSelectedDate(date);
    const dayEvents = getEventsForDate(date);

    if (dayEvents.length > 0) {
      // Show events for selected date
      Modal.info({
        title: `Events for ${date.format("MMMM D, YYYY")}`,
        content: (
          <div>
            {dayEvents.map((event) => (
              <Card key={event.id} size="small" className="event-detail-card">
                <div className="event-modal-content">
                  <CalendarOutlined style={{ color: "#1890ff" }} />
                  <div>
                    <Text strong>{event.title}</Text>
                    <br />
                    <Text type="secondary">
                      <ClockCircleOutlined />{" "}
                      {calendarService.formatEventTime(event.start_date)}
                    </Text>
                    <br />
                    <Text type="secondary">Type: {event.event_type}</Text>
                    {event.description && (
                      <>
                        <br />
                        <Text>{event.description}</Text>
                      </>
                    )}
                  </div>
                </div>
              </Card>
            ))}
          </div>
        ),
        width: 500,
      });
    }
  };

  // Handle month change
  const onPanelChange = (date: Dayjs) => {
    setCurrentMonth(date);
  };

  // Show create event modal
  const showCreateModal = () => {
    setIsModalVisible(true);
    form.resetFields();
    if (selectedDate) {
      form.setFieldsValue({
        start_date: selectedDate,
      });
    }
  };

  // Handle create event
  const handleCreateEvent = async (values: any) => {
    try {
      const eventData: EventCreate = {
        title: values.title,
        description: values.description,
        start_date: values.start_date.toISOString(),
        event_type: values.event_type || "event",
        priority: values.priority || "medium",
        is_all_day: values.is_all_day || false,
        location: values.location,
        reminder_minutes: values.reminder_minutes,
      };

      await calendarService.createEvent(eventData);
      message.success("Event created successfully!");
      setIsModalVisible(false);
      form.resetFields();

      // Reload events
      await loadEvents(currentMonth);
    } catch (error) {
      console.error("Error creating event:", error);
      message.error("Failed to create event");
    }
  };

  // Cancel create modal
  const handleCancel = () => {
    setIsModalVisible(false);
    form.resetFields();
  };

  return (
    <div className={`calendar-view ${className || ""}`}>
      <Card>
        <div className="calendar-header">
          <Title level={3} className="calendar-title">
            <CalendarOutlined /> Calendar
          </Title>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={showCreateModal}
          >
            Create Event
          </Button>
        </div>

        <Calendar
          dateCellRender={dateCellRender}
          onSelect={onDateSelect}
          onPanelChange={onPanelChange}
          value={currentMonth}
        />

        {/* Event Statistics */}
        <Row gutter={16} className="calendar-stats">
          <Col span={6}>
            <Card size="small" className="stat-card">
              <Text strong>Total Events</Text>
              <div className="stat-number total">{events.length}</div>
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small" className="stat-card">
              <Text strong>Birthdays</Text>
              <div className="stat-number birthdays">
                {events.filter((e) => e.event_type === "birthday").length}
              </div>
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small" className="stat-card">
              <Text strong>Meetings</Text>
              <div className="stat-number meetings">
                {events.filter((e) => e.event_type === "meeting").length}
              </div>
            </Card>
          </Col>
          <Col span={6}>
            <Card size="small" className="stat-card">
              <Text strong>Reminders</Text>
              <div className="stat-number reminders">
                {events.filter((e) => e.event_type === "reminder").length}
              </div>
            </Card>
          </Col>
        </Row>
      </Card>

      {/* Create Event Modal */}
      <Modal
        title="Create New Event"
        open={isModalVisible}
        onOk={form.submit}
        onCancel={handleCancel}
        width={600}
      >
        <Form form={form} layout="vertical" onFinish={handleCreateEvent}>
          <Form.Item
            name="title"
            label="Event Title"
            rules={[{ required: true, message: "Please enter event title" }]}
          >
            <Input placeholder="Enter event title" />
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="start_date"
                label="Date & Time"
                rules={[
                  { required: true, message: "Please select date and time" },
                ]}
              >
                <DatePicker
                  showTime
                  className="full-width-picker"
                  placeholder="Select date and time"
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="event_type" label="Event Type">
                <Select placeholder="Select event type">
                  <Option value="event">General Event</Option>
                  <Option value="meeting">Meeting</Option>
                  <Option value="appointment">Appointment</Option>
                  <Option value="reminder">Reminder</Option>
                  <Option value="birthday">Birthday</Option>
                  <Option value="deadline">Deadline</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="priority" label="Priority">
                <Select placeholder="Select priority">
                  <Option value="low">Low</Option>
                  <Option value="medium">Medium</Option>
                  <Option value="high">High</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="reminder_minutes"
                label="Reminder (minutes before)"
              >
                <Select placeholder="Select reminder time">
                  <Option value={5}>5 minutes</Option>
                  <Option value={15}>15 minutes</Option>
                  <Option value={30}>30 minutes</Option>
                  <Option value={60}>1 hour</Option>
                  <Option value={1440}>1 day</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="location" label="Location">
            <Input placeholder="Enter location (optional)" />
          </Form.Item>

          <Form.Item name="description" label="Description">
            <Input.TextArea
              rows={3}
              placeholder="Enter event description (optional)"
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default CalendarView;
