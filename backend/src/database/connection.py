from pymongo import MongoClient
from src.config import Config
from src.constants import *
from src.utils.exception_handler import handle_exceptions

# Global MongoDB client and database instances
_mongo_client = None
_database = None


@handle_exceptions
def connect_to_mongodb():
    """Establish connection to MongoDB"""
    global _mongo_client, _database
    
    _mongo_client = MongoClient(Config.MONGODB_URI)
    _database = _mongo_client[Config.DATABASE_NAME]
    
    return _database


@handle_exceptions
def get_database():
    """Get MongoDB database instance"""
    global _database
    
    if _database is None:
        _database = connect_to_mongodb()
    
    return _database


@handle_exceptions
def get_collection(collection_name):
    """Get specific collection from database"""
    database = get_database()
    return database[collection_name]


@handle_exceptions
def get_users_collection():
    """Get users collection"""
    return get_collection(COLLECTION_USERS)


@handle_exceptions
def get_colleges_collection():
    """Get colleges collection"""
    return get_collection(COLLECTION_COLLEGES)


@handle_exceptions
def get_reviews_collection():
    """Get reviews collection"""
    return get_collection(COLLECTION_REVIEWS)


@handle_exceptions
def get_comparisons_collection():
    """Get comparisons collection"""
    return get_collection(COLLECTION_COMPARISONS)


@handle_exceptions
def get_favorites_collection():
    """Get favorites collection"""
    return get_collection(COLLECTION_FAVORITES)


@handle_exceptions
def close_connection():
    """Close MongoDB connection"""
    global _mongo_client
    
    if _mongo_client:
        _mongo_client.close()
        _mongo_client = None
        _database = None


@handle_exceptions
def test_connection():
    """Test MongoDB connection"""
    database = get_database()
    
    # Ping the database
    database.command('ping')
    
    return True