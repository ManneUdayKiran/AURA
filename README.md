# AURA - AI Unified Responsive Assistant 🤖

An intelligent, context-aware, multi-modal personal assistant that improves productivity and well-being for students and professionals.

## 🎯 Project Overview

AURA is a comprehensive productivity platform featuring resume-based job recommendations, secure authentication, personalized onboarding, and advanced calendar integration. The system leverages AI models including **Anthropic Claude 3.5 Sonnet** and **OpenAI GPT-3.5-turbo** for intelligent task management and career guidance.

## ✨ **Current Features & Recent Developments**

### 🎓 **Resume-Based Career Recommendations**
- **📄 Resume Upload & Parsing**: PDF/DOCX support with automatic skill extraction
- **💼 Job Recommendations**: AI-powered job matching based on skills and experience
- **📚 Course Suggestions**: Personalized learning paths with skill gap analysis
- **🎯 Career Guidance**: Intelligent recommendations for professional development

### 🔐 **Secure Authentication System**
- **�️ Enhanced Security**: SHA256 password hashing with proper verification
- **🔑 Token Management**: Opaque JWT tokens with refresh capabilities
- **✅ Fixed Login Issues**: Resolved authentication bypasses and wrong password acceptance
- **🚪 Protected Routes**: All endpoints secured with real authentication

### 👤 **User Onboarding & Profile Management**
- **📝 Interactive Onboarding**: Multi-step modal for first-time users
- **👤 User Profiles**: Comprehensive profile creation with avatars, interests, and education
- **⚙️ Settings Management**: Personalized preferences and account settings
- **📊 Progress Tracking**: Onboarding completion status and profile analytics

### 📅 **Google Calendar Integration**
- **🔗 OAuth 2.0 Flow**: Secure Google Calendar authentication
- **📁 Persistent Storage**: File-based OAuth flow storage for reliability
- **📋 Event Management**: Create, update, and sync calendar events
- **� Two-way Sync**: Bidirectional synchronization between AURA and Google Calendar

### 🤖 **AI Assistant & Chat**
- **💬 Conversational AI**: Context-aware chat with Claude 3.5 Sonnet
- **🧠 Intent Recognition**: Advanced NLP for understanding user needs
- **📊 Analytics**: Conversation tracking and productivity insights
- **🎯 Smart Suggestions**: AI-powered action recommendations

### 🗂️ **Task Management**
- **✅ CRUD Operations**: Complete task lifecycle management
- **📊 Priority System**: Task prioritization and status tracking
- **📅 Due Date Management**: Calendar integration for deadline tracking
- **📈 Analytics Dashboard**: Task completion statistics and trends

## 🏗️ Architecture

```
AURA/
├── frontend/          # React + Vite frontend
├── backend/           # FastAPI backend
├── docs/             # Documentation
└── docker/           # Docker configurations
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- MongoDB (local or cloud)
- Google Cloud Console project (for Calendar integration)

### Environment Setup

#### Backend Configuration
Create `.env` file in `/backend`:
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=aura_db
SECRET_KEY=your-secret-key-here
ANTHROPIC_API_KEY=your-anthropic-key
OPENAI_API_KEY=your-openai-key
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

#### Google Calendar Setup
1. Create project in Google Cloud Console
2. Enable Calendar API
3. Create OAuth 2.0 credentials
4. Add authorized redirect URI: `http://localhost:8000/api/v1/calendar/google/callback`

### Installation & Running

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:3000
```

#### Backend Setup
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
# Runs on http://localhost:8000
```

### First Time Setup
1. Register a new account
2. Complete the onboarding process
3. Upload your resume for job recommendations
4. Connect Google Calendar (optional)
5. Start managing tasks and chatting with AI

## 🛠️ Tech Stack

### Frontend
- **Framework**: React 18 + TypeScript + Vite
- **UI Library**: Ant Design (antd) + Framer Motion
- **State Management**: Redux Toolkit
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Styling**: CSS Modules + Ant Design themes

### Backend
- **Framework**: FastAPI + Python 3.9+
- **Database**: MongoDB with Motor (async driver)
- **Authentication**: JWT with SHA256 password hashing
- **File Storage**: Local file system with async I/O
- **AI Integration**: Anthropic Claude API, OpenAI API
- **Calendar**: Google Calendar API with OAuth 2.0
- **Email**: SMTP integration for user notifications

### Security & Authentication
- **Password Security**: SHA256 hashing with salt
- **Token Management**: Opaque JWT tokens with refresh
- **OAuth Integration**: Google Calendar OAuth 2.0 flow
- **Route Protection**: Secured API endpoints with middleware
- **File Upload Security**: Type validation and size limits

### AI/ML Components
- **Resume Parsing**: PyPDF2, docx2txt for document processing
- **Skill Extraction**: Custom NLP algorithms for resume analysis
- **Job Matching**: AI-powered recommendation engine
- **Career Analytics**: Machine learning for skill gap analysis
- **Conversational AI**: Claude 3.5 Sonnet integration
- **Intent Recognition**: Advanced NLP processing

## 📋 Implemented Features

### ✅ Authentication & Security
- [x] User registration and login
- [x] Password hashing and verification
- [x] JWT token management with refresh
- [x] Protected API routes
- [x] Session management
- [x] Authentication bug fixes

### ✅ User Management
- [x] User profile creation and updates
- [x] Interactive onboarding flow
- [x] Avatar upload functionality
- [x] Settings management
- [x] Email notifications

### ✅ Resume & Career Features
- [x] Resume upload (PDF/DOCX)
- [x] Skill extraction from resumes
- [x] Job recommendations based on skills
- [x] Course suggestions for skill gaps
- [x] Career analytics dashboard

### ✅ Calendar Integration
- [x] Google Calendar OAuth 2.0
- [x] Event creation and management
- [x] Two-way calendar synchronization
- [x] Persistent OAuth flow storage

### ✅ Task Management
- [x] Task CRUD operations
- [x] Priority and status management
- [x] Due date tracking
- [x] Task analytics and statistics

### ✅ AI Assistant
- [x] Conversational chat interface
- [x] Claude 3.5 Sonnet integration
- [x] Context-aware responses
- [x] Chat history management

## 🔧 Development Progress

### ✅ Phase 1: Core Infrastructure (Completed)
- User authentication and authorization
- Database setup with MongoDB
- Basic API endpoints
- Frontend React application setup
- Security implementation

### ✅ Phase 2: User Experience (Completed)
- Interactive onboarding flow
- User profile management
- Resume upload and parsing
- Career recommendation system
- UI/UX improvements

### ✅ Phase 3: Integrations (Completed)
- Google Calendar OAuth integration
- AI assistant with Claude integration
- Task management system
- Email notification system
- File upload and storage

### 🔄 Phase 4: Current Focus
- Performance optimization
- Advanced analytics
- Mobile responsiveness
- Additional integrations (Notion, etc.)
- Enhanced AI capabilities

## 🐛 Recent Bug Fixes & Improvements

### Authentication Security
- ✅ Fixed login bypass vulnerability
- ✅ Implemented proper password verification
- ✅ Enhanced token validation
- ✅ Secured all API endpoints

### Google Calendar Integration
- ✅ Fixed "Authorization flow not found" errors
- ✅ Implemented persistent OAuth flow storage
- ✅ Resolved serialization issues
- ✅ Enhanced error handling

### User Onboarding
- ✅ Fixed onboarding modal trigger for new users
- ✅ Implemented proper needs_onboarding field
- ✅ Enhanced registration flow
- ✅ Improved profile completion tracking

### UI/UX Improvements
- ✅ Removed unused components (Task Orchestrator, Predictive Analytics, Productivity Heatmaps)
- ✅ Cleaned up sidebar navigation
- ✅ Enhanced component organization
- ✅ Improved error handling and user feedback

## 📖 Documentation

- [Architecture Guide](docs/architecture.md) - System design and component overview
- [API Documentation](docs/api.md) - Complete API reference
- [Frontend Guide](docs/frontend.md) - React development guidelines
- [Backend Guide](docs/backend.md) - FastAPI implementation details
- [Deployment Guide](docs/deployment.md) - Production deployment instructions
- [Authentication Flow](docs/auth.md) - Security implementation details
- [Google Calendar Integration](docs/calendar.md) - OAuth setup and usage

## 🎯 Current Status

**Project Status**: Active Development
**Version**: 1.0.0-beta
**Last Updated**: October 2025

### Recent Achievements
- 🔐 Completed security overhaul with proper authentication
- 📄 Implemented comprehensive resume analysis system
- 📅 Successfully integrated Google Calendar with OAuth 2.0
- 🤖 Enhanced AI assistant with Claude 3.5 Sonnet
- 👤 Built complete user onboarding experience
- 🐛 Fixed critical authentication and integration bugs

### Next Steps
- 📱 Mobile app development
- 🔗 Additional third-party integrations
- 📊 Advanced analytics dashboard
- 🎯 Enhanced job matching algorithms
- 🌐 Multi-language support

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines
- Follow TypeScript/Python best practices
- Write comprehensive tests
- Update documentation for new features
- Ensure proper error handling
- Maintain security standards

## 📊 Project Statistics

- **Total Commits**: 100+
- **Features Implemented**: 25+
- **Bug Fixes**: 15+
- **API Endpoints**: 30+
- **Frontend Components**: 20+
- **Test Coverage**: Expanding

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Anthropic** for Claude 3.5 Sonnet AI model
- **OpenAI** for GPT integration capabilities
- **Google** for Calendar API integration
- **Ant Design** for comprehensive UI components
- **FastAPI** for excellent Python web framework
