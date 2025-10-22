#!/usr/bin/env python3
"""
Script to completely fix the username index issue
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import os
import sys

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

async def fix_database_completely():
    """Remove username index and clean up data"""
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.DATABASE_URL)
    db = client[settings.DATABASE_NAME]
    users_collection = db.users
    
    try:
        # List all current indexes
        print("\n=== Current indexes ===")
        indexes = await users_collection.list_indexes().to_list(length=None)
        for index in indexes:
            print(f"Index: {index}")
        
        # Drop all username-related indexes
        username_indexes = ['username_1', 'username']
        for index_name in username_indexes:
            try:
                result = await users_collection.drop_index(index_name)
                print(f"✓ Dropped index '{index_name}': {result}")
            except Exception as e:
                print(f"✗ Could not drop index '{index_name}': {e}")
        
        # Also try dropping by index specification
        try:
            result = await users_collection.drop_index([("username", 1)])
            print(f"✓ Dropped username compound index: {result}")
        except Exception as e:
            print(f"✗ Could not drop username compound index: {e}")
            
        # Count existing users
        user_count = await users_collection.count_documents({})
        print(f"\n=== Database Status ===")
        print(f"Total users in database: {user_count}")
        
        # If there are existing users, we might need to clean them up
        if user_count > 0:
            print("\nChecking for users with username field...")
            users_with_username = await users_collection.count_documents({"username": {"$exists": True}})
            print(f"Users with username field: {users_with_username}")
            
            # Remove username field from all existing users
            if users_with_username > 0:
                result = await users_collection.update_many(
                    {"username": {"$exists": True}}, 
                    {"$unset": {"username": ""}}
                )
                print(f"✓ Removed username field from {result.modified_count} users")
        
        # Check final indexes
        print("\n=== Final indexes ===")
        indexes = await users_collection.list_indexes().to_list(length=None)
        for index in indexes:
            print(f"Index: {index}")
            
        print("\n✓ Database cleanup completed!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(fix_database_completely())