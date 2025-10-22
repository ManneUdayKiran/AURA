# AURA Architecture Guide

## System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[React + Vite UI]
        Voice[Voice Input]
        Image[Image Upload]
        Chat[Chat Interface]
    end

    subgraph "API Gateway"
        Gateway[FastAPI Gateway]
    end

    subgraph "Core Services"
        NLP[NLP Service]
        Task[Task Manager]
        Context[Context Engine]
        Scheduler[Task Scheduler]
    end

    subgraph "AI/ML Services"
        STT[Speech-to-Text]
        OCR[OCR Service]
        Intent[Intent Recognition]
        Sentiment[Sentiment Analysis]
    end

    subgraph "Integration Layer"
        Calendar[Google Calendar]
        Notion[Notion API]
        Gmail[Gmail API]
        WhatsApp[WhatsApp API]
    end

    subgraph "Data Layer"
        MongoDB[(MongoDB)]
        Redis[(Redis Cache)]
        Local[(Local Storage)]
    end

    UI --> Gateway
    Voice --> Gateway
    Image --> Gateway
    Chat --> Gateway

    Gateway --> NLP
    Gateway --> Task
    Gateway --> Context

    NLP --> STT
    NLP --> OCR
    NLP --> Intent
    NLP --> Sentiment

    Task --> Scheduler
    Context --> MongoDB
    Task --> MongoDB

    Scheduler --> Calendar
    Task --> Notion
    Context --> Gmail
    Scheduler --> WhatsApp

    Gateway --> Redis
    UI --> Local
```

## Component Details

### Frontend Architecture

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Chat/           # Chat interface components
│   │   ├── Tasks/          # Task management components
│   │   ├── Voice/          # Voice input components
│   │   └── Common/         # Shared components
│   ├── pages/              # Page components
│   ├── hooks/              # Custom React hooks
│   ├── services/           # API services
│   ├── store/              # State management
│   ├── utils/              # Utility functions
│   └── types/              # TypeScript types
```

### Backend Architecture

```
backend/
├── app/
│   ├── api/                # API routes
│   │   ├── v1/            # API version 1
│   │   └── deps.py        # Dependencies
│   ├── core/              # Core functionality
│   │   ├── config.py      # Configuration
│   │   └── security.py    # Authentication
│   ├── services/          # Business logic
│   │   ├── nlp/           # NLP services
│   │   ├── tasks/         # Task management
│   │   ├── integrations/  # External APIs
│   │   └── ai/            # AI/ML services
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   └── utils/             # Utility functions
```

## Data Flow

1. **Input Processing**

   - User inputs (text/voice/image) → Frontend
   - Frontend → API Gateway
   - API Gateway → NLP Service

2. **Intent Recognition**

   - NLP Service processes input
   - Extracts entities and intent
   - Returns structured data

3. **Task Processing**

   - Task Manager receives intent
   - Performs business logic
   - Updates database

4. **Response Generation**

   - Context Engine generates response
   - Includes proactive suggestions
   - Returns to frontend

5. **Integration Sync**
   - Background services sync with external APIs
   - Updates local data
   - Triggers notifications

## Security Architecture

- **Authentication**: JWT tokens
- **Authorization**: Role-based access control
- **Data Privacy**: Local-first approach
- **Encryption**: AES-256 for sensitive data
- **API Security**: Rate limiting, CORS, input validation

## Scalability Considerations

- **Horizontal Scaling**: Microservices architecture
- **Caching**: Redis for frequently accessed data
- **Database**: MongoDB for flexibility
- **Queue System**: Celery for background tasks
- **Load Balancing**: Nginx for production

## Performance Optimization

- **Frontend**: Code splitting, lazy loading
- **Backend**: Async operations, connection pooling
- **AI Models**: Model quantization, caching
- **Database**: Indexing, query optimization
