export interface User {
  id: string;
  name?: string;
  full_name?: string;
  email: string;
  avatar?: string;
  bio?: string;
  is_active?: boolean;
  role?: string;
  created_at?: string;
  updated_at?: string;
  last_login?: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterCredentials {
  name?: string;
  full_name?: string;
  email: string;
  password: string;
  confirmPassword?: string;
}

export interface Task {
  id: string;
  title: string;
  description: string;
  priority: "low" | "medium" | "high";
  status: "pending" | "in-progress" | "completed";
  dueDate: string;
  createdAt: string;
  updatedAt?: string;
}

export interface Message {
  id: string;
  type: "user" | "assistant";
  content: string;
  timestamp: Date;
  attachments?: string[];
}

export interface EnhancedMessage extends Message {
  intent?: string;
  confidence?: number;
  entities?: any;
  suggestedActions?: Array<{
    type: string;
    label: string;
    data?: any;
  }>;
  followUpQuestions?: string[];
  requiresClarification?: boolean;
}

export interface Settings {
  notifications: {
    email: boolean;
    push: boolean;
    sms: boolean;
    taskReminders: boolean;
    dailySummary: boolean;
  };
  privacy: {
    dataCollection: boolean;
    analytics: boolean;
    personalizedAds: boolean;
  };
  preferences: {
    theme: "light" | "dark" | "auto";
    language: string;
    timezone: string;
    dateFormat: string;
  };
}

export interface ChatState {
  messages: Message[];
  isLoading: boolean;
  isRecording: boolean;
}

export interface TaskState {
  tasks: Task[];
  loading: boolean;
  error: string | null;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}

export interface RootState {
  auth: AuthState;
  tasks: TaskState;
  chat: ChatState;
  settings: Settings;
}
