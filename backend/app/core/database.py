from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import settings

mongo_client: AsyncIOMotorClient = None

def get_mongo_client() -> AsyncIOMotorClient:
    global mongo_client
    if not mongo_client:
        mongo_client = AsyncIOMotorClient(settings.MONGODB_URL)
    return mongo_client

def get_database() -> AsyncIOMotorDatabase:
    """Get the database instance"""
    client = get_mongo_client()
    return client[settings.DATABASE_NAME]

async def init_db():
    global mongo_client
    if not mongo_client:
        mongo_client = AsyncIOMotorClient(settings.MONGODB_URL)
    # Optionally, test connection
    try:
        await mongo_client.server_info()
        print("MongoDB connection established.")
    except Exception as e:
        print(f"MongoDB connection failed: {e}")
        raise
