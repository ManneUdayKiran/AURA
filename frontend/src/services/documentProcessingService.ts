/**
 * Document Processing Service - Handles PDF, text, and document analysis
 */

import api from "./api";

export interface DocumentAnalysis {
  id: string;
  filename: string;
  fileType: string;
  fileSize: number;
  uploadedAt: Date;
  analysis: {
    summary: string;
    keyPoints: string[];
    actionItems: string[];
    topics: string[];
    difficulty?: "easy" | "medium" | "hard";
    estimatedReadTime: number;
    wordCount: number;
  };
  extractedText: string;
  tasks?: Array<{
    title: string;
    description: string;
    priority: "low" | "medium" | "high";
    estimatedDuration: number;
  }>;
}

export interface SummaryRequest {
  content: string;
  summaryType: "brief" | "detailed" | "bullet_points" | "academic";
  maxLength?: number;
  focusAreas?: string[];
}

export interface TaskExtractionRequest {
  content: string;
  context?: string;
  prioritization?: boolean;
}

class DocumentProcessingService {
  private baseUrl = "/documents";

  /**
   * Upload and analyze a document
   */
  async uploadDocument(
    file: File,
    options?: {
      generateSummary?: boolean;
      extractTasks?: boolean;
      analysisType?: string;
    }
  ): Promise<DocumentAnalysis> {
    const formData = new FormData();
    formData.append("file", file);

    if (options) {
      formData.append("options", JSON.stringify(options));
    }

    try {
      const response = await api.post(`${this.baseUrl}/upload`, formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
        timeout: 120000, // 2 minutes for large files
      });

      return {
        ...response.data,
        uploadedAt: new Date(response.data.uploadedAt),
      };
    } catch (error) {
      console.error("Document upload failed:", error);
      throw new Error("Failed to upload and analyze document");
    }
  }

  /**
   * Generate summary from text content
   */
  async generateSummary(request: SummaryRequest): Promise<{
    summary: string;
    keyPoints: string[];
    actionItems: string[];
    readingTime: number;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/summarize`, request);
      return response.data;
    } catch (error) {
      console.error("Summary generation failed:", error);
      throw new Error("Failed to generate summary");
    }
  }

  /**
   * Extract tasks and to-do items from content
   */
  async extractTasks(request: TaskExtractionRequest): Promise<{
    tasks: Array<{
      title: string;
      description: string;
      priority: "low" | "medium" | "high";
      estimatedDuration: number;
      category?: string;
      dueDate?: string;
    }>;
    categories: string[];
    totalEstimatedTime: number;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/extract-tasks`, request);
      return response.data;
    } catch (error) {
      console.error("Task extraction failed:", error);
      throw new Error("Failed to extract tasks from content");
    }
  }

  /**
   * Analyze email content
   */
  async analyzeEmail(
    emailContent: string,
    headers?: {
      from?: string;
      subject?: string;
      date?: string;
    }
  ): Promise<{
    summary: string;
    actionItems: string[];
    urgency: "low" | "medium" | "high";
    category: string;
    suggestedResponse?: string;
    followUpDate?: string;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/analyze-email`, {
        content: emailContent,
        headers,
      });
      return response.data;
    } catch (error) {
      console.error("Email analysis failed:", error);
      throw new Error("Failed to analyze email");
    }
  }

  /**
   * Get document analysis history
   */
  async getDocumentHistory(): Promise<DocumentAnalysis[]> {
    try {
      const response = await api.get(`${this.baseUrl}/history`);
      return response.data.map((doc: any) => ({
        ...doc,
        uploadedAt: new Date(doc.uploadedAt),
      }));
    } catch (error) {
      console.error("Failed to fetch document history:", error);
      throw new Error("Failed to fetch document history");
    }
  }

  /**
   * Delete document analysis
   */
  async deleteDocument(documentId: string): Promise<void> {
    try {
      await api.delete(`${this.baseUrl}/${documentId}`);
    } catch (error) {
      console.error("Failed to delete document:", error);
      throw new Error("Failed to delete document");
    }
  }

  /**
   * Re-analyze existing document with different settings
   */
  async reanalyzeDocument(
    documentId: string,
    options: {
      summaryType?: "brief" | "detailed" | "bullet_points";
      extractTasks?: boolean;
      focusAreas?: string[];
    }
  ): Promise<DocumentAnalysis> {
    try {
      const response = await api.post(
        `${this.baseUrl}/${documentId}/reanalyze`,
        options
      );
      return {
        ...response.data,
        uploadedAt: new Date(response.data.uploadedAt),
      };
    } catch (error) {
      console.error("Document reanalysis failed:", error);
      throw new Error("Failed to reanalyze document");
    }
  }

  /**
   * Extract text from various file formats
   */
  async extractText(file: File): Promise<{
    text: string;
    metadata: {
      pageCount?: number;
      wordCount: number;
      language?: string;
      encoding?: string;
    };
  }> {
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await api.post(
        `${this.baseUrl}/extract-text`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );
      return response.data;
    } catch (error) {
      console.error("Text extraction failed:", error);
      throw new Error("Failed to extract text from document");
    }
  }

  /**
   * Generate study notes from content
   */
  async generateStudyNotes(
    content: string,
    options?: {
      style?: "outline" | "flashcards" | "mind_map" | "summary";
      difficulty?: "beginner" | "intermediate" | "advanced";
      subject?: string;
    }
  ): Promise<{
    notes: string;
    flashcards?: Array<{
      question: string;
      answer: string;
      difficulty: string;
    }>;
    outline?: Array<{
      heading: string;
      points: string[];
      subheadings?: Array<{
        title: string;
        content: string[];
      }>;
    }>;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/generate-notes`, {
        content,
        options,
      });
      return response.data;
    } catch (error) {
      console.error("Study notes generation failed:", error);
      throw new Error("Failed to generate study notes");
    }
  }

  // RAG System Methods

  /**
   * Ask a question about a specific document
   */
  async askDocumentQuestion(
    docId: string,
    question: string,
    contextChunks: number = 3
  ): Promise<{
    answer: string;
    source: string;
    confidence: number;
    relevant_chunks: Array<{
      text: string;
      chunk_id: string;
      similarity_score: number;
      start_pos: number;
      end_pos: number;
    }>;
    document_filename?: string;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/ask/${docId}`, {
        question,
        context_chunks: contextChunks,
      });
      return response.data;
    } catch (error) {
      console.error("Document question failed:", error);
      throw new Error("Failed to process document question");
    }
  }

  /**
   * Chat with a document using RAG
   */
  async chatWithDocument(
    docId: string,
    message: string,
    contextChunks: number = 3
  ): Promise<{
    response: string;
    confidence: number;
    source_chunks: number;
    document_filename?: string;
    timestamp: string;
  }> {
    try {
      const response = await api.post(`${this.baseUrl}/chat/${docId}`, {
        message,
        doc_id: docId,
        context_chunks: contextChunks,
      });
      return response.data;
    } catch (error) {
      console.error("Document chat failed:", error);
      throw new Error("Failed to chat with document");
    }
  }

  /**
   * List all documents in RAG system
   */
  async listRagDocuments(): Promise<{
    documents: Array<{
      doc_id: string;
      filename: string;
      created_at: string;
      content_length: number;
      chunk_count: number;
    }>;
  }> {
    try {
      const response = await api.get(`${this.baseUrl}/rag/list`);
      return response.data;
    } catch (error) {
      console.error("Failed to list RAG documents:", error);
      throw new Error("Failed to retrieve document list");
    }
  }

  /**
   * Get document information from RAG system
   */
  async getDocumentInfo(docId: string): Promise<{
    doc_id: string;
    filename: string;
    created_at: string;
    content_length: number;
    chunk_count: number;
    metadata: Record<string, any>;
    chunks: Array<{
      chunk_id: string;
      text: string;
      start_pos: number;
      end_pos: number;
      word_count: number;
      metadata: Record<string, any>;
    }>;
  }> {
    try {
      const response = await api.get(
        `${this.baseUrl}/rag/document/${docId}/info`
      );
      return response.data;
    } catch (error) {
      console.error("Failed to get document info:", error);
      throw new Error("Failed to retrieve document information");
    }
  }

  /**
   * Generate RAG-based document summary
   */
  async generateRagSummary(
    docId: string,
    summaryType: "brief" | "comprehensive" | "key_points" = "comprehensive"
  ): Promise<{
    summary: string;
    document_filename: string;
    summary_type: string;
    generated_at: string;
  }> {
    try {
      const response = await api.post(
        `${this.baseUrl}/rag/summarize/${docId}?summary_type=${summaryType}`
      );
      return response.data;
    } catch (error) {
      console.error("RAG summary generation failed:", error);
      throw new Error("Failed to generate document summary");
    }
  }
}

export default new DocumentProcessingService();
