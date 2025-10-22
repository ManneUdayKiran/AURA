import React, { useState } from "react";
import { Input, Button, Card, message, Spin, Tag } from "antd";
import { SendOutlined, BulbOutlined, CheckOutlined } from "@ant-design/icons";
import { taskService } from "../../services/taskService";
import styles from "./NaturalLanguageTaskCreator.module.css";

const { TextArea } = Input;

interface ParsedTask {
  title: string;
  description: string;
  priority: string;
  due_date?: string;
  tags: string[];
  estimated_duration?: number;
}

interface NLPResponse {
  original_text: string;
  parsed_task: ParsedTask;
  confidence: number;
}

const NaturalLanguageTaskCreator: React.FC = () => {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [parsedTask, setParsedTask] = useState<ParsedTask | null>(null);
  const [confidence, setConfidence] = useState(0);
  const [showPreview, setShowPreview] = useState(false);

  const examples = [
    "Call John about the project tomorrow at 2 PM",
    "Buy groceries for the weekend #shopping",
    "Finish the presentation by Friday urgent",
    "Schedule dentist appointment next week",
    "Review and send the contract asap",
  ];

  const handleParseText = async () => {
    if (!input.trim()) {
      message.warning("Please enter a task description");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(
        "http://localhost:8000/api/v1/tasks/parse-natural-language",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("authToken")}`,
          },
          body: JSON.stringify({ text: input }),
        }
      );

      if (!response.ok) {
        throw new Error("Failed to parse text");
      }

      const data: NLPResponse = await response.json();
      setParsedTask(data.parsed_task);
      setConfidence(data.confidence);
      setShowPreview(true);
    } catch (error) {
      console.error("Error parsing text:", error);
      message.error("Failed to parse the task description. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async () => {
    if (!parsedTask) return;

    setLoading(true);
    try {
      const response = await fetch(
        "http://localhost:8000/api/v1/tasks/create-from-natural-language",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("authToken")}`,
          },
          body: JSON.stringify({ text: input }),
        }
      );

      if (!response.ok) {
        throw new Error("Failed to create task");
      }

      message.success("Task created successfully!");
      setInput("");
      setParsedTask(null);
      setShowPreview(false);

      // Refresh the tasks list if there's a callback
      window.location.reload(); // Simple refresh for now
    } catch (error) {
      console.error("Error creating task:", error);
      message.error("Failed to create the task. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleExampleClick = (example: string) => {
    setInput(example);
    setShowPreview(false);
    setParsedTask(null);
  };

  const getPriorityColor = (priority: string) => {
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

  const formatDueDate = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleString();
    } catch {
      return dateString;
    }
  };

  return (
    <div className={styles.container}>
      <Card
        title={
          <div className={styles.cardTitle}>
            <BulbOutlined className={styles.titleIcon} />
            Create Task with Natural Language
          </div>
        }
        className={styles.mainCard}
      >
        <div className={styles.inputSection}>
          <TextArea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Describe your task naturally... e.g., 'Call John about the project tomorrow at 2 PM'"
            rows={3}
            className={styles.textArea}
            onPressEnter={(e) => {
              if (e.shiftKey) return;
              e.preventDefault();
              handleParseText();
            }}
          />

          <div className={styles.buttonRow}>
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleParseText}
              loading={loading}
              disabled={!input.trim()}
            >
              Parse Task
            </Button>
          </div>
        </div>

        {/* Examples */}
        <div className={styles.examplesSection}>
          <h4>Try these examples:</h4>
          <div className={styles.examples}>
            {examples.map((example, index) => (
              <Tag
                key={index}
                className={styles.exampleTag}
                onClick={() => handleExampleClick(example)}
              >
                {example}
              </Tag>
            ))}
          </div>
        </div>

        {/* Preview Section */}
        {showPreview && parsedTask && (
          <div className={styles.previewSection}>
            <Card
              title={
                <div className={styles.previewTitle}>
                  Parsed Task Preview
                  <Tag
                    color={
                      confidence > 0.8
                        ? "green"
                        : confidence > 0.6
                        ? "orange"
                        : "red"
                    }
                  >
                    Confidence: {Math.round(confidence * 100)}%
                  </Tag>
                </div>
              }
              size="small"
              className={styles.previewCard}
            >
              <div className={styles.taskPreview}>
                <div className={styles.taskField}>
                  <strong>Title:</strong> {parsedTask.title}
                </div>

                <div className={styles.taskField}>
                  <strong>Description:</strong> {parsedTask.description}
                </div>

                <div className={styles.taskField}>
                  <strong>Priority:</strong>
                  <Tag
                    color={getPriorityColor(parsedTask.priority)}
                    className={styles.priorityTag}
                  >
                    {parsedTask.priority.toUpperCase()}
                  </Tag>
                </div>

                {parsedTask.due_date && (
                  <div className={styles.taskField}>
                    <strong>Due Date:</strong>{" "}
                    {formatDueDate(parsedTask.due_date)}
                  </div>
                )}

                {parsedTask.estimated_duration && (
                  <div className={styles.taskField}>
                    <strong>Estimated Duration:</strong>{" "}
                    {parsedTask.estimated_duration} minutes
                  </div>
                )}

                {parsedTask.tags.length > 0 && (
                  <div className={styles.taskField}>
                    <strong>Tags:</strong>
                    <div className={styles.tags}>
                      {parsedTask.tags.map((tag, index) => (
                        <Tag key={index} color="blue">
                          {tag}
                        </Tag>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div className={styles.previewActions}>
                <Button
                  type="primary"
                  icon={<CheckOutlined />}
                  onClick={handleCreateTask}
                  loading={loading}
                  className={styles.createButton}
                >
                  Create Task
                </Button>
                <Button onClick={() => setShowPreview(false)}>
                  Edit Description
                </Button>
              </div>
            </Card>
          </div>
        )}
      </Card>
    </div>
  );
};

export default NaturalLanguageTaskCreator;
