#!/usr/bin/env python3
"""
Script to forcefully fix MongoDB username index issue
"""
import asyncio
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient

async def force_fix_mongo():
    """Forcefully fix MongoDB index issue"""
    # MongoDB connection details
    MONGODB_URL = "mongodb://localhost:27017"
    DATABASE_NAME = "aura_db"
    
    print(f"Connecting to MongoDB at {MONGODB_URL}")
    print(f"Using database: {DATABASE_NAME}")
    
    # Use sync pymongo for index operations (more reliable)
    try:
        client = MongoClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        users_collection = db.users
        
        print("\n=== Current Database State ===")
        
        # List all indexes
        indexes = list(users_collection.list_indexes())
        print(f"Total indexes: {len(indexes)}")
        for idx, index in enumerate(indexes):
            print(f"  {idx + 1}. {index}")
        
        # Count documents
        doc_count = users_collection.count_documents({})
        print(f"Total documents: {doc_count}")
        
        print("\n=== Removing Username Indexes ===")
        
        # Try to drop username indexes by name
        index_names_to_drop = ['username_1', 'username', 'users_username_1', 'aura_db.users.username_1']
        
        for index_name in index_names_to_drop:
            try:
                result = users_collection.drop_index(index_name)
                print(f"✓ Successfully dropped index: {index_name}")
            except Exception as e:
                print(f"✗ Failed to drop index '{index_name}': {e}")
        
        # Try to drop by index key pattern
        try:
            result = users_collection.drop_index([("username", 1)])
            print("✓ Successfully dropped username index by key pattern")
        except Exception as e:
            print(f"✗ Failed to drop username index by key pattern: {e}")
        
        print("\n=== Cleaning Up Documents ===")
        
        # Remove username field from all documents
        try:
            result = users_collection.update_many(
                {"username": {"$exists": True}},
                {"$unset": {"username": ""}}
            )
            print(f"✓ Removed username field from {result.modified_count} documents")
        except Exception as e:
            print(f"✗ Failed to remove username fields: {e}")
        
        # If there are any documents, let's see their structure
        if doc_count > 0:
            print(f"\n=== Sample Document Structure ===")
            sample_doc = users_collection.find_one()
            if sample_doc:
                print("Sample document keys:", list(sample_doc.keys()))
        
        print("\n=== Final State ===")
        
        # List final indexes
        final_indexes = list(users_collection.list_indexes())
        print(f"Final indexes ({len(final_indexes)}):")
        for idx, index in enumerate(final_indexes):
            print(f"  {idx + 1}. {index}")
        
        # Try creating a test document to verify the issue is fixed
        print("\n=== Testing Document Creation ===")
        try:
            test_doc = {
                "email": "test@example.com",
                "full_name": "Test User",
                "hashed_password": "test123",
                "role": "user",
                "is_active": True,
                "is_verified": False
            }
            
            # First, clean up any existing test document
            users_collection.delete_many({"email": "test@example.com"})
            
            # Try inserting
            result = users_collection.insert_one(test_doc)
            print(f"✓ Successfully inserted test document with ID: {result.inserted_id}")
            
            # Try inserting another with same structure (should work now)
            test_doc2 = test_doc.copy()
            test_doc2["email"] = "test2@example.com"
            result2 = users_collection.insert_one(test_doc2)
            print(f"✓ Successfully inserted second test document with ID: {result2.inserted_id}")
            
            # Clean up test documents
            users_collection.delete_many({"email": {"$in": ["test@example.com", "test2@example.com"]}})
            print("✓ Cleaned up test documents")
            
            print("\n🎉 MongoDB is now ready for user registration!")
            
        except Exception as e:
            print(f"✗ Test document creation failed: {e}")
            print("The issue may still exist.")
        
    except Exception as e:
        print(f"Connection error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        try:
            client.close()
        except:
            pass

if __name__ == "__main__":
    asyncio.run(force_fix_mongo())