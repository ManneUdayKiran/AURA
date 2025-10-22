from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI app
app = FastAPI(
    title="AURA API",
    description="AI Unified Responsive Assistant - Backend API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to AURA - AI Unified Responsive Assistant",
        "version": "1.0.0",
        "status": "online"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AURA Backend"}

# Simple API endpoints for testing
@app.get("/api/v1/test")
async def test_endpoint():
    return {"message": "Backend API is working!", "timestamp": "2024-01-01"}

@app.get("/api/v1/tasks")
async def get_tasks():
    # Mock data for testing
    return [
        {
            "id": "1",
            "title": "Sample Task 1",
            "description": "This is a sample task",
            "priority": "high",
            "status": "pending",
            "dueDate": "2024-01-15",
            "createdAt": "2024-01-01"
        },
        {
            "id": "2", 
            "title": "Sample Task 2",
            "description": "Another sample task",
            "priority": "medium",
            "status": "in-progress",
            "dueDate": "2024-01-20",
            "createdAt": "2024-01-02"
        }
    ]

@app.post("/api/v1/chat/message")
async def send_message(message: dict):
    return {
        "message": {
            "id": "response-1",
            "type": "assistant",
            "content": f"I received your message: '{message.get('content', '')}'. This is a test response from AURA!",
            "timestamp": "2024-01-01T12:00:00Z"
        },
        "suggestions": ["Would you like to create a task from this?", "Need help with anything else?"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server_simple:app", host="0.0.0.0", port=8000, reload=True)