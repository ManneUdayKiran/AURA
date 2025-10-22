#!/usr/bin/env python3
"""
Final fix - remove username index and restart clean
"""
from pymongo import MongoClient
import sys

def final_fix():
    """Final fix for the username index issue"""
    try:
        # Connect directly to MongoDB
        client = MongoClient("mongodb://localhost:27017")
        db = client["aura_db"]
        users_collection = db.users
        
        print("=== Final Username Index Removal ===")
        
        # Drop username index by all possible names
        index_names = ["username_1", "username", "users_username_1"]
        
        for index_name in index_names:
            try:
                users_collection.drop_index(index_name)
                print(f"✓ Dropped index: {index_name}")
            except Exception as e:
                print(f"- Index '{index_name}' not found or already dropped")
        
        # Drop by index pattern
        try:
            users_collection.drop_index([("username", 1)])
            print("✓ Dropped username index by pattern")
        except Exception as e:
            print("- Username index pattern not found")
        
        # List remaining indexes
        print("\nRemaining indexes:")
        for index in users_collection.list_indexes():
            print(f"  - {index}")
            
        # Drop the entire collection if needed (nuclear option)
        doc_count = users_collection.count_documents({})
        print(f"\nUsers in collection: {doc_count}")
        
        if doc_count == 0:
            print("Collection is empty, dropping it to ensure clean state...")
            users_collection.drop()
            print("✓ Collection dropped and will be recreated fresh")
        
        client.close()
        print("\n🎉 Database is now clean! Restart your backend server.")
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = final_fix()
    sys.exit(0 if success else 1)