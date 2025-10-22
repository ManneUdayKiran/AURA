"""
AURA Backend Main Application
FastAPI application with RAG system integration
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers
from app.api.v1.api import api_router
from app.services.rag_service import initialize_rag_system
from app.database.document_db import initialize_document_database
from app.services.tutor_database import initialize_tutor_database
from app.services.math_solver import initialize_math_solver

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AURA Backend API",
    description="RAG-powered document processing and task management system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting AURA Backend API...")
    
    # Initialize document database
    try:
        await initialize_document_database()
        logger.info("Document database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize document database: {e}")
    
    # Initialize tutor database
    try:
        await initialize_tutor_database()
        logger.info("Tutor database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize tutor database: {e}")
    
    # Initialize RAG system
    try:
        await initialize_rag_system()
        logger.info("RAG system initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize RAG system: {e}")
    
    # Initialize math solver
    try:
        await initialize_math_solver()
        logger.info("Math solver initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize math solver: {e}")
    
    # Start scheduled notification service
    try:
        from app.services.scheduled_notification_service import get_scheduled_notification_service
        scheduler = get_scheduled_notification_service()
        await scheduler.start_scheduler()
        logger.info("Scheduled notification service started successfully")
    except Exception as e:
        logger.error(f"Failed to start scheduled notification service: {e}")

@app.get("/")
async def root():
    """Root endpoint for health check"""
    return {
        "message": "AURA Backend API",
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "documents": "/api/v1/documents",
            "tasks": "/api/v1/tasks", 
            "chat": "/api/v1/chat",
            "auth": "/api/v1/auth"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "rag_system": "initialized",
        "database": "connected"
    }

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AURA Backend...")
    
    # Stop scheduled notification service
    try:
        from app.services.scheduled_notification_service import get_scheduled_notification_service
        scheduler = get_scheduled_notification_service()
        await scheduler.stop_scheduler()
        logger.info("Scheduled notification service stopped")
    except Exception as e:
        logger.error(f"Error stopping scheduled notification service: {e}")

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"message": "Endpoint not found", "path": str(request.url)}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "error": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )