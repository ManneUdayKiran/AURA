import api from "./api";

export interface Course {
  id: string;
  name: string;
  description: string;
  url: string;
  image_url?: string;
  workload?: string;
  partner: string;
  type: string;
  certificates?: string[];
  source: string;
  recommended_at: string;
}

export interface CourseRecommendationRequest {
  user_interests: string[];
  career_goal?: string;
  skill_level?: "beginner" | "intermediate" | "advanced";
}

class CourseService {
  /**
   * Search for courses based on a query
   */
  async searchCourses(query: string, limit: number = 10): Promise<Course[]> {
    try {
      const response = await api.get("/courses/search", {
        params: { query, limit },
      });
      return response.data;
    } catch (error) {
      console.error("Error searching courses:", error);
      return [];
    }
  }

  /**
   * Get personalized course recommendations
   */
  async getRecommendations(
    request: CourseRecommendationRequest
  ): Promise<Course[]> {
    try {
      const response = await api.post("/courses/recommendations", request);
      return response.data;
    } catch (error) {
      console.error("Error getting recommendations:", error);
      return [];
    }
  }

  /**
   * Get trending courses
   */
  async getTrendingCourses(category?: string): Promise<Course[]> {
    try {
      const response = await api.get("/courses/trending", {
        params: category ? { category } : {},
      });
      return response.data;
    } catch (error) {
      console.error("Error getting trending courses:", error);
      return [];
    }
  }

  /**
   * Auto-recommend courses based on a user's query
   * Perfect for AI assistant integration
   */
  async autoRecommend(query: string, limit: number = 5): Promise<Course[]> {
    try {
      const response = await api.get("/courses/auto-recommend", {
        params: { query, limit },
      });
      return response.data;
    } catch (error) {
      console.error("Error auto-recommending courses:", error);
      return [];
    }
  }

  /**
   * Extract keywords from user query to find relevant courses
   */
  extractKeywords(query: string): string[] {
    const learningKeywords = [
      "learn",
      "course",
      "study",
      "tutorial",
      "training",
      "teach",
      "education",
      "how to",
      "guide",
      "beginner",
      "advanced",
      "master",
      "certification",
    ];

    const queryLower = query.toLowerCase();

    // Check if query contains learning-related keywords
    const hasLearningIntent = learningKeywords.some((keyword) =>
      queryLower.includes(keyword)
    );

    if (hasLearningIntent) {
      // Extract main topics (remove common words)
      const commonWords = [
        "i",
        "want",
        "to",
        "how",
        "do",
        "can",
        "the",
        "a",
        "an",
        "is",
        "are",
        "learn",
        "about",
      ];
      const words = queryLower
        .split(/\s+/)
        .filter((word) => word.length > 2 && !commonWords.includes(word));

      return words;
    }

    return [];
  }

  /**
   * Check if a query should trigger course recommendations
   */
  shouldRecommendCourses(query: string): boolean {
    const learningKeywords = [
      "learn",
      "course",
      "study",
      "tutorial",
      "training",
      "teach",
      "education",
      "how to",
      "guide",
      "beginner",
      "certification",
      "career",
      "skill",
    ];

    const queryLower = query.toLowerCase();
    return learningKeywords.some((keyword) => queryLower.includes(keyword));
  }
}

export const courseService = new CourseService();
