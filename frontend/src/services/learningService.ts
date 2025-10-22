import axios from "axios";

const API_BASE_URL = "http://localhost:8000/api/v1";

export interface Course {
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

export interface Job {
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

export interface UserProfile {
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

export interface RecommendationRequest {
  userRole: string;
  skills: string[];
  experience: string;
  interests: string[];
}

export interface CourseRecommendationResponse {
  courses: Course[];
  matchScore: number;
  reasons: string[];
}

export interface JobRecommendationResponse {
  jobs: Job[];
  matchScore: number;
  reasons: string[];
}

class LearningService {
  private getAuthHeaders() {
    const token = localStorage.getItem("token");
    return {
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
    };
  }

  // Course Management
  async getAllCourses(): Promise<Course[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/courses`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching courses:", error);
      throw error;
    }
  }

  async getCoursesByCategory(category: string): Promise<Course[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/courses/category/${category}`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching courses by category:", error);
      throw error;
    }
  }

  async getPopularCourses(): Promise<Course[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/courses/popular`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching popular courses:", error);
      throw error;
    }
  }

  async getTrendingCourses(): Promise<Course[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/courses/trending`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching trending courses:", error);
      throw error;
    }
  }

  async searchCourses(query: string): Promise<Course[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/courses/search?q=${encodeURIComponent(
          query
        )}`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error searching courses:", error);
      throw error;
    }
  }

  async getRecommendedCourses(
    userProfile: RecommendationRequest
  ): Promise<CourseRecommendationResponse> {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/learning/courses/recommend`,
        userProfile,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching course recommendations:", error);
      throw error;
    }
  }

  // Job Management
  async getAllJobs(): Promise<Job[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/jobs`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching jobs:", error);
      throw error;
    }
  }

  async getFeaturedJobs(): Promise<Job[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/jobs/featured`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching featured jobs:", error);
      throw error;
    }
  }

  async searchJobs(
    query: string,
    location?: string,
    type?: string
  ): Promise<Job[]> {
    try {
      const params = new URLSearchParams();
      if (query) params.append("q", query);
      if (location) params.append("location", location);
      if (type) params.append("type", type);

      const response = await axios.get(
        `${API_BASE_URL}/learning/jobs/search?${params.toString()}`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error searching jobs:", error);
      throw error;
    }
  }

  async getRecommendedJobs(
    userProfile: RecommendationRequest
  ): Promise<JobRecommendationResponse> {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/learning/jobs/recommend`,
        userProfile,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching job recommendations:", error);
      throw error;
    }
  }

  // User Profile Management
  async getUserProfile(): Promise<UserProfile> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/profile`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching user profile:", error);
      throw error;
    }
  }

  async updateUserProfile(profile: Partial<UserProfile>): Promise<UserProfile> {
    try {
      const response = await axios.put(
        `${API_BASE_URL}/learning/profile`,
        profile,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error updating user profile:", error);
      throw error;
    }
  }

  // Course Enrollment
  async enrollInCourse(
    courseId: string
  ): Promise<{ success: boolean; message: string }> {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/learning/courses/${courseId}/enroll`,
        {},
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error enrolling in course:", error);
      throw error;
    }
  }

  async getEnrolledCourses(): Promise<Course[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/courses/enrolled`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching enrolled courses:", error);
      throw error;
    }
  }

  // Job Application
  async applyToJob(
    jobId: string,
    applicationData: any
  ): Promise<{ success: boolean; message: string }> {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/learning/jobs/${jobId}/apply`,
        applicationData,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error applying to job:", error);
      throw error;
    }
  }

  async getJobApplications(): Promise<any[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/jobs/applications`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching job applications:", error);
      throw error;
    }
  }

  // Advanced Job Matching
  async getJobsByIndustry(industry: string): Promise<Job[]> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/jobs/industry/${encodeURIComponent(
          industry
        )}`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching jobs by industry:", error);
      throw error;
    }
  }

  async getSmartJobRecommendations(
    currentSkills: string[],
    learningGoals: string[],
    industries: string[],
    filters?: {
      experienceLevel?: string;
      salaryRange?: { min: number; max: number };
      location?: string;
      remotePreference?: string;
    }
  ): Promise<JobRecommendationResponse> {
    try {
      const requestData = {
        currentSkills,
        learningGoals,
        industries,
        ...filters,
      };

      const response = await axios.post(
        `${API_BASE_URL}/learning/jobs/smart-recommend`,
        requestData,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching smart job recommendations:", error);
      throw error;
    }
  }

  // Client-side job matching algorithm (fallback)
  calculateJobMatch(
    job: Job,
    userProfile: UserProfile
  ): { score: number; reasons: string[] } {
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
  }

  // Industry categories
  getIndustryCategories(): string[] {
    return [
      "Technology",
      "Healthcare",
      "Finance",
      "E-commerce",
      "Gaming",
      "Education",
      "Fintech",
      "AI/ML",
      "Blockchain",
      "Cybersecurity",
      "Cloud Computing",
      "DevOps",
      "Data Science",
      "Mobile Development",
      "Web Development",
      "Enterprise Software",
      "Startup",
      "Consulting",
      "Media & Entertainment",
      "SaaS",
    ];
  }

  // Analytics
  async getLearningAnalytics(): Promise<any> {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/learning/analytics`,
        this.getAuthHeaders()
      );
      return response.data;
    } catch (error) {
      console.error("Error fetching learning analytics:", error);
      throw error;
    }
  }

  // Utility methods
  getCategoryIcon(category: string): string {
    const icons: { [key: string]: string } = {
      Programming: "💻",
      "Web Development": "🌐",
      "Data Science": "📊",
      "Cloud Computing": "☁️",
      "Mobile Development": "📱",
      Security: "🔒",
      "AI/ML": "🤖",
      DevOps: "⚙️",
      "UI/UX": "🎨",
      Database: "🗄️",
    };
    return icons[category] || "📚";
  }

  getLevelColor(level: string): string {
    const colors: { [key: string]: string } = {
      Beginner: "#52c41a",
      Intermediate: "#1890ff",
      Advanced: "#722ed1",
    };
    return colors[level] || "#666";
  }

  formatPrice(price: number): string {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
    }).format(price);
  }

  formatSalary(salary: string): string {
    return salary;
  }

  getJobTypeColor(type: string): string {
    const colors: { [key: string]: string } = {
      "Full-time": "#52c41a",
      "Part-time": "#1890ff",
      Contract: "#fa8c16",
      Remote: "#722ed1",
    };
    return colors[type] || "#666";
  }
}

export const learningService = new LearningService();
