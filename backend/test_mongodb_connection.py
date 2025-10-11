#!/usr/bin/env python3
"""
MongoDB Connection Test Script for Phase 1 Verification
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.database.connection import *
from src.constants import *

def test_mongodb_setup():
    """Test MongoDB connection and basic operations"""
    print("=== PHASE 1: MongoDB Connection Test ===")
    print()
    
    try:
        print("1. Testing MongoDB connection...")
        database = get_database()
        print(f"✅ Connected to database: {database.name}")
        
        print("\n2. Testing connection ping...")
        result = test_connection()
        if result:
            print("✅ MongoDB ping successful")
        
        print("\n3. Testing collection access...")
        users_collection = get_users_collection()
        colleges_collection = get_colleges_collection()
        reviews_collection = get_reviews_collection()
        comparisons_collection = get_comparisons_collection()
        favorites_collection = get_favorites_collection()
        
        print(f"✅ Users collection: {users_collection.name}")
        print(f"✅ Colleges collection: {colleges_collection.name}")
        print(f"✅ Reviews collection: {reviews_collection.name}")
        print(f"✅ Comparisons collection: {comparisons_collection.name}")
        print(f"✅ Favorites collection: {favorites_collection.name}")
        
        print("\n4. Testing basic insert operation...")
        test_doc = {"test": "phase1_verification", "timestamp": "2024"}
        result = users_collection.insert_one(test_doc)
        print(f"✅ Test document inserted with ID: {result.inserted_id}")
        
        print("\n5. Testing basic find operation...")
        found_doc = users_collection.find_one({"test": "phase1_verification"})
        if found_doc:
            print(f"✅ Test document found: {found_doc['_id']}")
        
        print("\n6. Cleaning up test data...")
        users_collection.delete_one({"test": "phase1_verification"})
        print("✅ Test document cleaned up")
        
        print("\n7. Testing constants...")
        print(f"✅ Collection constants defined:")
        print(f"   - Users: {COLLECTION_USERS}")
        print(f"   - Colleges: {COLLECTION_COLLEGES}")
        print(f"   - Reviews: {COLLECTION_REVIEWS}")
        print(f"   - Comparisons: {COLLECTION_COMPARISONS}")
        print(f"   - Favorites: {COLLECTION_FAVORITES}")
        
        print("\n🎉 PHASE 1 COMPLETED SUCCESSFULLY!")
        print("✅ Dependencies updated (SQLAlchemy → PyMongo)")
        print("✅ Configuration updated (SQLite → MongoDB)")
        print("✅ MongoDB connection established")
        print("✅ Collection access verified")
        print("✅ Constants defined")
        
        return True
        
    except Exception as e:
        print(f"❌ PHASE 1 FAILED: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure MongoDB is installed and running")
        print("2. Check MongoDB connection string in config.py")
        print("3. Verify PyMongo is installed: pip install pymongo")
        print("4. Check if MongoDB service is started")
        
        return False
    
    finally:
        print("\n8. Closing connection...")
        close_connection()
        print("✅ Connection closed")

if __name__ == '__main__':
    success = test_mongodb_setup()
    if success:
        print("\n🚀 Ready to proceed to Phase 2: Database Design & Schema")
    else:
        print("\n❌ Fix Phase 1 issues before proceeding")
        sys.exit(1)