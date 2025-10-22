from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class Database:
    client = None
    database = None

async def connect_to_mongo():
    """Create database connection"""
    try:
        Database.client = AsyncIOMotorClient(settings.MONGODB_URL)
        Database.database = Database.client[settings.DATABASE_NAME]
        
        # Test the connection
        await Database.client.admin.command('ping')
        logger.info(f"Connected to MongoDB: {settings.DATABASE_NAME}")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"Could not connect to MongoDB: {e}")
        raise

async def close_mongo_connection():
    """Close database connection"""
    if Database.client:
        Database.client.close()
        logger.info("Closed MongoDB connection")

async def create_indexes():
    """Create database indexes for better performance"""
    try:
        if Database.database is not None:
            # Users collection indexes
            await Database.database.users.create_index("email", unique=True)
            # Removed username index - not using username field anymore
            await Database.database.users.create_index("created_at")
            
            # Tasks collection indexes
            await Database.database.tasks.create_index("user_id")
            await Database.database.tasks.create_index([("user_id", 1), ("status", 1)])
            await Database.database.tasks.create_index([("user_id", 1), ("due_date", 1)])
            await Database.database.tasks.create_index([("user_id", 1), ("priority", 1)])
            await Database.database.tasks.create_index("created_at")
            
            # Conversations collection indexes
            await Database.database.conversations.create_index("user_id")
            await Database.database.conversations.create_index([("user_id", 1), ("updated_at", -1)])
            
            # Messages collection indexes
            await Database.database.messages.create_index("conversation_id")
            await Database.database.messages.create_index([("user_id", 1), ("conversation_id", 1)])
            await Database.database.messages.create_index([("conversation_id", 1), ("created_at", 1)])
            
            logger.info("Created database indexes")
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")

def get_database():
    """Get database instance"""
    return Database.database