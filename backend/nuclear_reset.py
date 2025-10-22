#!/usr/bin/env python3
"""
Nuclear option - completely reset the users collection
"""
from pymongo import MongoClient
import sys

def nuclear_reset():
    """Completely reset the users collection"""
    try:
        # Connect directly to MongoDB
        client = MongoClient("mongodb://localhost:27017")
        db = client["aura_db"]
        
        print("=== NUCLEAR RESET: Dropping Users Collection ===")
        
        # Drop the entire users collection
        db.users.drop()
        print("✓ Dropped users collection completely")
        
        # Recreate with only the correct indexes
        users_collection = db.users
        
        # Create only the email index (which matches your model)
        users_collection.create_index("email", unique=True)
        print("✓ Created email unique index")
        
        # Create created_at index for performance
        users_collection.create_index("created_at")
        print("✓ Created created_at index")
        
        # Verify final state
        print("\n=== Final Collection State ===")
        indexes = list(users_collection.list_indexes())
        print(f"Total indexes: {len(indexes)}")
        for idx, index in enumerate(indexes):
            print(f"  {idx + 1}. {index}")
        
        doc_count = users_collection.count_documents({})
        print(f"Documents in collection: {doc_count}")
        
        # Test document creation
        print("\n=== Testing Document Creation ===")
        test_docs = [
            {
                "email": "test1@example.com",
                "full_name": "Test User 1",
                "hashed_password": "hashedpass123",
                "role": "user",
                "is_active": True,
                "is_verified": False
            },
            {
                "email": "test2@example.com", 
                "full_name": "Test User 2",
                "hashed_password": "hashedpass456",
                "role": "user",
                "is_active": True,
                "is_verified": False
            }
        ]
        
        # Insert test documents
        for i, doc in enumerate(test_docs, 1):
            result = users_collection.insert_one(doc)
            print(f"✓ Test document {i} inserted with ID: {result.inserted_id}")
        
        # Clean up test documents
        users_collection.delete_many({"email": {"$in": ["test1@example.com", "test2@example.com"]}})
        print("✓ Cleaned up test documents")
        
        client.close()
        print("\n🎉 Users collection completely reset! No more username index issues!")
        return True
        
    except Exception as e:
        print(f"Error during nuclear reset: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = nuclear_reset()
    sys.exit(0 if success else 1)