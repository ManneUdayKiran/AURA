"""
AI Tutor Database Service - Handles persistent storage for tutoring sessions and progress
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import get_settings


logger = logging.getLogger(__name__)

class TutorDatabase:
    def __init__(self):
        self.client: AsyncIOMotorClient = None
        self.database = None
        self.sessions_collection = None
        self.progress_collection = None
        self.problems_collection = None

    async def connect(self):
        """Connect to MongoDB"""
        try:
            settings = get_settings()
            mongodb_url = getattr(settings, 'MONGODB_URL', 'mongodb://localhost:27017')
            database_name = getattr(settings, 'MONGODB_DATABASE_NAME', 'aura_tutor')
            
            self.client = AsyncIOMotorClient(mongodb_url)
            self.database = self.client[database_name]
            self.sessions_collection = self.database.tutor_sessions
            self.progress_collection = self.database.learning_progress
            self.problems_collection = self.database.practice_problems
            
            # Test connection
            await self.client.admin.command('ping')
            logger.info(f"Connected to tutor database: {database_name}")
            
        except Exception as e:
            logger.warning(f"Failed to connect to tutor database: {e}")
            # Continue without database - use in-memory storage

    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()

    async def save_session(self, session_data: Dict[str, Any]) -> bool:
        """Save tutoring session to database"""
        try:
            if not self.sessions_collection:
                return False
            
            # Add timestamp
            session_data['updated_at'] = datetime.utcnow()
            
            # Upsert session
            await self.sessions_collection.replace_one(
                {"session_id": session_data["id"]},
                session_data,
                upsert=True
            )
            
            logger.info(f"Saved tutor session: {session_data['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save session: {e}")
            return False

    async def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load tutoring session from database"""
        try:
            if not self.sessions_collection:
                return None
            
            session = await self.sessions_collection.find_one({"session_id": session_id})
            if session:
                # Remove MongoDB _id field
                session.pop('_id', None)
                return session
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            return None

    async def get_user_sessions(self, user_id: str = "default_user") -> List[Dict[str, Any]]:
        """Get all sessions for a user"""
        try:
            if not self.sessions_collection:
                return []
            
            cursor = self.sessions_collection.find({"user_id": user_id})
            sessions = []
            
            async for session in cursor:
                session.pop('_id', None)
                sessions.append(session)
            
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to get user sessions: {e}")
            return []

    async def save_progress(self, user_id: str, progress_data: Dict[str, Any]) -> bool:
        """Save learning progress for a user"""
        try:
            if not self.progress_collection:
                return False
            
            progress_data['user_id'] = user_id
            progress_data['updated_at'] = datetime.utcnow()
            
            # Upsert progress by subject and topic
            await self.progress_collection.replace_one(
                {
                    "user_id": user_id,
                    "subject": progress_data.get("subject"),
                    "topic": progress_data.get("topic")
                },
                progress_data,
                upsert=True
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save progress: {e}")
            return False

    async def get_user_progress(self, user_id: str = "default_user", subject: str = None) -> List[Dict[str, Any]]:
        """Get learning progress for a user"""
        try:
            if not self.progress_collection:
                return []
            
            filter_query = {"user_id": user_id}
            if subject:
                filter_query["subject"] = subject
            
            cursor = self.progress_collection.find(filter_query)
            progress_list = []
            
            async for progress in cursor:
                progress.pop('_id', None)
                progress_list.append(progress)
            
            return progress_list
            
        except Exception as e:
            logger.error(f"Failed to get user progress: {e}")
            return []

    async def save_problem(self, problem_data: Dict[str, Any]) -> bool:
        """Save practice problem to database"""
        try:
            if not self.problems_collection:
                return False
            
            problem_data['created_at'] = datetime.utcnow()
            
            await self.problems_collection.replace_one(
                {"problem_id": problem_data["id"]},
                problem_data,
                upsert=True
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save problem: {e}")
            return False

    async def get_problem(self, problem_id: str) -> Optional[Dict[str, Any]]:
        """Get practice problem by ID"""
        try:
            if not self.problems_collection:
                return None
            
            problem = await self.problems_collection.find_one({"problem_id": problem_id})
            if problem:
                problem.pop('_id', None)
                return problem
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get problem {problem_id}: {e}")
            return None

# Global database instance
tutor_db = TutorDatabase()

async def get_tutor_database() -> TutorDatabase:
    """Get tutor database instance"""
    return tutor_db

async def initialize_tutor_database():
    """Initialize tutor database connection"""
    await tutor_db.connect()
    logger.info("Tutor database initialized")

async def cleanup_tutor_database():
    """Cleanup tutor database connection"""
    await tutor_db.disconnect()
    logger.info("Tutor database connection closed")