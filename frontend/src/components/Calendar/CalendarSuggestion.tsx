import React, { useState, useEffect } from "react";
import { Card, Tag, Button, Typography, Space, Tooltip } from "antd";
import {
  CalendarOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
} from "@ant-design/icons";
import intelligentChatService from "../../services/intelligentChatService";
import { calendarService } from "../../services/calendarService";
import "./CalendarSuggestion.css";

const { Text } = Typography;

interface CalendarSuggestionProps {
  message: string;
  onEventCreated?: (eventId: string) => void;
  className?: string;
}

const CalendarSuggestion: React.FC<CalendarSuggestionProps> = ({
  message,
  onEventCreated,
  className,
}) => {
  const [isCalendarRequest, setIsCalendarRequest] = useState(false);
  const [extractionPreview, setExtractionPreview] = useState<any>(null);
  const [creating, setCreating] = useState(false);
  const [created, setCreated] = useState(false);

  // Check if message is calendar request on mount and message change
  useEffect(() => {
    const checkCalendarRequest = async () => {
      const isRequest = intelligentChatService.isLikelyCalendarRequest(message);
      setIsCalendarRequest(isRequest);

      if (isRequest) {
        const preview = intelligentChatService.previewEventExtraction(message);
        setExtractionPreview(preview);
      }
    };

    checkCalendarRequest();
    setCreated(false); // Reset created state when message changes
  }, [message]);

  // Create calendar event
  const createEvent = async () => {
    if (!extractionPreview) return;

    setCreating(true);
    try {
      const result = await calendarService.createSmartEvent({
        text: message,
        conversation_id: `chat-${Date.now()}`,
      });

      if (result.event) {
        setCreated(true);
        onEventCreated?.(result.event.id);
      }
    } catch (error) {
      console.error("Error creating calendar event:", error);
    } finally {
      setCreating(false);
    }
  };

  // Don't render if not a calendar request or already created
  if (!isCalendarRequest || created) {
    return null;
  }

  return (
    <Card size="small" className={`calendar-suggestion ${className || ""}`}>
      <Space
        direction="vertical"
        size="small"
        className="calendar-suggestion-full-width"
      >
        <div className="calendar-suggestion-header">
          <Space>
            <CalendarOutlined style={{ color: "#1890ff" }} />
            <Text strong style={{ color: "#1890ff" }}>
              Calendar Event Detected
            </Text>
          </Space>
          {created ? (
            <Tag color="success" icon={<CheckCircleOutlined />}>
              Created
            </Tag>
          ) : (
            <Button
              type="primary"
              size="small"
              loading={creating}
              onClick={createEvent}
              icon={<CalendarOutlined />}
            >
              Create Event
            </Button>
          )}
        </div>

        {extractionPreview && (
          <div className="calendar-suggestion-details">
            {extractionPreview.title && (
              <div>
                📅 <strong>Event:</strong> {extractionPreview.title}
              </div>
            )}
            {extractionPreview.start_date && (
              <div>
                🗓️ <strong>Date:</strong> {extractionPreview.start_date}
              </div>
            )}
            {extractionPreview.event_type && (
              <div>
                🏷️ <strong>Type:</strong> {extractionPreview.event_type}
              </div>
            )}
            {extractionPreview.person_name && (
              <div>
                👤 <strong>For:</strong> {extractionPreview.person_name}
              </div>
            )}

            {extractionPreview.confidence_score && (
              <Tooltip
                title={`AI Confidence: ${(
                  extractionPreview.confidence_score * 100
                ).toFixed(1)}%`}
              >
                <div className="calendar-suggestion-confidence">
                  <ClockCircleOutlined className="confidence-icon" />
                  <Text type="secondary" className="confidence-text">
                    Confidence:{" "}
                    {(extractionPreview.confidence_score * 100).toFixed(1)}%
                  </Text>
                </div>
              </Tooltip>
            )}
          </div>
        )}

        {/* Suggestions */}
        {intelligentChatService.generateCalendarSuggestions(message).length >
          0 && (
          <div className="calendar-suggestion-tips">
            {intelligentChatService
              .generateCalendarSuggestions(message)
              .map((suggestion, index) => (
                <div key={index}>{suggestion}</div>
              ))}
          </div>
        )}
      </Space>
    </Card>
  );
};

export default CalendarSuggestion;
