#!/usr/bin/env python3
"""
Script to remove the username unique index from MongoDB
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

async def fix_database_indexes():
    """Remove the username unique index"""
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.DATABASE_URL)
    db = client[settings.DATABASE_NAME]
    users_collection = db.users
    
    try:
        # List current indexes
        print("Current indexes:")
        indexes = await users_collection.list_indexes().to_list(length=None)
        for index in indexes:
            print(f"  - {index}")
        
        # Try to drop the username index if it exists
        try:
            result = await users_collection.drop_index("username_1")
            print(f"Successfully dropped username_1 index: {result}")
        except Exception as e:
            print(f"Could not drop username_1 index (might not exist): {e}")
            
        # Try alternative index name
        try:
            result = await users_collection.drop_index([("username", 1)])
            print(f"Successfully dropped username index: {result}")
        except Exception as e:
            print(f"Could not drop username index (might not exist): {e}")
        
        print("\nFinal indexes:")
        indexes = await users_collection.list_indexes().to_list(length=None)
        for index in indexes:
            print(f"  - {index}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(fix_database_indexes())