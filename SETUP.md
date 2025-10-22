# AURA Development Environment Setup

This guide will help you set up the development environment for AURA on any operating system.

## 📋 Prerequisites

### System Requirements
- **Node.js**: 18.0 or higher
- **Python**: 3.9 or higher
- **MongoDB**: 4.4 or higher
- **Git**: Latest version
- **Code Editor**: VS Code (recommended)

### API Keys Required
- **Anthropic API Key**: For Claude 3.5 Sonnet integration
- **OpenAI API Key**: For GPT integration (optional)
- **Google Cloud Console**: For Calendar integration

## 🚀 Quick Setup

### 1. Clone Repository
```bash
git clone https://github.com/your-username/aura.git
cd aura
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

#### Create Backend Environment File
Create `.env` in the `backend/` directory:
```env
# Database
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=aura_db

# Security
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI APIs
ANTHROPIC_API_KEY=your-anthropic-api-key
OPENAI_API_KEY=your-openai-api-key
AI_PROVIDER=anthropic
DEFAULT_AI_MODEL=claude-3-5-sonnet-20241022

# Google Calendar
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Email (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com
FROM_NAME=AURA Task Manager

# Development
DEBUG=True
ENVIRONMENT=development
FRONTEND_URL=http://localhost:3000
```

### 3. Frontend Setup

#### Install Node Dependencies
```bash
cd frontend
npm install
```

#### Create Frontend Environment File
Create `.env` in the `frontend/` directory:
```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_TITLE=AURA
VITE_ENVIRONMENT=development
```

### 4. Database Setup

#### MongoDB Installation Options

**Option A: Local MongoDB**
- **Windows**: Download from [MongoDB Community Server](https://www.mongodb.com/try/download/community)
- **macOS**: `brew install mongodb-community`
- **Linux**: Follow [official installation guide](https://docs.mongodb.com/manual/installation/)

**Option B: MongoDB Atlas (Cloud)**
1. Create free account at [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Create a cluster
3. Get connection string and update `MONGODB_URL` in backend `.env`

#### Start MongoDB (Local Installation)
```bash
# Windows (if installed as service)
net start MongoDB

# macOS/Linux
mongod --config /usr/local/etc/mongod.conf

# Or using brew services (macOS)
brew services start mongodb-community
```

### 5. Google Calendar Setup (Optional)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Google Calendar API
4. Create OAuth 2.0 credentials
5. Add authorized redirect URI: `http://localhost:8000/api/v1/calendar/google/callback`
6. Download credentials and add to `.env` file

## 🏃‍♂️ Running the Application

### Start Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend
```bash
cd frontend
npm run dev
```

### Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### 4. Verify Setup

1. Open http://localhost:3000
2. You should see the AURA dashboard
3. Create an account and test the authentication
4. Try creating tasks and using the AI chat interface
5. Test resume upload functionality

## 📁 Project Structure

```
AURA/
├── frontend/                    # React + TypeScript + Vite frontend
│   ├── src/
│   │   ├── components/         # Reusable UI components
│   │   │   ├── auth/          # Authentication components
│   │   │   ├── chat/          # AI chat interface
│   │   │   ├── common/        # Shared components
│   │   │   ├── dashboard/     # Dashboard components
│   │   │   ├── jobs/          # Job recommendation components
│   │   │   ├── layout/        # Layout components
│   │   │   ├── onboarding/    # User onboarding flow
│   │   │   ├── profile/       # User profile components
│   │   │   ├── resume/        # Resume upload/parser
│   │   │   └── tasks/         # Task management components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # Redux store
│   │   ├── types/             # TypeScript type definitions
│   │   └── utils/             # Utility functions
│   ├── package.json
│   └── vite.config.ts
├── backend/                     # FastAPI backend
│   ├── app/
│   │   ├── api/               # API routes
│   │   │   └── v1/            # API version 1
│   │   │       ├── endpoints/ # Route handlers
│   │   │       └── deps/      # Dependencies
│   │   ├── core/              # Core functionality
│   │   │   ├── config.py      # Configuration settings
│   │   │   ├── database.py    # Database connection
│   │   │   └── security.py    # Security utilities
│   │   ├── models/            # Pydantic/Database models
│   │   └── services/          # Business logic services
│   │       ├── ai_service.py         # AI integration
│   │       ├── auth_service.py       # Authentication
│   │       ├── google_calendar_service.py  # Calendar integration
│   │       ├── job_service.py        # Job recommendations
│   │       ├── resume_service.py     # Resume processing
│   │       └── task_service.py       # Task management
│   ├── requirements.txt
│   └── main.py
├── docs/                       # Documentation
├── .gitignore                  # Git ignore file
├── LICENSE                     # MIT License
├── README.md                   # Project overview
├── CONTRIBUTING.md             # Contribution guidelines
├── SECURITY.md                 # Security policy
├── CHANGELOG.md                # Version history
└── SETUP.md                    # This setup guide
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
python -m pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

### API Testing
```bash
# Test authentication endpoint
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"testpass123","full_name":"Test User"}'
```

### Integration Testing
1. **Authentication Flow**: Register → Login → Access protected routes
2. **Task Management**: Create → Update → Delete tasks
3. **AI Chat**: Send messages and verify responses
4. **Resume Upload**: Upload PDF and verify parsing
5. **Calendar Integration**: Connect Google Calendar and sync events

## 🛠️ Development Tools

### Recommended VS Code Extensions
- Python
- Pylance
- React snippets
- TypeScript Importer
- ESLint
- Prettier
- MongoDB for VS Code
- Thunder Client (API testing)

### Database Tools
- **MongoDB Compass**: GUI for MongoDB
- **Studio 3T**: Advanced MongoDB IDE
- **Robo 3T**: Lightweight MongoDB client

## 🔧 Development Workflow

### Adding New Features

1. **Frontend Component**
   ```bash
   # Create new component with TypeScript
   touch frontend/src/components/feature/NewComponent.tsx
   # Add corresponding types
   touch frontend/src/types/feature.ts
   ```

2. **Backend Endpoint**
   ```bash
   # Create new endpoint
   touch backend/app/api/v1/endpoints/new_endpoint.py
   # Add corresponding service
   touch backend/app/services/new_service.py
   # Add models if needed
   touch backend/app/models/new_model.py
   ```

3. **Database Schema Changes**
   - Update models in `backend/app/models/`
   - Create migration scripts if needed
   - Update TypeScript types in frontend

### Code Quality

#### Backend
```bash
# Format code
black .
isort .

# Lint code
flake8 .
mypy .

# Security check
bandit -r app/
```

#### Frontend
```bash
# Format and lint
npm run lint
npm run format

# Type checking
npm run type-check
```

## 🚢 Deployment

### Using Docker (Recommended)

1. **Build Docker Images**
   ```bash
   # Backend
   cd backend
   docker build -t aura-backend .

   # Frontend
   cd frontend
   docker build -t aura-frontend .
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

### Manual Deployment

#### Frontend (Vercel/Netlify)
```bash
cd frontend
npm run build
# Deploy dist/ folder
# Set environment variables in hosting platform
```

#### Backend (Railway/Heroku/DigitalOcean)
```bash
cd backend
# Set environment variables
# Deploy with your preferred platform
```

### Environment Variables for Production
- Set secure `SECRET_KEY`
- Use production database URLs
- Configure CORS origins properly
- Set up proper logging levels
- Enable HTTPS in production

## 🔑 API Keys Setup

### Anthropic Claude API
1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Create account and generate API key
3. Add to backend `.env`: `ANTHROPIC_API_KEY=your_key`

### OpenAI Integration (Optional)
1. Get API key from [OpenAI Platform](https://platform.openai.com/)
2. Add to backend `.env`: `OPENAI_API_KEY=your_key`

### Google Calendar Integration
1. Create project in [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Google Calendar API
3. Create OAuth 2.0 credentials
4. Add authorized redirect URI: `http://localhost:8000/api/v1/calendar/google/callback`
5. Download credentials and add to backend `.env`

## 📖 API Documentation

Once backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## � Troubleshooting

### Common Issues

#### Python Virtual Environment
```bash
# If pip install fails
python -m pip install --upgrade pip
pip install --upgrade setuptools wheel

# On Windows if activation fails
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Node Dependencies
```bash
# Clear cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install

# For Windows PowerShell
Remove-Item -Recurse -Force node_modules, package-lock.json
npm install
```

#### MongoDB Connection
```bash
# Check MongoDB status
mongosh
# or for older versions
mongo

# If connection fails, ensure MongoDB is running
# Linux/macOS
ps aux | grep mongod

# Windows
netstat -an | findstr 27017
Get-Process | Where-Object {$_.ProcessName -eq "mongod"}
```

#### Port Conflicts
```bash
# Check what's using port 8000
# Linux/macOS
lsof -i :8000
netstat -tulpn | grep 8000

# Windows
netstat -an | findstr 8000
Get-NetTCPConnection -LocalPort 8000

# Kill process if needed
# Linux/macOS
kill -9 <PID>

# Windows
Stop-Process -Id <PID> -Force
```

#### CORS Errors
- Ensure `FRONTEND_URL` is set correctly in backend `.env`
- Check that frontend is running on the specified port
- Verify CORS middleware configuration in FastAPI

#### Environment Variable Issues
```bash
# Check if environment variables are loaded
# Backend
python -c "import os; print(os.getenv('ANTHROPIC_API_KEY'))"

# Frontend (check browser console)
console.log(import.meta.env.VITE_API_BASE_URL)
```

#### API Key Issues
- Verify API keys are valid and have proper permissions
- Check rate limits and quotas
- Ensure no extra spaces or newlines in environment variables

#### Database Issues
```bash
# Reset database (development only)
mongosh
use aura_db
db.dropDatabase()

# Check database collections
show collections
```

### Performance Issues

#### Slow API Responses
- Check database indexes
- Monitor API logs for bottlenecks
- Verify AI service response times

#### Frontend Bundle Size
```bash
# Analyze bundle size
npm run build
npx vite-bundle-analyzer dist/assets
```

## 📚 Additional Resources

### Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://reactjs.org/docs/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Ant Design Components](https://ant.design/components/overview/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

### Learning Resources
- [Python Best Practices](https://realpython.com/tutorials/best-practices/)
- [React Best Practices](https://react.dev/learn)
- [MongoDB University](https://university.mongodb.com/)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)

### Development Tools
- [Postman](https://www.postman.com/) - API testing
- [MongoDB Compass](https://www.mongodb.com/products/compass) - Database GUI
- [React Developer Tools](https://react.dev/learn/react-developer-tools) - Browser extension
- [Redux DevTools](https://redux.js.org/devtools) - State debugging

## 🆘 Getting Help

### Before Creating an Issue
1. **Check the logs** in terminal output for error messages
2. **Review environment variables** are set correctly
3. **Verify all services** are running (MongoDB, backend, frontend)
4. **Check network/firewall settings** if external access needed
5. **Review API documentation** for correct request formats

### When Creating an Issue
Include the following information:
- Operating system and version
- Node.js and Python versions
- Error messages and stack traces
- Steps to reproduce the issue
- Environment variable configuration (without sensitive data)

### Contact and Support
- **GitHub Issues**: Create detailed bug reports
- **Documentation**: Check `/docs` folder for additional guides
- **API Reference**: Use `/docs` endpoint for API documentation

---

## 🎉 Success!

If you've followed this guide successfully, you should now have:

✅ **AURA running locally** on http://localhost:3000  
✅ **Backend API** accessible at http://localhost:8000  
✅ **Database connection** established  
✅ **AI integration** configured  
✅ **Development environment** ready  

**Next Steps:**
1. Explore the application features
2. Try uploading a resume
3. Create and manage tasks
4. Test the AI chat functionality
5. Connect your Google Calendar (optional)

Happy coding with AURA! 🚀
