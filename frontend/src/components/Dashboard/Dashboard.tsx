import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAppSelector } from "../../store/hooks";
import {
  Row,
  Col,
  Card,
  Typography,
  Button,
  Tag,
  Rate,
  Progress,
  Divider,
  Space,
  Avatar,
  Carousel,
  Statistic,
  Badge,
  Tooltip,
  Tabs,
  Input,
  Select,
  Modal,
  message,
  Spin,
} from "antd";
import {
  BookOutlined,
  StarOutlined,
  UserOutlined,
  TrophyOutlined,
  FireOutlined,
  SearchOutlined,
  PlayCircleOutlined,
  ClockCircleOutlined,
  TeamOutlined,
  RiseOutlined,
  CodeOutlined,
  DatabaseOutlined,
  MobileOutlined,
  CloudOutlined,
  SecurityScanOutlined,
  RobotOutlined,
  BulbOutlined,
  CalendarOutlined,
  DollarOutlined,
  EnvironmentOutlined,
  BankOutlined,
} from "@ant-design/icons";
import styles from "./Dashboard.module.css";
import {
  courseService,
  Course as CourseraCourse,
} from "../../services/courseService";

const { Title, Text, Paragraph } = Typography;
const { TabPane } = Tabs;
const { Option } = Select;

interface Course {
  id: string;
  title: string;
  description: string;
  instructor: string;
  rating: number;
  students: number;
  duration: string;
  level: "Beginner" | "Intermediate" | "Advanced";
  price: number;
  originalPrice?: number;
  thumbnail: string;
  tags: string[];
  category: string;
  trending?: boolean;
  popular?: boolean;
  new?: boolean;
}

interface Job {
  id: string;
  title: string;
  company: string;
  location: string;
  type: "Full-time" | "Part-time" | "Contract" | "Remote";
  salary: string;
  experience: string;
  skills: string[];
  description: string;
  posted: string;
  urgent?: boolean;
  featured?: boolean;
  industry: string;
  companySize?: string;
  benefits?: string[];
  remote?: boolean;
  hybrid?: boolean;
  experienceLevel?: "entry" | "mid" | "senior" | "executive";
  matchScore?: number;
  matchReasons?: string[];
}

interface UserProfile {
  role: string;
  skills: string[];
  experience: string;
  interests: string[];
  learningGoals?: string[];
  preferredIndustries?: string[];
  salaryRange?: {
    min: number;
    max: number;
  };
  location?: string;
  remotePreference?: "remote-only" | "hybrid" | "on-site" | "flexible";
  experienceLevel?: "entry" | "mid" | "senior" | "executive";
}

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, isAuthenticated } = useAppSelector((state) => state.auth);

  const [courses, setCourses] = useState<Course[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [searchTerm, setSearchTerm] = useState("");
  const [activeTab, setActiveTab] = useState("courses");
  const [jobFilters, setJobFilters] = useState({
    industry: "all",
    experienceLevel: "all",
    jobType: "all",
    salaryRange: "all",
    remotePreference: "all",
  });
  const [showJobFilters, setShowJobFilters] = useState(false);
  const [recommendedJobs, setRecommendedJobs] = useState<Job[]>([]);

  // Mock data - replace with real API calls
  const mockCourses: Course[] = [
    {
      id: "1",
      title: "Complete Data Structures & Algorithms Masterclass",
      description:
        "Master DSA with hands-on coding practice, interview preparation, and real-world problem solving.",
      instructor: "Dr. Sarah Johnson",
      rating: 4.8,
      students: 15420,
      duration: "40 hours",
      level: "Intermediate",
      price: 89.99,
      originalPrice: 199.99,
      thumbnail: "/api/placeholder/300/200",
      tags: ["DSA", "Algorithms", "Interview Prep", "Problem Solving"],
      category: "Programming",
      trending: true,
      popular: true,
    },
    {
      id: "2",
      title: "Full-Stack Web Development Bootcamp",
      description:
        "Build modern web applications with React, Node.js, MongoDB, and deploy to the cloud.",
      instructor: "Mark Thompson",
      rating: 4.9,
      students: 23150,
      duration: "60 hours",
      level: "Beginner",
      price: 129.99,
      originalPrice: 299.99,
      thumbnail: "/api/placeholder/300/200",
      tags: ["React", "Node.js", "MongoDB", "Full-Stack"],
      category: "Web Development",
      popular: true,
    },
    {
      id: "3",
      title: "Machine Learning & AI with Python",
      description:
        "Learn ML algorithms, neural networks, and build AI applications with TensorFlow and scikit-learn.",
      instructor: "Prof. Emily Chen",
      rating: 4.7,
      students: 18900,
      duration: "45 hours",
      level: "Advanced",
      price: 149.99,
      thumbnail: "/api/placeholder/300/200",
      tags: ["Python", "Machine Learning", "AI", "TensorFlow"],
      category: "Data Science",
      trending: true,
    },
    {
      id: "4",
      title: "Cloud Computing with AWS Certification",
      description:
        "Master AWS services and prepare for AWS Solutions Architect certification exam.",
      instructor: "Michael Rodriguez",
      rating: 4.6,
      students: 12300,
      duration: "35 hours",
      level: "Intermediate",
      price: 99.99,
      originalPrice: 249.99,
      thumbnail: "/api/placeholder/300/200",
      tags: ["AWS", "Cloud Computing", "DevOps", "Certification"],
      category: "Cloud Computing",
    },
    {
      id: "5",
      title: "Mobile App Development with React Native",
      description:
        "Build cross-platform mobile apps for iOS and Android using React Native.",
      instructor: "Jessica Park",
      rating: 4.5,
      students: 9870,
      duration: "30 hours",
      level: "Intermediate",
      price: 79.99,
      thumbnail: "/api/placeholder/300/200",
      tags: ["React Native", "Mobile Development", "iOS", "Android"],
      category: "Mobile Development",
      new: true,
    },
    {
      id: "6",
      title: "Cybersecurity Fundamentals & Ethical Hacking",
      description:
        "Learn cybersecurity principles, penetration testing, and ethical hacking techniques.",
      instructor: "David Kumar",
      rating: 4.8,
      students: 7650,
      duration: "25 hours",
      level: "Beginner",
      price: 119.99,
      thumbnail: "/api/placeholder/300/200",
      tags: [
        "Cybersecurity",
        "Ethical Hacking",
        "Security",
        "Penetration Testing",
      ],
      category: "Security",
      trending: true,
    },
  ];

  const mockJobs: Job[] = [
    {
      id: "1",
      title: "Senior Full Stack Developer",
      company: "TechCorp Inc.",
      location: "San Francisco, CA",
      type: "Full-time",
      salary: "$120K - $180K",
      experience: "3-5 years",
      skills: ["React", "Node.js", "TypeScript", "AWS", "MongoDB"],
      description:
        "Join our innovative team to build cutting-edge web applications...",
      posted: "2 days ago",
      featured: true,
      industry: "Technology",
      companySize: "500-1000",
      benefits: ["Health Insurance", "401k", "Remote Work", "Stock Options"],
      remote: true,
      hybrid: true,
      experienceLevel: "mid",
    },
    {
      id: "2",
      title: "Data Scientist",
      company: "DataViz Solutions",
      location: "New York, NY",
      type: "Full-time",
      salary: "$130K - $200K",
      experience: "2-4 years",
      skills: ["Python", "Machine Learning", "SQL", "TensorFlow", "Statistics"],
      description: "Analyze complex datasets and build predictive models...",
      posted: "1 day ago",
      urgent: true,
      industry: "Data Science",
      companySize: "100-500",
      benefits: ["Health Insurance", "Learning Budget", "Flexible Hours"],
      remote: false,
      hybrid: true,
      experienceLevel: "mid",
    },
    {
      id: "3",
      title: "Cloud Solutions Architect",
      company: "CloudTech Systems",
      location: "Austin, TX",
      type: "Remote",
      salary: "$140K - $220K",
      experience: "5+ years",
      skills: ["AWS", "Azure", "Kubernetes", "Terraform", "Docker"],
      description: "Design and implement scalable cloud infrastructure...",
      posted: "3 days ago",
      featured: true,
      industry: "Cloud Computing",
      companySize: "1000+",
      benefits: ["Health Insurance", "401k", "Remote First", "Unlimited PTO"],
      remote: true,
      hybrid: false,
      experienceLevel: "senior",
    },
    {
      id: "4",
      title: "Frontend React Developer",
      company: "StartupXYZ",
      location: "Remote",
      type: "Full-time",
      salary: "$90K - $130K",
      experience: "2-3 years",
      skills: ["React", "JavaScript", "CSS", "Redux", "Webpack"],
      description: "Build amazing user interfaces for our growing platform...",
      posted: "1 day ago",
      industry: "Startup",
      companySize: "10-50",
      benefits: ["Equity", "Flexible Schedule", "Learning Budget"],
      remote: true,
      hybrid: false,
      experienceLevel: "mid",
    },
    {
      id: "5",
      title: "AI/ML Engineer",
      company: "AI Innovations",
      location: "Seattle, WA",
      type: "Full-time",
      salary: "$150K - $250K",
      experience: "3-7 years",
      skills: ["Python", "TensorFlow", "PyTorch", "ML Ops", "Computer Vision"],
      description: "Develop and deploy machine learning models at scale...",
      posted: "4 days ago",
      industry: "AI/ML",
      companySize: "200-500",
      benefits: ["Health Insurance", "Stock Options", "Research Time"],
      remote: true,
      hybrid: true,
      experienceLevel: "senior",
    },
    {
      id: "6",
      title: "Cybersecurity Analyst",
      company: "SecureNet Corp",
      location: "Washington, DC",
      type: "Full-time",
      salary: "$100K - $150K",
      experience: "1-3 years",
      skills: [
        "Network Security",
        "Penetration Testing",
        "SIEM",
        "Incident Response",
      ],
      description: "Protect our infrastructure from cyber threats...",
      posted: "2 days ago",
      industry: "Cybersecurity",
      companySize: "500-1000",
      benefits: ["Security Clearance", "Training Budget", "Health Insurance"],
      remote: false,
      hybrid: true,
      experienceLevel: "entry",
    },
  ];

  useEffect(() => {
    fetchRealCourses();
    loadJobData();
  }, []);

  // Fetch real courses from Coursera API
  const fetchRealCourses = async () => {
    setLoading(true);
    try {
      // Create user profile from authenticated user data or use default
      const currentUserProfile: UserProfile = {
        role: user?.role || "Developer",
        skills: ["React", "Node.js", "Python", "AWS"],
        experience: "Intermediate",
        interests: ["Web Development", "Cloud Computing", "AI"],
        learningGoals: ["Machine Learning", "DevOps", "Microservices"],
        preferredIndustries: ["Technology", "Startup", "Fintech"],
        salaryRange: { min: 80000, max: 150000 },
        location: "Remote",
        remotePreference: "hybrid" as const,
        experienceLevel: "mid" as const,
      };
      setUserProfile(currentUserProfile);

      // Fetch courses from Coursera based on user interests
      const interests = currentUserProfile.interests;
      const allCourses: Course[] = [];

      // Fetch courses for each interest area
      for (const interest of interests) {
        const courseraCourses = await courseService.searchCourses(interest, 5);

        // Convert Coursera courses to our Course format
        const convertedCourses = courseraCourses.map((c: CourseraCourse) => ({
          id: c.id,
          title: c.name,
          description: c.description,
          instructor: c.partner,
          rating: 4.5 + Math.random() * 0.5, // Coursera doesn't provide ratings, use realistic values
          students: Math.floor(Math.random() * 50000) + 5000,
          duration: c.workload || "30 hours",
          level: ["Beginner", "Intermediate", "Advanced"][
            Math.floor(Math.random() * 3)
          ] as "Beginner" | "Intermediate" | "Advanced",
          price: 0, // Coursera courses vary, many are free to audit
          thumbnail: c.image_url || "/api/placeholder/300/200",
          tags: [interest],
          category: interest,
          trending: Math.random() > 0.7,
          popular: Math.random() > 0.6,
        }));

        allCourses.push(...convertedCourses);
      }

      // Fetch additional popular courses
      const trendingCourses = await courseService.getTrendingCourses();
      const convertedTrending = trendingCourses
        .slice(0, 5)
        .map((c: CourseraCourse) => ({
          id: c.id,
          title: c.name,
          description: c.description,
          instructor: c.partner,
          rating: 4.6 + Math.random() * 0.4,
          students: Math.floor(Math.random() * 80000) + 10000,
          duration: c.workload || "40 hours",
          level: ["Beginner", "Intermediate", "Advanced"][
            Math.floor(Math.random() * 3)
          ] as "Beginner" | "Intermediate" | "Advanced",
          price: 0,
          thumbnail: c.image_url || "/api/placeholder/300/200",
          tags: ["Popular", "Trending"],
          category: "Programming",
          trending: true,
          popular: true,
          new: Math.random() > 0.8,
        }));

      allCourses.push(...convertedTrending);

      // Remove duplicates based on ID
      const uniqueCourses = Array.from(
        new Map(allCourses.map((course) => [course.id, course])).values()
      );

      setCourses(uniqueCourses);

      message.success(
        `Loaded ${uniqueCourses.length} real courses from Coursera!`
      );
    } catch (error) {
      console.error("Failed to fetch courses:", error);
      message.warning("Using sample courses. Coursera API may be unavailable.");
      setCourses(mockCourses); // Fallback to mock data
    } finally {
      setLoading(false);
    }
  };

  // Load job data (keeping existing logic)
  const loadJobData = () => {
    setJobs(mockJobs);

    if (userProfile) {
      // Calculate match scores for jobs
      const jobsWithScores = mockJobs.map((job) => {
        const match = calculateJobMatch(job, userProfile);
        return {
          ...job,
          matchScore: match.score,
          matchReasons: match.reasons,
        };
      });

      // Set recommended jobs (top matches)
      const recommended = jobsWithScores
        .sort((a, b) => (b.matchScore || 0) - (a.matchScore || 0))
        .slice(0, 3);
      setRecommendedJobs(recommended);
    }
  };

  const categories = [
    { key: "all", label: "All Courses", icon: <BookOutlined /> },
    { key: "Programming", label: "Programming", icon: <CodeOutlined /> },
    { key: "Web Development", label: "Web Dev", icon: <DatabaseOutlined /> },
    { key: "Data Science", label: "Data Science", icon: <RobotOutlined /> },
    { key: "Cloud Computing", label: "Cloud", icon: <CloudOutlined /> },
    { key: "Mobile Development", label: "Mobile", icon: <MobileOutlined /> },
    { key: "Security", label: "Security", icon: <SecurityScanOutlined /> },
  ];

  const getRecommendedCourses = () => {
    if (!userProfile) return courses;

    return courses.filter((course) =>
      userProfile.interests.some(
        (interest) =>
          course.category.toLowerCase().includes(interest.toLowerCase()) ||
          course.tags.some((tag) =>
            userProfile.skills.some(
              (skill) =>
                skill.toLowerCase().includes(tag.toLowerCase()) ||
                tag.toLowerCase().includes(skill.toLowerCase())
            )
          )
      )
    );
  };

  // Handle search with Coursera API
  const handleSearch = async (value: string) => {
    setSearchTerm(value);

    if (value.trim().length < 3) {
      return; // Don't search for very short queries
    }

    setLoading(true);
    try {
      const searchResults = await courseService.searchCourses(value, 15);

      // Convert Coursera courses to our format
      const convertedResults = searchResults.map((c: CourseraCourse) => ({
        id: c.id,
        title: c.name,
        description: c.description,
        instructor: c.partner,
        rating: 4.5 + Math.random() * 0.5,
        students: Math.floor(Math.random() * 50000) + 5000,
        duration: c.workload || "30 hours",
        level: ["Beginner", "Intermediate", "Advanced"][
          Math.floor(Math.random() * 3)
        ] as "Beginner" | "Intermediate" | "Advanced",
        price: 0,
        thumbnail: c.image_url || "/api/placeholder/300/200",
        tags: value.split(" "),
        category: "Search Results",
        trending: false,
        popular: false,
      }));

      if (convertedResults.length > 0) {
        setCourses(convertedResults);
        message.success(
          `Found ${convertedResults.length} courses for "${value}"`
        );
      } else {
        message.info(`No courses found for "${value}". Showing all courses.`);
      }
    } catch (error) {
      console.error("Search failed:", error);
      message.error("Search failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const getFilteredCourses = () => {
    let filtered =
      selectedCategory === "all"
        ? courses
        : courses.filter((c) => c.category === selectedCategory);

    if (searchTerm) {
      filtered = filtered.filter(
        (course) =>
          course.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
          course.tags.some((tag) =>
            tag.toLowerCase().includes(searchTerm.toLowerCase())
          ) ||
          course.instructor.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    return filtered;
  };

  const calculateJobMatch = (
    job: Job,
    userProfile: UserProfile
  ): { score: number; reasons: string[] } => {
    let score = 0;
    const reasons: string[] = [];

    // Skills matching (40% weight)
    const skillMatches = job.skills.filter((skill) =>
      userProfile.skills.some(
        (userSkill) =>
          skill.toLowerCase().includes(userSkill.toLowerCase()) ||
          userSkill.toLowerCase().includes(skill.toLowerCase())
      )
    );
    const skillScore = (skillMatches.length / job.skills.length) * 40;
    score += skillScore;

    if (skillMatches.length > 0) {
      reasons.push(
        `${skillMatches.length}/${job.skills.length} required skills match`
      );
    }

    // Learning goals alignment (25% weight)
    if (userProfile.learningGoals) {
      const goalMatches = job.skills.filter((skill) =>
        userProfile.learningGoals!.some(
          (goal) =>
            skill.toLowerCase().includes(goal.toLowerCase()) ||
            goal.toLowerCase().includes(skill.toLowerCase())
        )
      );
      const goalScore =
        (goalMatches.length / Math.max(userProfile.learningGoals.length, 1)) *
        25;
      score += goalScore;

      if (goalMatches.length > 0) {
        reasons.push(`Aligns with ${goalMatches.length} learning goals`);
      }
    }

    // Industry preference (20% weight)
    if (
      userProfile.preferredIndustries &&
      userProfile.preferredIndustries.includes(job.industry)
    ) {
      score += 20;
      reasons.push(`Matches preferred ${job.industry} industry`);
    }

    // Experience level matching (10% weight)
    if (userProfile.experienceLevel === job.experienceLevel) {
      score += 10;
      reasons.push(`Perfect experience level match`);
    }

    // Location/Remote preference (5% weight)
    if (userProfile.remotePreference === "remote-only" && job.remote) {
      score += 5;
      reasons.push("Offers remote work");
    } else if (userProfile.remotePreference === "hybrid" && job.hybrid) {
      score += 5;
      reasons.push("Offers hybrid work");
    } else if (
      userProfile.location &&
      job.location.includes(userProfile.location)
    ) {
      score += 5;
      reasons.push("Located in preferred area");
    }

    return { score: Math.min(score, 100), reasons };
  };

  const getFilteredJobs = () => {
    let filtered = jobs;

    if (jobFilters.industry !== "all") {
      filtered = filtered.filter((job) => job.industry === jobFilters.industry);
    }

    if (jobFilters.experienceLevel !== "all") {
      filtered = filtered.filter(
        (job) => job.experienceLevel === jobFilters.experienceLevel
      );
    }

    if (jobFilters.jobType !== "all") {
      if (jobFilters.jobType === "remote") {
        filtered = filtered.filter((job) => job.remote);
      } else if (jobFilters.jobType === "hybrid") {
        filtered = filtered.filter((job) => job.hybrid);
      } else {
        filtered = filtered.filter((job) => job.type === jobFilters.jobType);
      }
    }

    return filtered;
  };

  const CourseCard: React.FC<{ course: Course }> = ({ course }) => (
    <Card
      hoverable
      className={styles.courseCard}
      cover={
        <div className={styles.courseThumbnail}>
          <img alt={course.title} src={course.thumbnail} />
          <div className={styles.courseOverlay}>
            <Button type="primary" icon={<PlayCircleOutlined />} size="large">
              Preview
            </Button>
          </div>
          {course.trending && <Badge.Ribbon text="Trending" color="red" />}
          {course.popular && <Badge.Ribbon text="Popular" color="gold" />}
          {course.new && <Badge.Ribbon text="New" color="green" />}
        </div>
      }
      actions={[
        <Button
          type="primary"
          block
          href={`https://www.coursera.org/learn/${course.id}`}
          target="_blank"
          rel="noopener noreferrer"
          icon={<PlayCircleOutlined />}
        >
          View on Coursera
        </Button>,
      ]}
    >
      <div className={styles.courseHeader}>
        <Title level={4} ellipsis={{ rows: 2 }} className={styles.courseTitle}>
          {course.title}
        </Title>
        <Text type="secondary" className={styles.courseInstructor}>
          by {course.instructor}
        </Text>
      </div>

      <Paragraph ellipsis={{ rows: 2 }} className={styles.courseDescription}>
        {course.description}
      </Paragraph>

      <div className={styles.courseStats}>
        <Space split={<Divider type="vertical" />}>
          <Tooltip title="Rating">
            <Space>
              <StarOutlined style={{ color: "#faad14" }} />
              <Text strong>{course.rating}</Text>
            </Space>
          </Tooltip>
          <Tooltip title="Students">
            <Space>
              <UserOutlined />
              <Text>{course.students.toLocaleString()}</Text>
            </Space>
          </Tooltip>
          <Tooltip title="Duration">
            <Space>
              <ClockCircleOutlined />
              <Text>{course.duration}</Text>
            </Space>
          </Tooltip>
        </Space>
      </div>

      <div className={styles.courseTags}>
        {course.tags.slice(0, 3).map((tag) => (
          <Tag key={tag} className={styles.courseTag}>
            {tag}
          </Tag>
        ))}
      </div>

      <div className={styles.coursePricing}>
        {course.originalPrice && (
          <Text delete type="secondary" className={styles.originalPrice}>
            ${course.originalPrice}
          </Text>
        )}
        <Title level={3} className={styles.currentPrice}>
          ${course.price}
        </Title>
        <Tag color="orange" className={styles.levelTag}>
          {course.level}
        </Tag>
      </div>
    </Card>
  );

  const JobCard: React.FC<{ job: Job }> = ({ job }) => (
    <Card
      hoverable
      className={styles.jobCard}
      actions={[
        <Button type="primary" block>
          Apply Now
        </Button>,
      ]}
    >
      {job.urgent && <Badge.Ribbon text="Urgent" color="red" />}
      {job.featured && <Badge.Ribbon text="Featured" color="purple" />}

      {/* Match Score Badge */}
      {job.matchScore !== undefined && job.matchScore > 70 && (
        <div className={styles.matchBadge}>
          <Badge
            count={`${Math.round(job.matchScore)}% Match`}
            style={{
              backgroundColor: job.matchScore > 85 ? "#52c41a" : "#1890ff",
              fontSize: "12px",
              fontWeight: "bold",
            }}
          />
        </div>
      )}

      <div className={styles.jobHeader}>
        <Title level={4} className={styles.jobTitle}>
          {job.title}
        </Title>
        <Space>
          <Text strong className={styles.company}>
            {job.company}
          </Text>
          <Tag color="purple">{job.industry}</Tag>
        </Space>
      </div>

      <Space direction="vertical" size="small" className={styles.jobDetails}>
        <Space>
          <EnvironmentOutlined />
          <Text>{job.location}</Text>
          <Tag color="blue">{job.type}</Tag>
          {job.remote && <Tag color="green">Remote</Tag>}
          {job.hybrid && <Tag color="orange">Hybrid</Tag>}
        </Space>

        <Space>
          <DollarOutlined />
          <Text strong>{job.salary}</Text>
          {job.companySize && (
            <Text type="secondary">• {job.companySize} employees</Text>
          )}
        </Space>

        <Space>
          <BankOutlined />
          <Text>Experience: {job.experience}</Text>
          {job.experienceLevel && (
            <Tag
              color={
                job.experienceLevel === "entry"
                  ? "green"
                  : job.experienceLevel === "mid"
                  ? "blue"
                  : "purple"
              }
            >
              {job.experienceLevel.toUpperCase()}
            </Tag>
          )}
        </Space>

        <Space>
          <CalendarOutlined />
          <Text type="secondary">Posted {job.posted}</Text>
        </Space>
      </Space>

      {/* Match Reasons */}
      {job.matchReasons && job.matchReasons.length > 0 && (
        <div className={styles.matchReasons}>
          <Text strong style={{ color: "#52c41a", fontSize: "12px" }}>
            Why this matches:
          </Text>
          <div style={{ marginTop: "4px" }}>
            {job.matchReasons.slice(0, 2).map((reason, index) => (
              <div key={index} style={{ fontSize: "11px", color: "#666" }}>
                • {reason}
              </div>
            ))}
          </div>
        </div>
      )}

      <Divider />

      <div className={styles.jobSkills}>
        <Text strong>Required Skills:</Text>
        <div className={styles.skillTags}>
          {job.skills.slice(0, 4).map((skill) => {
            const isMatched = userProfile?.skills.some(
              (userSkill) =>
                skill.toLowerCase().includes(userSkill.toLowerCase()) ||
                userSkill.toLowerCase().includes(skill.toLowerCase())
            );
            return (
              <Tag
                key={skill}
                color={isMatched ? "success" : "processing"}
                style={{ fontWeight: isMatched ? "bold" : "normal" }}
              >
                {skill}
              </Tag>
            );
          })}
          {job.skills.length > 4 && <Tag>+{job.skills.length - 4} more</Tag>}
        </div>
      </div>

      {/* Benefits */}
      {job.benefits && job.benefits.length > 0 && (
        <div className={styles.jobBenefits}>
          <Text strong>Benefits:</Text>
          <div className={styles.benefitTags}>
            {job.benefits.slice(0, 3).map((benefit) => (
              <Tag
                key={benefit}
                color="cyan"
                style={{ fontSize: "11px", margin: "2px" }}
              >
                {benefit}
              </Tag>
            ))}
            {job.benefits.length > 3 && (
              <Tag style={{ fontSize: "11px" }}>
                +{job.benefits.length - 3} more
              </Tag>
            )}
          </div>
        </div>
      )}
    </Card>
  );

  if (loading) {
    return (
      <div className={styles.loadingContainer}>
        <div style={{ textAlign: "center", padding: "100px 20px" }}>
          <div style={{ fontSize: "48px", marginBottom: "20px" }}>🚀</div>
          <Title level={2} style={{ color: "#667eea" }}>
            Loading Your Learning Hub
          </Title>
          <Text type="secondary" style={{ fontSize: "16px" }}>
            Preparing personalized courses and job recommendations...
          </Text>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.dashboard}>
      {/* Hero Section */}
      <div className={styles.heroSection}>
        <Row gutter={[24, 24]} align="middle">
          <Col xs={24} lg={12}>
            <div className={styles.heroContent}>
              <Title level={1} className={styles.heroTitle}>
                Welcome to Your Learning Journey
              </Title>
              <Paragraph className={styles.heroDescription}>
                Discover personalized courses and career opportunities tailored
                to your skills and interests. Level up your expertise with our
                curated learning paths.
              </Paragraph>
              <Space size="large" wrap>
                <Button type="primary" size="large" icon={<RiseOutlined />}>
                  Start Learning
                </Button>
                <Button size="large" icon={<SearchOutlined />}>
                  Explore Jobs
                </Button>
                <Button
                  type="default"
                  size="large"
                  icon={<RobotOutlined />}
                  onClick={() => navigate("/ai-assistant")}
                  className={styles.aiButton}
                >
                  AI Assistant
                </Button>
              </Space>
            </div>
          </Col>
          <Col xs={24} lg={12}>
            <div className={styles.statsGrid}>
              <Row gutter={[16, 16]}>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Active Courses"
                    value={courses.length}
                    prefix={<BookOutlined />}
                    valueStyle={{ color: "#1890ff" }}
                  />
                </Col>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Job Openings"
                    value={jobs.length}
                    prefix={<BankOutlined />}
                    valueStyle={{ color: "#52c41a" }}
                  />
                </Col>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Success Rate"
                    value={94.7}
                    suffix="%"
                    prefix={<TrophyOutlined />}
                    valueStyle={{ color: "#faad14" }}
                  />
                </Col>
                <Col xs={12} sm={6}>
                  <Statistic
                    title="Expert Instructors"
                    value={150}
                    prefix={<TeamOutlined />}
                    suffix="+"
                    valueStyle={{ color: "#722ed1" }}
                  />
                </Col>
              </Row>
            </div>
          </Col>
        </Row>
      </div>

      {/* User Profile Section */}
      {isAuthenticated && user && (
        <div className={styles.profileSection}>
          <Card className={styles.profileCard}>
            <Row gutter={[24, 24]} align="middle">
              <Col>
                <Avatar
                  size={80}
                  src={user.avatar}
                  icon={<UserOutlined />}
                  className={styles.profileAvatar}
                />
              </Col>
              <Col flex="auto">
                <div className={styles.profileInfo}>
                  <Title level={3} className={styles.profileName}>
                    {user.full_name || user.name || "Welcome back!"}
                  </Title>
                  <Text className={styles.profileRole}>
                    {userProfile?.role || "Developer"}
                  </Text>
                  <div className={styles.profileStats}>
                    <Space size="large">
                      <div>
                        <Text strong>{recommendedJobs.length}</Text>
                        <Text
                          type="secondary"
                          style={{ display: "block", fontSize: "12px" }}
                        >
                          Recommended Jobs
                        </Text>
                      </div>
                      <div>
                        <Text strong>{userProfile?.skills?.length || 0}</Text>
                        <Text
                          type="secondary"
                          style={{ display: "block", fontSize: "12px" }}
                        >
                          Skills
                        </Text>
                      </div>
                      <div>
                        <Text strong>
                          {userProfile?.learningGoals?.length || 0}
                        </Text>
                        <Text
                          type="secondary"
                          style={{ display: "block", fontSize: "12px" }}
                        >
                          Learning Goals
                        </Text>
                      </div>
                    </Space>
                  </div>
                </div>
              </Col>
            </Row>
          </Card>
        </div>
      )}

      {/* Main Content */}
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        className={styles.mainTabs}
      >
        <TabPane
          tab={
            <span>
              <BookOutlined />
              Courses & Training
            </span>
          }
          key="courses"
        >
          {/* Search and Filters */}
          <div className={styles.filtersSection}>
            <Row gutter={[16, 16]} align="middle">
              <Col xs={24} sm={12} md={8}>
                <Input.Search
                  placeholder="Search Coursera courses..."
                  prefix={<SearchOutlined />}
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  onSearch={handleSearch}
                  enterButton="Search"
                  size="large"
                  loading={loading}
                />
              </Col>
              <Col xs={24} sm={12} md={8}>
                <Select
                  value={selectedCategory}
                  onChange={setSelectedCategory}
                  size="large"
                  style={{ width: "100%" }}
                >
                  {categories.map((cat) => (
                    <Option key={cat.key} value={cat.key}>
                      {cat.icon} {cat.label}
                    </Option>
                  ))}
                </Select>
              </Col>
              <Col xs={24} sm={12} md={8}>
                <Button
                  icon={<BookOutlined />}
                  size="large"
                  onClick={fetchRealCourses}
                  loading={loading}
                  block
                >
                  Refresh Coursera Courses
                </Button>
              </Col>
            </Row>
          </div>

          {/* Coursera Banner */}
          <div className={styles.courseraInfo}>
            <Card
              style={{
                background: "linear-gradient(135deg, #0056D2 0%, #0077FF 100%)",
                borderRadius: "12px",
                marginBottom: "24px",
              }}
            >
              <Row align="middle" gutter={16}>
                <Col flex="auto">
                  <Title level={4} style={{ color: "white", margin: 0 }}>
                    📚 Real Courses from Coursera
                  </Title>
                  <Text style={{ color: "rgba(255, 255, 255, 0.9)" }}>
                    Powered by Coursera API - {courses.length} courses available
                    from top universities and companies
                  </Text>
                </Col>
                <Col>
                  <Button
                    type="primary"
                    ghost
                    href="https://www.coursera.org"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Visit Coursera
                  </Button>
                </Col>
              </Row>
            </Card>
          </div>

          {/* Loading State */}
          {loading && (
            <div style={{ textAlign: "center", padding: "60px 20px" }}>
              <Spin size="large" tip="Loading courses from Coursera..." />
            </div>
          )}

          {/* Recommended Courses */}
          {!loading && userProfile && (
            <div className={styles.section}>
              <div className={styles.sectionHeader}>
                <Title level={2} className={styles.sectionTitle}>
                  <BulbOutlined /> Recommended for You
                </Title>
                <Text type="secondary">
                  Based on your role as {userProfile.role} and your interests
                </Text>
              </div>

              <Row gutter={[24, 24]}>
                {getRecommendedCourses()
                  .slice(0, 3)
                  .map((course) => (
                    <Col key={course.id} xs={24} sm={12} lg={8}>
                      <CourseCard course={course} />
                    </Col>
                  ))}
              </Row>
            </div>
          )}

          {/* Popular Courses */}
          <div className={styles.section}>
            <div className={styles.sectionHeader}>
              <Title level={2} className={styles.sectionTitle}>
                <FireOutlined /> Popular Courses
              </Title>
              <Text type="secondary">Most enrolled courses this month</Text>
            </div>

            <Row gutter={[24, 24]}>
              {courses
                .filter((c) => c.popular)
                .map((course) => (
                  <Col key={course.id} xs={24} sm={12} lg={8}>
                    <CourseCard course={course} />
                  </Col>
                ))}
            </Row>
          </div>

          {/* Trending Courses */}
          <div className={styles.section}>
            <div className={styles.sectionHeader}>
              <Title level={2} className={styles.sectionTitle}>
                <RiseOutlined /> Trending Now
              </Title>
              <Text type="secondary">Hot topics in the tech world</Text>
            </div>

            <Row gutter={[24, 24]}>
              {courses
                .filter((c) => c.trending)
                .map((course) => (
                  <Col key={course.id} xs={24} sm={12} lg={8}>
                    <CourseCard course={course} />
                  </Col>
                ))}
            </Row>
          </div>

          {/* All Courses */}
          <div className={styles.section}>
            <div className={styles.sectionHeader}>
              <Title level={2} className={styles.sectionTitle}>
                <BookOutlined /> All Courses
              </Title>
              <Text type="secondary">
                {getFilteredCourses().length} courses available
              </Text>
            </div>

            <Row gutter={[24, 24]}>
              {getFilteredCourses().map((course) => (
                <Col key={course.id} xs={24} sm={12} lg={8}>
                  <CourseCard course={course} />
                </Col>
              ))}
            </Row>
          </div>
        </TabPane>

        <TabPane
          tab={
            <span>
              <BankOutlined />
              Job Opportunities
            </span>
          }
          key="jobs"
        >
          {/* Job Filters */}
          <div className={styles.filtersSection}>
            <Row gutter={[16, 16]} align="middle">
              <Col xs={24} sm={12} md={6}>
                <Select
                  placeholder="Industry"
                  value={jobFilters.industry}
                  onChange={(value) =>
                    setJobFilters({ ...jobFilters, industry: value })
                  }
                  size="large"
                  style={{ width: "100%" }}
                >
                  <Option value="all">All Industries</Option>
                  <Option value="Technology">Technology</Option>
                  <Option value="Startup">Startup</Option>
                  <Option value="Data Science">Data Science</Option>
                  <Option value="AI/ML">AI/ML</Option>
                  <Option value="Cloud Computing">Cloud Computing</Option>
                  <Option value="Cybersecurity">Cybersecurity</Option>
                  <Option value="Fintech">Fintech</Option>
                </Select>
              </Col>
              <Col xs={24} sm={12} md={6}>
                <Select
                  placeholder="Experience Level"
                  value={jobFilters.experienceLevel}
                  onChange={(value) =>
                    setJobFilters({ ...jobFilters, experienceLevel: value })
                  }
                  size="large"
                  style={{ width: "100%" }}
                >
                  <Option value="all">All Levels</Option>
                  <Option value="entry">Entry Level</Option>
                  <Option value="mid">Mid Level</Option>
                  <Option value="senior">Senior Level</Option>
                  <Option value="executive">Executive</Option>
                </Select>
              </Col>
              <Col xs={24} sm={12} md={6}>
                <Select
                  placeholder="Job Type"
                  value={jobFilters.jobType}
                  onChange={(value) =>
                    setJobFilters({ ...jobFilters, jobType: value })
                  }
                  size="large"
                  style={{ width: "100%" }}
                >
                  <Option value="all">All Types</Option>
                  <Option value="Full-time">Full-time</Option>
                  <Option value="Part-time">Part-time</Option>
                  <Option value="Contract">Contract</Option>
                  <Option value="remote">Remote Only</Option>
                  <Option value="hybrid">Hybrid</Option>
                </Select>
              </Col>
              <Col xs={24} sm={12} md={6}>
                <Button
                  icon={<SearchOutlined />}
                  size="large"
                  onClick={() => setShowJobFilters(!showJobFilters)}
                >
                  {showJobFilters ? "Hide" : "More"} Filters
                </Button>
              </Col>
            </Row>
          </div>

          {/* Recommended Jobs */}
          {userProfile && recommendedJobs.length > 0 && (
            <div className={styles.section}>
              <div className={styles.sectionHeader}>
                <Title level={2} className={styles.sectionTitle}>
                  <TrophyOutlined /> Recommended for You
                </Title>
                <Text type="secondary">
                  Based on your skills, learning goals, and preferences
                </Text>
              </div>

              <Row gutter={[24, 24]}>
                {recommendedJobs.map((job) => (
                  <Col key={job.id} xs={24} sm={12} lg={8}>
                    <JobCard job={job} />
                  </Col>
                ))}
              </Row>
            </div>
          )}

          {/* All Jobs */}
          <div className={styles.section}>
            <div className={styles.sectionHeader}>
              <Title level={2} className={styles.sectionTitle}>
                <BankOutlined />{" "}
                {jobFilters.industry !== "all" ||
                jobFilters.experienceLevel !== "all" ||
                jobFilters.jobType !== "all"
                  ? "Filtered"
                  : "All"}{" "}
                Jobs
              </Title>
              <Text type="secondary">
                {getFilteredJobs().length} opportunities available
              </Text>
            </div>

            <Row gutter={[24, 24]}>
              {getFilteredJobs().map((job) => (
                <Col key={job.id} xs={24} sm={12} lg={8}>
                  <JobCard job={job} />
                </Col>
              ))}
            </Row>
          </div>
        </TabPane>
      </Tabs>
    </div>
  );
};

export default Dashboard;
