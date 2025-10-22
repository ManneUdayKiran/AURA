/**
 * AI Tutor Service - Handles educational assistance and problem-solving
 */

import api from "./api";

export interface TutorSession {
  id: string;
  subject: string;
  topic: string;
  difficulty: "beginner" | "intermediate" | "advanced";
  startedAt: Date;
  lastActivity: Date;
  totalTime: number; // in minutes
  problemsSolved: number;
  correctAnswers: number;
  currentStreak: number;
}

export interface Problem {
  id: string;
  type: "math" | "science" | "programming" | "language" | "general";
  subject: string;
  topic: string;
  difficulty: "easy" | "medium" | "hard";
  content: string;
  imageUrl?: string;
  expectedSolution?: string;
  hints: string[];
  explanation: string;
  relatedConcepts: string[];
}

export interface SolutionStep {
  step: number;
  description: string;
  formula?: string;
  reasoning: string;
  visualization?: string;
}

export interface ProblemSolution {
  steps: SolutionStep[];
  finalAnswer: string;
  alternativeMethods: string[];
  commonMistakes: string[];
  practiceProblems: string[];
  difficulty: string;
  estimatedTime: number;
}

export interface LearningProgress {
  subject: string;
  topic: string;
  masteryLevel: number; // 0-100
  problemsSolved: number;
  averageAccuracy: number;
  timeSpent: number;
  strongAreas: string[];
  improvementAreas: string[];
  nextRecommendations: string[];
}

class AITutorService {
  private baseUrl = "/tutor";

  /**
   * Start a new tutoring session
   */
  async startSession(
    subject: string,
    topic?: string,
    difficulty?: string
  ): Promise<TutorSession> {
    try {
      const response = await api.post(`${this.baseUrl}/session/start`, {
        subject,
        topic,
        difficulty,
      });

      return {
        ...response.data,
        startedAt: new Date(response.data.startedAt),
        lastActivity: new Date(response.data.lastActivity),
      };
    } catch (error) {
      console.error("Failed to start tutor session:", error);
      throw new Error("Failed to start tutoring session");
    }
  }

  /**
   * Explain a problem step by step
   */
  async explainProblem(
    problemText: string,
    options?: {
      subject?: string;
      includeVisualization?: boolean;
      explanationStyle?: "simple" | "detailed" | "conceptual";
      learningLevel?: "beginner" | "intermediate" | "advanced";
    }
  ): Promise<ProblemSolution> {
    try {
      const response = await api.post(`${this.baseUrl}/explain`, {
        problem: problemText,
        options,
      });
      return response.data;
    } catch (error) {
      console.error("Problem explanation failed:", error);
      throw new Error("Failed to explain problem");
    }
  }

  /**
   * Upload and solve a problem from image
   */
  async solveProblemFromImage(
    imageFile: File,
    context?: {
      subject?: string;
      expectedType?: string;
    }
  ): Promise<{
    extractedText: string;
    solution: ProblemSolution;
    confidence: number;
  }> {
    const formData = new FormData();
    formData.append("image", imageFile);

    if (context) {
      formData.append("context", JSON.stringify(context));
    }

    try {
      const response = await api.post(`${this.baseUrl}/solve-image`, formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });
      return response.data;
    } catch (error) {
      console.error("Image problem solving failed:", error);
      throw new Error("Failed to solve problem from image");
    }
  }

  /**
   * Get personalized practice problems
   */
  async getPracticeProblems(
    subject: string,
    options?: {
      topic?: string;
      difficulty?: string;
      count?: number;
      focusAreas?: string[];
    }
  ): Promise<Problem[]> {
    try {
      const response = await api.post(`${this.baseUrl}/practice-problems`, {
        subject,
        ...options,
      });
      return response.data;
    } catch (error) {
      console.error("Failed to get practice problems:", error);
      throw new Error("Failed to get practice problems");
    }
  }

  /**
   * Submit answer and get feedback
   */
  async submitAnswer(
    problemId: string,
    answer: string,
    workShown?: string
  ): Promise<{
    correct: boolean;
    feedback: string;
    correctAnswer?: string;
    explanation: string;
    hints: string[];
    score: number;
    nextProblem?: Problem;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/submit-answer`, {
        problemId,
        answer,
        workShown,
      });
      return response.data;
    } catch (error) {
      console.error("Answer submission failed:", error);
      throw new Error("Failed to submit answer");
    }
  }

  /**
   * Ask follow-up questions about a concept
   */
  async askQuestion(
    question: string,
    context?: {
      subject?: string;
      relatedProblem?: string;
      sessionId?: string;
    }
  ): Promise<{
    answer: string;
    relatedConcepts: string[];
    examples: string[];
    furtherReading: string[];
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/ask`, {
        question,
        context,
      });
      return response.data;
    } catch (error) {
      console.error("Question asking failed:", error);
      throw new Error("Failed to get answer");
    }
  }

  /**
   * Get learning progress and analytics
   */
  async getLearningProgress(subject?: string): Promise<LearningProgress[]> {
    try {
      const params = subject ? { subject } : {};
      const response = await api.get(`${this.baseUrl}/progress`, { params });
      return response.data;
    } catch (error) {
      console.error("Failed to get learning progress:", error);
      throw new Error("Failed to get learning progress");
    }
  }

  /**
   * Generate study plan based on goals and current level
   */
  async generateStudyPlan(goals: {
    subject: string;
    targetLevel: string;
    timeframe: string; // e.g., "2 weeks", "1 month"
    studyHoursPerDay: number;
    focusAreas?: string[];
    examDate?: string;
  }): Promise<{
    plan: Array<{
      week: number;
      topics: string[];
      goals: string[];
      estimatedHours: number;
      milestones: string[];
    }>;
    dailySchedule: Array<{
      day: string;
      sessions: Array<{
        time: string;
        duration: number;
        activity: string;
        topic: string;
      }>;
    }>;
    resources: Array<{
      type: "video" | "article" | "practice" | "book";
      title: string;
      url?: string;
      description: string;
    }>;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/study-plan`, goals);
      return response.data;
    } catch (error) {
      console.error("Study plan generation failed:", error);
      throw new Error("Failed to generate study plan");
    }
  }

  /**
   * Get concept explanations with multiple perspectives
   */
  async explainConcept(
    concept: string,
    options?: {
      subject?: string;
      level?: "basic" | "intermediate" | "advanced";
      includeExamples?: boolean;
      includeAnalogies?: boolean;
      visualStyle?: "diagram" | "chart" | "animation";
    }
  ): Promise<{
    explanation: string;
    keyPoints: string[];
    examples: string[];
    analogies: string[];
    commonConfusions: string[];
    prerequisites: string[];
    applications: string[];
    visualAid?: string;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/explain-concept`, {
        concept,
        options,
      });
      return response.data;
    } catch (error) {
      console.error("Concept explanation failed:", error);
      throw new Error("Failed to explain concept");
    }
  }

  /**
   * Get active tutoring sessions
   */
  async getActiveSessions(): Promise<TutorSession[]> {
    try {
      const response = await api.get(`${this.baseUrl}/sessions`);
      return response.data.map((session: any) => ({
        ...session,
        startedAt: new Date(session.startedAt),
        lastActivity: new Date(session.lastActivity),
      }));
    } catch (error) {
      console.error("Failed to get active sessions:", error);
      throw new Error("Failed to get active sessions");
    }
  }

  /**
   * End tutoring session
   */
  async endSession(sessionId: string): Promise<{
    summary: {
      totalTime: number;
      problemsSolved: number;
      accuracy: number;
      topicsLearned: string[];
      nextRecommendations: string[];
    };
  }> {
    try {
      const response = await api.post(
        `${this.baseUrl}/session/${sessionId}/end`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to end session:", error);
      throw new Error("Failed to end session");
    }
  }
}

export default new AITutorService();
