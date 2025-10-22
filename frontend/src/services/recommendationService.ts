import api from "./api";

export interface SkillGapAnalysis {
  matching_skills: string[];
  missing_skills: string[];
  required_skills: string[];
  gap_percentage: number;
  skill_match_count: number;
  total_required: number;
}

export interface JobRecommendation {
  id: string;
  title: string;
  company: string;
  location: string;
  description: string;
  required_skills: string[];
  url: string;
  match_score: number;
  matching_skills: string[];
  missing_skills: string[];
}

export interface CourseRecommendation {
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
  fills_skill_gap?: string;
}

export interface RecommendationsResponse {
  skill_gap_analysis: SkillGapAnalysis | null;
  job_recommendations: JobRecommendation[];
  course_recommendations: CourseRecommendation[];
  fallback_mode: boolean;
  message?: string;
}

const recommendationService = {
  /**
   * Get personalized job and course recommendations based on user profile and resume
   */
  async getRecommendations(): Promise<RecommendationsResponse> {
    const response = await api.get("/user-profile/recommendations");
    return response.data;
  },

  /**
   * Upload resume file
   */
  async uploadResume(
    file: File
  ): Promise<{ success: boolean; file_name: string }> {
    const formData = new FormData();
    formData.append("file", file);
    const response = await api.post("/user-profile/resume/upload", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  /**
   * Get resume upload status
   */
  async getResumeStatus(): Promise<{ uploaded: boolean; file_name?: string }> {
    const response = await api.get("/user-profile/resume/status");
    return response.data;
  },
};

export default recommendationService;
