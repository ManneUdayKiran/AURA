import React, { useState } from "react";
import { Card, Input, Button, Typography, Space, Alert, Spin } from "antd";
import { SendOutlined, CalendarOutlined } from "@ant-design/icons";
import intelligentChatService from "../../services/intelligentChatService";
import { calendarService } from "../../services/calendarService";
import "./CalendarTestPage.css";

const { Title, Text } = Typography;

const CalendarTestPage: React.FC = () => {
  const [message, setMessage] = useState("birthday reminder on 8 October 2025");
  const [response, setResponse] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [extractionResult, setExtractionResult] = useState<any>(null);

  const testMessage = async () => {
    if (!message.trim()) return;

    setLoading(true);
    setResponse("");
    setExtractionResult(null);

    try {
      // First, test extraction
      const extraction = await intelligentChatService.extractEventInfo(message);
      setExtractionResult(extraction);

      // Then send to intelligent chat
      const chatResponse = await intelligentChatService.sendIntelligentMessage({
        message,
        conversation_id: `test-calendar-${Date.now()}`,
      });

      setResponse(chatResponse.message);
    } catch (error) {
      console.error("Error testing message:", error);
      setResponse("Error: Failed to process message");
    } finally {
      setLoading(false);
    }
  };

  const testExtractionOnly = async () => {
    if (!message.trim()) return;

    setLoading(true);
    try {
      const extraction = await intelligentChatService.extractEventInfo(message);
      setExtractionResult(extraction);
    } catch (error) {
      console.error("Error extracting info:", error);
      setExtractionResult({ error: "Failed to extract information" });
    } finally {
      setLoading(false);
    }
  };

  const previewExtraction = () => {
    const preview = intelligentChatService.previewEventExtraction(message);
    setExtractionResult({ ...preview, isPreview: true });
  };

  const sampleMessages = [
    "birthday reminder on 8 October 2025",
    "remind me about John's birthday on December 15th",
    "schedule a meeting with the team tomorrow at 2 PM",
    "appointment with doctor on Friday",
    "remind me to call mom next week",
  ];

  return (
    <div className="calendar-test-page">
      <Title level={2}>
        <CalendarOutlined /> Calendar AI Test
      </Title>

      <Card title="Test Calendar Event Creation" className="test-card">
        <Space direction="vertical" className="full-width-space" size="large">
          <div>
            <Text strong>Test Message:</Text>
            <Input.TextArea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Enter a message to test calendar event creation..."
              rows={3}
              className="message-input"
            />
          </div>

          <Space>
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={testMessage}
              loading={loading}
            >
              Test Full Flow
            </Button>
            <Button onClick={testExtractionOnly} loading={loading}>
              Test Extraction Only
            </Button>
            <Button onClick={previewExtraction}>Preview (Client-side)</Button>
          </Space>

          <div>
            <Text strong>Sample Messages:</Text>
            <div className="sample-messages">
              {sampleMessages.map((sample, index) => (
                <Button
                  key={index}
                  size="small"
                  type="link"
                  onClick={() => setMessage(sample)}
                  className="sample-message-button"
                >
                  "{sample}"
                </Button>
              ))}
            </div>
          </div>
        </Space>
      </Card>

      {/* Extraction Results */}
      {extractionResult && (
        <Card
          title={`Extraction Result ${
            extractionResult.isPreview ? "(Client Preview)" : ""
          }`}
          className="test-card"
        >
          <pre className="extraction-result">
            {JSON.stringify(extractionResult, null, 2)}
          </pre>

          {extractionResult.is_calendar_request && (
            <Alert
              type="success"
              message="Calendar Request Detected"
              description={intelligentChatService.formatEventPreview(
                extractionResult
              )}
              className="extraction-alert"
            />
          )}

          {extractionResult.confidence_score && (
            <div className="confidence-score">
              <Text>
                Confidence Score:{" "}
                {(extractionResult.confidence_score * 100).toFixed(1)}%
              </Text>
            </div>
          )}
        </Card>
      )}

      {/* AI Response */}
      {response && (
        <Card title="AI Response" className="test-card">
          {loading ? (
            <Spin />
          ) : (
            <div className="ai-response-content">{response}</div>
          )}
        </Card>
      )}

      {/* Instructions */}
      <Card title="How to Test">
        <ol>
          <li>
            <strong>Preview:</strong> Shows client-side extraction without
            server calls
          </li>
          <li>
            <strong>Test Extraction Only:</strong> Tests server-side event
            extraction
          </li>
          <li>
            <strong>Test Full Flow:</strong> Complete flow - extraction + AI
            chat + calendar creation
          </li>
        </ol>

        <Alert
          type="info"
          message="Test the Birthday Reminder Feature"
          description="Try the default message 'birthday reminder on 8 October 2025' to see if it correctly detects a birthday event and creates it in your calendar."
          className="instructions-alert"
        />
      </Card>
    </div>
  );
};

export default CalendarTestPage;
