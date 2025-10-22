import React, { useState } from "react";
import { Card, Input, Button, Space, Typography, message } from "antd";
import { SearchOutlined, BookOutlined } from "@ant-design/icons";
import CourseRecommendations from "../components/CourseRecommendations/CourseRecommendations";
import { courseService, Course } from "../services/courseService";

const { Title, Paragraph } = Typography;

const CoursesDemo: React.FC = () => {
  const [query, setQuery] = useState("");
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) {
      message.warning("Please enter a search query");
      return;
    }

    setLoading(true);
    try {
      const results = await courseService.autoRecommend(query, 6);
      setCourses(results);
      if (results.length === 0) {
        message.info("No courses found. Try a different query.");
      }
    } catch (error) {
      message.error("Failed to fetch courses");
    } finally {
      setLoading(false);
    }
  };

  const exampleQueries = [
    "machine learning",
    "python programming",
    "data science",
    "web development",
    "artificial intelligence",
  ];

  return (
    <div style={{ padding: "24px", maxWidth: "1400px", margin: "0 auto" }}>
      <Card>
        <Title level={2}>
          <BookOutlined /> Course Recommendation Demo
        </Title>
        <Paragraph>
          Try searching for courses on any topic. AURA will automatically
          recommend relevant Coursera courses based on your interests.
        </Paragraph>

        <Space direction="vertical" size="large" style={{ width: "100%" }}>
          <Space.Compact style={{ width: "100%" }}>
            <Input
              size="large"
              placeholder="What do you want to learn? (e.g., machine learning, python, web development)"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onPressEnter={handleSearch}
            />
            <Button
              type="primary"
              size="large"
              icon={<SearchOutlined />}
              onClick={handleSearch}
              loading={loading}
            >
              Search Courses
            </Button>
          </Space.Compact>

          <div>
            <Paragraph type="secondary">Try these examples:</Paragraph>
            <Space wrap>
              {exampleQueries.map((example) => (
                <Button
                  key={example}
                  size="small"
                  onClick={() => {
                    setQuery(example);
                    handleSearch();
                  }}
                >
                  {example}
                </Button>
              ))}
            </Space>
          </div>
        </Space>
      </Card>

      {courses.length > 0 && (
        <CourseRecommendations
          courses={courses}
          title={`📚 Courses for "${query}"`}
          loading={loading}
        />
      )}
    </div>
  );
};

export default CoursesDemo;
