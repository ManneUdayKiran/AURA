// Export all MultiModal components for easy importing
export { default as ImageUpload } from "./ImageUpload";
export { default as VoiceRecorder } from "./VoiceRecorder";
export { default as MultiModalProcessor } from "./MultiModalProcessor";
export { default as MultiModalDemo } from "./MultiModalDemo";

// Re-export types from services
export type {
  MultiModalInput,
  ProcessedMultiModal,
  ImageInput,
  VoiceInput,
  SuggestedAction,
  ExtractedEntity,
  DocumentType,
} from "../../services/multiModalService";

export type {
  MultiModalTaskData,
  AutoCreationResult,
} from "../../services/taskAutoCreationService";
