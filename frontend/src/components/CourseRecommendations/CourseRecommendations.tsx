import React from "react";
import { Card, Typography, Button, Tag, Row, Col, Space } from "antd";
import {
  BookOutlined,
  ClockCircleOutlined,
  TrophyOutlined,
  LinkOutlined,
  StarOutlined,
} from "@ant-design/icons";
import type { Course } from "../../services/courseService";
import styles from "./CourseRecommendations.module.css";

const { Title, Text, Paragraph } = Typography;

interface CourseRecommendationsProps {
  courses: Course[];
  title?: string;
  loading?: boolean;
}

const CourseRecommendations: React.FC<CourseRecommendationsProps> = ({
  courses,
  title = "📚 Recommended Courses for You",
  loading = false,
}) => {
  if (loading) {
    return (
      <Card className={styles.container}>
        <Title level={4}>{title}</Title>
        <div className={styles.loading}>Loading courses...</div>
      </Card>
    );
  }

  if (!courses || courses.length === 0) {
    return null;
  }

  return (
    <Card className={styles.container}>
      <div className={styles.header}>
        <Title level={4}>
          <BookOutlined /> {title}
        </Title>
        <Text type="secondary">Based on your interests and goals</Text>
      </div>

      <Row gutter={[16, 16]}>
        {courses.map((course) => (
          <Col xs={24} sm={24} md={12} lg={8} key={course.id}>
            <Card
              hoverable
              className={styles.courseCard}
              cover={
                course.image_url ? (
                  <img
                    alt={course.name}
                    src={course.image_url}
                    className={styles.courseImage}
                    onError={(e) => {
                      (e.target as HTMLImageElement).src =
                        "https://via.placeholder.com/400x200?text=Course";
                    }}
                  />
                ) : (
                  <div className={styles.placeholderImage}>
                    <BookOutlined style={{ fontSize: 48, color: "#1890ff" }} />
                  </div>
                )
              }
            >
              <div className={styles.courseContent}>
                <Tag color="blue" className={styles.typeTag}>
                  {course.type}
                </Tag>

                <Title level={5} className={styles.courseTitle}>
                  {course.name}
                </Title>

                <Paragraph
                  ellipsis={{ rows: 2 }}
                  className={styles.courseDescription}
                >
                  {course.description}
                </Paragraph>

                <Space
                  direction="vertical"
                  size="small"
                  style={{ width: "100%" }}
                >
                  <div className={styles.courseMeta}>
                    <Text type="secondary">
                      <StarOutlined /> {course.partner}
                    </Text>
                  </div>

                  {course.workload && (
                    <div className={styles.courseMeta}>
                      <Text type="secondary">
                        <ClockCircleOutlined /> {course.workload}
                      </Text>
                    </div>
                  )}

                  {course.certificates && course.certificates.length > 0 && (
                    <div className={styles.courseMeta}>
                      <Tag color="gold" icon={<TrophyOutlined />}>
                        Certificate
                      </Tag>
                    </div>
                  )}
                </Space>

                <Button
                  type="primary"
                  block
                  icon={<LinkOutlined />}
                  href={course.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.enrollButton}
                >
                  View Course
                </Button>
              </div>
            </Card>
          </Col>
        ))}
      </Row>

      {courses.length > 3 && (
        <div className={styles.footer}>
          <Text type="secondary">
            Showing {courses.length} courses from Coursera
          </Text>
        </div>
      )}
    </Card>
  );
};

export default CourseRecommendations;
