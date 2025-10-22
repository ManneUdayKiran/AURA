import { createWorker } from "tesseract.js";

// Types for multi-modal processing
export interface VoiceInput {
  audioBlob: Blob;
  transcript?: string;
  confidence?: number;
}

export interface ImageInput {
  file: File;
  preview?: string;
  extractedText?: string;
  confidence?: number;
}

export interface MultiModalInput {
  image?: ImageInput;
  voice?: VoiceInput;
  text?: string;
  timestamp: Date;
}

export interface ExtractedEntity {
  type: "date" | "time" | "person" | "task" | "location" | "event" | "deadline";
  value: string;
  confidence: number;
  source: "image" | "voice" | "text";
  context?: string;
}

export interface DocumentType {
  type:
    | "meeting_agenda"
    | "assignment"
    | "schedule"
    | "email"
    | "todo_list"
    | "calendar"
    | "unknown";
  confidence: number;
  indicators: string[];
}

export interface ProcessedMultiModal {
  originalInput: MultiModalInput;
  documentType: DocumentType;
  extractedEntities: ExtractedEntity[];
  suggestedActions: SuggestedAction[];
  combinedText: string;
  processingTime: number;
}

export interface SuggestedAction {
  type: "create_task" | "create_event" | "set_reminder" | "schedule_meeting";
  title: string;
  description: string;
  data: any;
  confidence: number;
  autoExecutable: boolean;
}

export class MultiModalService {
  private ocrWorker: any = null;
  private speechRecognition: SpeechRecognition | null = null;

  constructor() {
    this.initializeSpeechRecognition();
  }

  // Initialize OCR worker
  private async initializeOCR() {
    if (!this.ocrWorker) {
      this.ocrWorker = await createWorker("eng");
    }
    return this.ocrWorker;
  }

  // Initialize speech recognition
  private initializeSpeechRecognition() {
    if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
      const SpeechRecognition =
        (window as any).SpeechRecognition ||
        (window as any).webkitSpeechRecognition;
      this.speechRecognition = new SpeechRecognition();
      this.speechRecognition.continuous = false;
      this.speechRecognition.interimResults = false;
      this.speechRecognition.lang = "en-US";
    }
  }

  // Process image with OCR
  async processImage(file: File): Promise<ImageInput> {
    const startTime = Date.now();

    try {
      const preview = URL.createObjectURL(file);
      const worker = await this.initializeOCR();

      const {
        data: { text, confidence },
      } = await worker.recognize(file);

      return {
        file,
        preview,
        extractedText: text.trim(),
        confidence: confidence / 100, // Convert to 0-1 range
      };
    } catch (error) {
      console.error("OCR processing failed:", error);
      return {
        file,
        preview: URL.createObjectURL(file),
        extractedText: "",
        confidence: 0,
      };
    }
  }

  // Process voice input (live transcription)
  async processVoiceLive(): Promise<VoiceInput> {
    return new Promise((resolve, reject) => {
      if (!this.speechRecognition) {
        reject(new Error("Speech recognition not supported"));
        return;
      }

      this.speechRecognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        const confidence = event.results[0][0].confidence || 0.8;

        resolve({
          audioBlob: new Blob(), // Empty blob for live transcription
          transcript,
          confidence,
        });
      };

      this.speechRecognition.onerror = (error) => {
        console.error("Speech recognition error:", error);
        reject(new Error("Speech recognition failed"));
      };

      this.speechRecognition.onend = () => {
        // Auto-resolve with empty if no results
        setTimeout(() => {
          resolve({
            audioBlob: new Blob(),
            transcript: "",
            confidence: 0,
          });
        }, 1000);
      };

      try {
        this.speechRecognition.start();
      } catch (error) {
        reject(new Error("Failed to start speech recognition"));
      }
    });
  }

  // Process recorded audio blob (simplified - just return the blob)
  async processVoice(audioBlob: Blob): Promise<VoiceInput> {
    // For now, we'll return the blob without transcription
    // In a real app, you'd send this to a transcription service
    return {
      audioBlob,
      transcript:
        "Voice recording captured (transcription requires live speech recognition)",
      confidence: 0.5,
    };
  }

  // Process multi-modal input
  async processMultiModal(
    input: MultiModalInput
  ): Promise<ProcessedMultiModal> {
    const startTime = Date.now();

    // Combine all text sources
    const combinedText = this.combineTextSources(input);

    // Determine document type
    const documentType = this.classifyDocument(combinedText);

    // Extract entities
    const extractedEntities = this.extractEntities(input, combinedText);

    // Generate suggested actions
    const suggestedActions = this.generateSuggestedActions(
      documentType,
      extractedEntities,
      combinedText
    );

    const processingTime = Date.now() - startTime;

    return {
      originalInput: input,
      documentType,
      extractedEntities,
      suggestedActions,
      combinedText,
      processingTime,
    };
  }

  // Combine text from all sources
  private combineTextSources(input: MultiModalInput): string {
    const textParts: string[] = [];

    if (input.image?.extractedText) {
      textParts.push(`[FROM IMAGE]: ${input.image.extractedText}`);
    }

    if (input.voice?.transcript) {
      textParts.push(`[FROM VOICE]: ${input.voice.transcript}`);
    }

    if (input.text) {
      textParts.push(`[FROM TEXT]: ${input.text}`);
    }

    return textParts.join("\n\n");
  }

  // Classify document type based on content
  private classifyDocument(combinedText: string): DocumentType {
    const text = combinedText.toLowerCase();

    // Meeting agenda indicators
    const meetingIndicators = [
      "agenda",
      "meeting",
      "attendees",
      "participants",
      "discussion",
      "action items",
    ];
    const meetingMatches = meetingIndicators.filter((indicator) =>
      text.includes(indicator)
    );

    // Assignment indicators
    const assignmentIndicators = [
      "assignment",
      "homework",
      "due date",
      "submit",
      "deadline",
      "grade",
    ];
    const assignmentMatches = assignmentIndicators.filter((indicator) =>
      text.includes(indicator)
    );

    // Schedule indicators
    const scheduleIndicators = [
      "schedule",
      "timetable",
      "class",
      "time",
      "room",
      "location",
    ];
    const scheduleMatches = scheduleIndicators.filter((indicator) =>
      text.includes(indicator)
    );

    // Email indicators
    const emailIndicators = [
      "from:",
      "to:",
      "subject:",
      "dear",
      "regards",
      "sent:",
      "received:",
    ];
    const emailMatches = emailIndicators.filter((indicator) =>
      text.includes(indicator)
    );

    // Determine best match
    const candidates = [
      {
        type: "meeting_agenda" as const,
        matches: meetingMatches,
        indicators: meetingIndicators,
      },
      {
        type: "assignment" as const,
        matches: assignmentMatches,
        indicators: assignmentIndicators,
      },
      {
        type: "schedule" as const,
        matches: scheduleMatches,
        indicators: scheduleIndicators,
      },
      {
        type: "email" as const,
        matches: emailMatches,
        indicators: emailIndicators,
      },
    ];

    const bestMatch = candidates.reduce((best, current) =>
      current.matches.length > best.matches.length ? current : best
    );

    if (bestMatch.matches.length === 0) {
      return {
        type: "unknown",
        confidence: 0,
        indicators: [],
      };
    }

    return {
      type: bestMatch.type,
      confidence: Math.min(
        bestMatch.matches.length / bestMatch.indicators.length,
        1
      ),
      indicators: bestMatch.matches,
    };
  }

  // Extract entities from combined text
  private extractEntities(
    input: MultiModalInput,
    combinedText: string
  ): ExtractedEntity[] {
    const entities: ExtractedEntity[] = [];

    // Extract dates
    const datePatterns = [
      /\b(\d{1,2}[-\/]\d{1,2}[-\/]\d{2,4})\b/g,
      /\b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}(?:st|nd|rd|th)?\s*,?\s*\d{4}?\b/gi,
      /\b(tomorrow|today|next week|next month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b/gi,
    ];

    datePatterns.forEach((pattern) => {
      const matches = combinedText.match(pattern) || [];
      matches.forEach((match) => {
        entities.push({
          type: "date",
          value: match.trim(),
          confidence: 0.8,
          source: this.determineSource(match, input),
          context: this.getContext(match, combinedText),
        });
      });
    });

    // Extract times
    const timePattern = /\b(\d{1,2}):(\d{2})\s*(am|pm)?\b/gi;
    const timeMatches = combinedText.match(timePattern) || [];
    timeMatches.forEach((match) => {
      entities.push({
        type: "time",
        value: match.trim(),
        confidence: 0.9,
        source: this.determineSource(match, input),
        context: this.getContext(match, combinedText),
      });
    });

    // Extract people (names in meeting contexts)
    const namePattern = /\b([A-Z][a-z]+ [A-Z][a-z]+)\b/g;
    const nameMatches = combinedText.match(namePattern) || [];
    nameMatches.forEach((match) => {
      if (!this.isCommonWord(match)) {
        entities.push({
          type: "person",
          value: match.trim(),
          confidence: 0.6,
          source: this.determineSource(match, input),
          context: this.getContext(match, combinedText),
        });
      }
    });

    // Extract tasks (action verbs + objects)
    const taskPattern =
      /\b(complete|finish|submit|prepare|review|create|schedule|call|email|meet with|attend)\s+([^.!?\n]+)/gi;
    const taskMatches = combinedText.match(taskPattern) || [];
    taskMatches.forEach((match) => {
      entities.push({
        type: "task",
        value: match.trim(),
        confidence: 0.7,
        source: this.determineSource(match, input),
        context: this.getContext(match, combinedText),
      });
    });

    return entities;
  }

  // Generate suggested actions based on extracted entities and document type
  private generateSuggestedActions(
    documentType: DocumentType,
    entities: ExtractedEntity[],
    combinedText: string
  ): SuggestedAction[] {
    const actions: SuggestedAction[] = [];

    const dates = entities.filter((e) => e.type === "date");
    const times = entities.filter((e) => e.type === "time");
    const tasks = entities.filter((e) => e.type === "task");
    const people = entities.filter((e) => e.type === "person");

    // Meeting agenda processing
    if (documentType.type === "meeting_agenda" && dates.length > 0) {
      actions.push({
        type: "create_event",
        title: "Schedule Meeting",
        description: `Create calendar event for meeting on ${dates[0].value}${
          times.length > 0 ? ` at ${times[0].value}` : ""
        }`,
        data: {
          title: "Meeting",
          date: dates[0].value,
          time: times[0]?.value || "09:00",
          attendees: people.map((p) => p.value),
          description: combinedText.substring(0, 200) + "...",
        },
        confidence: 0.8,
        autoExecutable: dates.length > 0 && times.length > 0,
      });
    }

    // Assignment processing
    if (documentType.type === "assignment" && dates.length > 0) {
      actions.push({
        type: "create_task",
        title: "Create Assignment Task",
        description: `Create task for assignment due ${dates[0].value}`,
        data: {
          title: this.extractAssignmentTitle(combinedText),
          dueDate: dates[0].value,
          priority: "high",
          description: combinedText.substring(0, 300),
        },
        confidence: 0.9,
        autoExecutable: true,
      });

      // Add reminder
      actions.push({
        type: "set_reminder",
        title: "Set Assignment Reminder",
        description: `Set reminder 1 day before assignment due date`,
        data: {
          title: `Assignment Due Tomorrow: ${this.extractAssignmentTitle(
            combinedText
          )}`,
          reminderDate: this.calculateReminderDate(dates[0].value, -1),
          type: "assignment_due",
        },
        confidence: 0.8,
        autoExecutable: true,
      });
    }

    // Task extraction from any document
    tasks.forEach((task) => {
      actions.push({
        type: "create_task",
        title: "Create Task",
        description: `Create task: ${task.value}`,
        data: {
          title: task.value,
          priority: "medium",
          dueDate: dates[0]?.value || this.getDefaultDueDate(),
          description: `Extracted from document: ${task.context || ""}`,
        },
        confidence: task.confidence,
        autoExecutable: task.confidence > 0.7,
      });
    });

    return actions;
  }

  // Helper methods
  private determineSource(
    match: string,
    input: MultiModalInput
  ): "image" | "voice" | "text" {
    if (input.image?.extractedText?.includes(match)) return "image";
    if (input.voice?.transcript?.includes(match)) return "voice";
    return "text";
  }

  private getContext(match: string, text: string): string {
    const index = text.indexOf(match);
    const start = Math.max(0, index - 50);
    const end = Math.min(text.length, index + match.length + 50);
    return text.substring(start, end);
  }

  private isCommonWord(word: string): boolean {
    const commonWords = [
      "The",
      "And",
      "But",
      "For",
      "Are",
      "This",
      "That",
      "With",
      "Have",
      "Will",
    ];
    return commonWords.includes(word);
  }

  private extractAssignmentTitle(text: string): string {
    // Try to extract assignment title from common patterns
    const patterns = [
      /assignment[:\s]+([^.\n]+)/i,
      /homework[:\s]+([^.\n]+)/i,
      /project[:\s]+([^.\n]+)/i,
    ];

    for (const pattern of patterns) {
      const match = text.match(pattern);
      if (match) {
        return match[1].trim();
      }
    }

    return "Assignment";
  }

  private calculateReminderDate(
    dueDateStr: string,
    daysBefore: number
  ): string {
    // Simple date calculation - in real app, use proper date library
    const dueDate = new Date(dueDateStr);
    dueDate.setDate(dueDate.getDate() + daysBefore);
    return dueDate.toISOString().split("T")[0];
  }

  private getDefaultDueDate(): string {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    return tomorrow.toISOString().split("T")[0];
  }

  // Cleanup resources
  async cleanup() {
    if (this.ocrWorker) {
      await this.ocrWorker.terminate();
      this.ocrWorker = null;
    }

    if (this.speechRecognition) {
      this.speechRecognition.abort();
    }
  }
}

// Singleton instance
export const multiModalService = new MultiModalService();
