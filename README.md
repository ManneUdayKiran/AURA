# AURA — AI Unified Responsive Assistant

An intelligent, context-aware, multi-modal personal assistant designed to improve productivity, learning, and career planning for students and professionals. Built with **React 18 + TypeScript + Vite** on the frontend and **FastAPI + MongoDB** on the backend.

## Overview

AURA unifies task management, conversational AI, RAG-powered document Q&A, an interactive AI tutor, smart reminders, Google Calendar sync, and resume-driven career/course recommendations inside a single workspace.

- **Conversational AI with Fallbacks**: Primary LLM responses via **Groq** (`openai/gpt-oss-20b`), automatic **OpenAI** (`gpt-3.5-turbo`) fallback, and an offline local assistant fallback when no API keys are configured.
- **Knowledge Hub (RAG + AI Tutor)**: Upload documents or web URLs for TF-IDF + Groq (`llama-3.1-8b-instant`) Q&A persisted in MongoDB, plus step-by-step problem solving with SymPy, Wolfram Alpha, and OCR.
- **Productivity & Integrations**: Natural-language task and event extraction, Google Calendar OAuth 2.0 sync, scheduled SMTP email summaries, and Twilio SMS reminders.

## Key Features

### Conversational AI & Multi-Modal Assistant (`/ai-assistant`, `/chat`)
- **Intelligent Chat (`/api/v1/chat/intelligent`)**: Context-aware conversations with conversation memory (last 10 messages stored in MongoDB and synced in the client).
- **Intent & Entity Extraction**: Automatically detects task creation (`TaskExtractionService`) and calendar event requests (`EventExtractionService`) from natural language.
- **Multi-Modal Input**: Voice recording (`VoiceRecorder`) and image upload with client-side OCR (`tesseract.js` in `MultiModalProcessor`) to turn screenshots or notes into suggested actions.
- **Inline Course Suggestions**: Automatically surfaces relevant courses based on user queries.

### Knowledge Hub — RAG Document Processor (`/knowledge-hub`)
- **File & URL Ingestion**: Upload `.pdf`, `.docx`, `.doc`, and `.txt` files (`PyPDF2`, `docx2txt`) or extract article content from web URLs (`BeautifulSoup4`).
- **Persistent Vector Retrieval**: Chunks text and builds TF-IDF vectors (`scikit-learn`, `nltk`), persisting documents and serialized vectors in MongoDB (`aura_documents` database).
- **Document Chat & Q&A**: Ask targeted or summary questions against uploaded documents using Groq (`llama-3.1-8b-instant`).

### AI Tutor & Math Solver (`/ai-tutor`)
- **Guided Tutoring Sessions**: Subject-specific sessions (`math`, `science`, `programming`, `language`, `general`) with configurable explanation styles (`simple`, `detailed`, `conceptual`) and progress tracking.
- **Step-by-Step Explanations & Practice**: Generates step-by-step solutions, practice problems, and evaluates submitted answers.
- **Image Problem Solving**: Extracts equations/problems from uploaded images (`pytesseract`, Pillow) and solves them using SymPy, Wolfram Alpha (`WOLFRAME_APP_ID`), or AI fallback.

### Task Management & Automated Notifications (`/tasks`)
- **Full Task Lifecycle**: Create, update, delete, search, and filter tasks by status, priority, overdue state, or upcoming window, plus active-task tracking and pattern analytics.
- **Natural Language Task Creation**: Parse free-text prompts into structured tasks (`/api/v1/tasks/parse-natural-language`, `/create-from-natural-language`).
- **Automated Reminders & Digests**: Background schedulers (`TaskScheduler` and `ScheduledNotificationService`) dispatch daily email summaries (SMTP/Jinja2) and SMS alerts for high-priority or overdue tasks (Twilio).

### Calendar & Google Calendar Sync (`/calendar`)
- **Event Management**: Create/edit/delete events, quick reminders, birthday reminders, and natural-language smart events (`/api/v1/calendar/events/smart-create`).
- **Google Calendar OAuth 2.0**: Connect a Google account, persist OAuth flow/credential files locally, and sync AURA events with Google Calendar.

### Learning Hub, Resume Analysis & Career Recommendations (`/learning-hub`, `/dashboard`, `/profile`)
- **Resume Parsing**: Upload PDF or DOCX resumes to extract skills, education, and experience keywords (`resume_parser.py`).
- **Skill Gap & Career Matching**: Analyzes missing skills against target roles (`recommendation_service.py`) and generates job and course recommendations.
- **Coursera Integration**: Searches and recommends courses via the Coursera Catalog API (`coursera_service.py`) with a built-in fallback catalog.

### Smart Reminders & Productivity Analytics (`/smart-reminders`, `/productivity-hub`)
- **Smart Reminders**: Manage email, push, and SMS notification preferences, quiet hours, AI-suggested reminders, and Twilio SMS tests.
- **Productivity Dashboard**: Track task completion metrics, category patterns, and time-of-day productivity distributions.

### Authentication & Onboarding (`/login`, `/register`, `/profile`)
- **Account Management**: Registration, login, profile editing, avatar upload (`/static/avatars`), and token refresh (`/api/v1/auth/*`).
- **Interactive Onboarding**: Multi-step animated modal (`UserOnboarding` with Framer Motion) capturing role, education level, interests, and profile details on first login.

## Architecture & Project Structure

```
AURA/
├── frontend/                              # React 18 + TypeScript + Vite (port 3000)
│   ├── src/
│   │   ├── components/
│   │   │   ├── Auth/                      # ProtectedRoute
│   │   │   ├── Calendar/                  # TaskCalendar, GoogleCalendarIntegration, modals
│   │   │   ├── CourseRecommendations/     # Course suggestion cards
│   │   │   ├── Dashboard/                 # Learning Hub dashboard
│   │   │   ├── Layout/                    # Header, Sidebar
│   │   │   ├── MultiModal/                # ImageUpload, VoiceRecorder, MultiModalProcessor
│   │   │   ├── SmartReminders/            # Smart reminder preferences & SMS testing
│   │   │   ├── Tasks/                     # NaturalLanguageTaskCreator, TaskNotifications
│   │   │   ├── UserOnboarding/            # Multi-step onboarding modal
│   │   │   ├── AITutor.tsx                # AI Tutor & math image solver UI
│   │   │   ├── DocumentProcessor.tsx      # RAG document & URL Q&A UI
│   │   │   ├── ProductivityDashboard.tsx  # Productivity analytics UI
│   │   │   └── TaskManagement.tsx         # Task CRUD & filtering UI
│   │   ├── contexts/                      # ChatContext
│   │   ├── pages/                         # Dashboard, AIAssistant, Chat, Tasks, Calendar, Profile, Settings, Auth
│   │   ├── services/                      # Axios API clients & local chat storage
│   │   └── store/                         # Redux Toolkit store & slices
│   ├── Dockerfile
│   ├── package.json
│   └── vite.config.ts                     # Vite + PWA plugin + /api proxy to :8000
├── backend/                               # FastAPI backend (port 8000)
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py                    # Authentication & user endpoints
│   │   │   ├── debug.py                   # Development debug endpoints
│   │   │   ├── endpoints/courses.py       # Course search & recommendation routes
│   │   │   └── v1/
│   │   │       ├── api.py                 # Main v1 API router
│   │   │       └── endpoints/             # tasks, task_notifications, chat, intelligent_chat,
│   │   │                                  # ai_status, calendar, documents_simple, tutor,
│   │   │                                  # reminders, user_profile, productivity_heatmaps,
│   │   │                                  # task_orchestrator
│   │   ├── core/                          # Settings (config.py), database helpers, security.py
│   │   ├── database/                      # Motor async MongoDB clients (mongodb.py, document_db.py)
│   │   ├── models/                        # Pydantic models (user, user_profile, task, calendar, chat, document)
│   │   └── services/                      # AI, RAG, math solver, resume parser, Coursera, email, SMS,
│   │                                      # Google Calendar, task/event extraction, schedulers
│   ├── main.py                            # Primary FastAPI entrypoint (lifespan + scheduler + static/uploads)
│   ├── app/main.py                        # Alternate app entrypoint with RAG/tutor startup hooks
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements_persistence.txt       # Minimal dependencies for RAG persistence
├── docs/
│   └── architecture.md                    # System architecture & data flow diagrams
├── docker-compose.yml                     # MongoDB, Redis, Backend, Frontend stack
├── setup.bat / setup.sh                   # Automated environment setup scripts
├── start_aura.bat / start_aura.sh         # Full-stack dev startup scripts
└── SETUP.md                               # Detailed setup & troubleshooting guide
```

> **Note on Legacy/Experimental Modules**: The repository also retains components and backend routers for `productivity_heatmaps`, `task_orchestrator`, `predictive_analytics`, and `advanced_nlp`. While their backend routes remain mounted or defined, `ProductivityHeatmaps`, `TaskOrchestrator`, and `PredictiveAnalytics` are currently removed from the active frontend sidebar and router in `frontend/src/App.tsx` and `Sidebar.tsx`.

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite (`vite-plugin-pwa`), Ant Design (`antd`), Material UI (`@mui/material`), Redux Toolkit, React Router v6, Axios, Framer Motion, Recharts, Tesseract.js |
| **Backend** | FastAPI, Uvicorn, Pydantic v2, Python 3.9+ |
| **Database & Cache** | MongoDB (Motor async driver, PyMongo), Redis (configured in Docker Compose) |
| **AI, NLP & Math** | Groq API (`openai/gpt-oss-20b` for chat, `llama-3.1-8b-instant` for RAG), OpenAI API (`gpt-3.5-turbo` fallback), scikit-learn (TF-IDF), NLTK, SymPy, Wolfram Alpha, Tesseract OCR (`pytesseract`) |
| **Document & Web Parsing** | PyPDF2, docx2txt, BeautifulSoup4, Pillow |
| **Integrations & Messaging** | Google Calendar API (OAuth 2.0), Coursera Catalog API, Twilio (SMS), SMTP + Jinja2 (Email) |

## Quick Start

### Prerequisites
- **Node.js** 18+
- **Python** 3.9+ (Docker images use Python 3.11 and Node 18)
- **MongoDB** (local instance or MongoDB Atlas)
- **Optional API Keys / Services**:
  - Groq API key (`GROQ_API_KEY`) and/or OpenAI API key (`OPENAI_API_KEY`) — AURA falls back to a local assistant if omitted
  - Google Cloud OAuth credentials (for Google Calendar sync)
  - Wolfram Alpha App ID (`WOLFRAME_APP_ID` for advanced math solving)
  - Twilio & SMTP credentials (for SMS and email notifications)
  - Coursera API credentials (optional; uses fallback course catalog if omitted)

### Option 1: Automated Setup & Startup Scripts

**Windows:**
```bat
setup.bat
start_aura.bat
```

**macOS / Linux:**
```bash
chmod +x setup.sh start_aura.sh
./setup.sh
./start_aura.sh
```

### Option 2: Manual Local Setup

#### 1. Backend
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # Configure your environment variables
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

### Option 3: Docker Compose
Run MongoDB, Redis, the FastAPI backend, and the Vite-built frontend together:
```bash
docker-compose up -d --build
```

### Access URLs
- **Frontend Application**: `http://localhost:3000`
- **Backend API**: `http://localhost:8000`
- **Swagger UI (API Docs)**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Environment Variables

### Backend (`backend/.env`)
Refer to [`backend/.env.example`](backend/.env.example) and [`backend/app/core/config.py`](backend/app/core/config.py):

```env
# Application
PROJECT_NAME=AURA
VERSION=1.0.0
ENVIRONMENT=development
DEBUG=True
FRONTEND_URL=http://localhost:3000
ALLOWED_HOSTS=http://localhost:3000,http://127.0.0.1:3000

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Database & Cache
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=aura_db
REDIS_URL=redis://localhost:6379

# RAG Document Storage
MONGODB_DATABASE_NAME=aura_documents
MONGODB_COLLECTION_DOCUMENTS=documents
MONGODB_COLLECTION_VECTORS=document_vectors

# AI Providers (Optional - local fallback works without keys)
AI_PROVIDER=groq
DEFAULT_AI_MODEL=openai/gpt-oss-20b
GROQ_API_KEY=your_groq_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# AI Tutor Math Solver (Optional)
WOLFRAME_APP_ID=your_wolfram_app_id

# Google Calendar (Optional)
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_CALENDAR_CREDENTIALS_FILE=path/to/credentials.json
GOOGLE_CREDENTIALS_DIR=./google_credentials

# Email & SMS Notifications (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com
FROM_NAME=AURA Task Manager
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

### Frontend (`frontend/.env`)
Refer to [`frontend/.env.example`](frontend/.env.example):

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=AURA
VITE_APP_VERSION=1.0.0
```

## API Route Groups (`/api/v1`)

Defined in [`backend/app/api/v1/api.py`](backend/app/api/v1/api.py):

| Prefix | Module | Capabilities |
| :--- | :--- | :--- |
| `/api/v1/auth` | `auth.py` | Register, login, refresh token, profile lookup, logout |
| `/api/v1/user-profile` | `user_profile.py` | Onboarding steps, profile CRUD, avatar & resume upload, career recommendations |
| `/api/v1/tasks` | `tasks.py` | Task CRUD, filters, NL task parsing/creation, statistics & daily summaries |
| `/api/v1/task-notifications` | `task_notifications.py` | High-priority, overdue, daily, and progress SMS notifications |
| `/api/v1/chat` | `chat.py`, `intelligent_chat.py` | Conversation CRUD, `/intelligent` chat with task/event extraction |
| `/api/v1/ai` | `ai_status.py` | AI provider availability (`/status`) and connectivity tests (`/test`) |
| `/api/v1/calendar` | `calendar.py` | Event CRUD, reminders, smart event creation, Google Calendar OAuth & sync |
| `/api/v1/documents` | `documents_simple.py` | Document upload, URL extraction, RAG Q&A (`/ask/{doc_id}`, `/chat/{doc_id}`) |
| `/api/v1/tutor` | `tutor.py` | Tutoring sessions, step-by-step explanations, image/math solving, practice & progress |
| `/api/v1/courses` | `courses.py` | Course search, personalized recommendations, trending courses |
| `/api/v1/reminders` | `reminders.py` | Reminder preferences, smart suggestions, analytics, Twilio SMS testing |
| `/api/v1/productivity-heatmaps` | `productivity_heatmaps.py` | Productivity heatmap & focus analysis endpoints |
| `/api/v1/task-orchestrator` | `task_orchestrator.py` | Task batching, dependency, and schedule optimization endpoints |

## Security Notes

- Passwords in `backend/app/core/security.py` currently use SHA-256 hashing with opaque prefix-formatted access/refresh tokens (`HTTPBearer`). Before deploying to production, replace these with salted `bcrypt`/`passlib` password hashing and signed JWTs (both `passlib[bcrypt]` and `python-jose` are already included in `backend/requirements.txt`), set a strong `SECRET_KEY`, and disable the `/api/v1/debug` router.

## Documentation

- [Setup Guide](SETUP.md) — Prerequisites, manual setup, testing, and troubleshooting
- [Architecture Guide](docs/architecture.md) — System architecture and data flow diagrams
- [Project Overview](PROJECT_OVERVIEW.md) — Mission, design principles, and roadmap
- [AI Integration Guide](backend/AI_INTEGRATION.md) — LLM configuration, capabilities, and fallback behavior
- [Document Persistence (RAG)](backend/DOCUMENT_PERSISTENCE.md) — MongoDB document & vector storage design
- [Google Calendar Setup](backend/GOOGLE_CALENDAR_SETUP.md) — Google Cloud OAuth 2.0 setup and sync workflow
- [Changelog](CHANGELOG.md) — Version history and notable changes
- [Contributing Guidelines](CONTRIBUTING.md) — Branching, coding standards, and PR process
- [Security Policy](SECURITY.md) — Vulnerability reporting and security checklist

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
