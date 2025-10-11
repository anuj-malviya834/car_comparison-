"""
MongoDB Indexes and Performance Optimization
Creates indexes for optimal query performance
"""

from pymongo import ASCENDING, DESCENDING, TEXT
from src.database.connection import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions


# ============================================================================
# INDEX CREATION FUNCTIONS
# ============================================================================

@handle_exceptions
def create_users_indexes():
    """Create indexes for users collection"""
    users_collection = get_users_collection()
    
    # Unique index on email for fast user lookup and uniqueness
    users_collection.create_index([("email", ASCENDING)], unique=True, name=INDEX_EMAIL_UNIQUE)
    
    # Index on role for admin/student filtering
    users_collection.create_index([("role", ASCENDING)], name="role_index")
    
    # Compound index for search queries
    users_collection.create_index([("name", TEXT), ("email", TEXT)], name="user_search_index")
    
    return True


@handle_exceptions
def create_colleges_indexes():
    """Create indexes for colleges collection"""
    colleges_collection = get_colleges_collection()
    
    # Index on college name for search and sorting
    colleges_collection.create_index([("name", ASCENDING)], name=INDEX_COLLEGE_NAME)
    
    # Compound index on location for location-based searches
    colleges_collection.create_index([
        ("location.city", ASCENDING),
        ("location.state", ASCENDING)
    ], name=INDEX_COLLEGE_LOCATION)
    
    # Index on college type for filtering
    colleges_collection.create_index([("college_type", ASCENDING)], name="college_type_index")
    
    # Index on fees for fee range queries
    colleges_collection.create_index([("fees.total", ASCENDING)], name="college_fees_index")
    
    # Index on NIRF ranking for sorting
    colleges_collection.create_index([("rankings.nirf_ranking", ASCENDING)], name="nirf_ranking_index")
    
    # Text index for full-text search
    colleges_collection.create_index([
        ("name", TEXT),
        ("description", TEXT),
        ("location.city", TEXT),
        ("location.state", TEXT)
    ], name="college_text_search")
    
    # Compound index for course searches within colleges
    colleges_collection.create_index([
        ("academics.courses.course_name", ASCENDING),
        ("academics.courses.specialization", ASCENDING)
    ], name="college_courses_index")
    
    return True


@handle_exceptions
def create_reviews_indexes():
    """Create indexes for reviews collection"""
    reviews_collection = get_reviews_collection()
    
    # Compound index for college reviews lookup
    reviews_collection.create_index([
        ("college_id", ASCENDING),
        ("status", ASCENDING),
        ("created_at", DESCENDING)
    ], name=INDEX_REVIEW_COLLEGE_USER)
    
    # Index on user_id for user's reviews
    reviews_collection.create_index([("user_id", ASCENDING)], name="review_user_index")
    
    # Index on status for moderation queries
    reviews_collection.create_index([("status", ASCENDING)], name="review_status_index")
    
    # Compound index for rating aggregations
    reviews_collection.create_index([
        ("college_id", ASCENDING),
        ("status", ASCENDING),
        ("ratings.overall", DESCENDING)
    ], name="review_ratings_index")
    
    # Unique compound index to prevent duplicate reviews
    reviews_collection.create_index([
        ("user_id", ASCENDING),
        ("college_id", ASCENDING)
    ], unique=True, name="unique_user_college_review")
    
    return True


@handle_exceptions
def create_comparisons_indexes():
    """Create indexes for comparisons collection"""
    comparisons_collection = get_comparisons_collection()
    
    # Index on user_id for user's comparisons
    comparisons_collection.create_index([
        ("user_id", ASCENDING),
        ("created_at", DESCENDING)
    ], name="comparison_user_index")
    
    # Index on college_ids for finding comparisons by college
    comparisons_collection.create_index([("college_ids", ASCENDING)], name="comparison_colleges_index")
    
    return True


@handle_exceptions
def create_favorites_indexes():
    """Create indexes for favorites collection"""
    favorites_collection = get_favorites_collection()
    
    # Compound index for user's favorites
    favorites_collection.create_index([
        ("user_id", ASCENDING),
        ("created_at", DESCENDING)
    ], name="favorite_user_index")
    
    # Index on college_id for popularity queries
    favorites_collection.create_index([("college_id", ASCENDING)], name="favorite_college_index")
    
    # Unique compound index to prevent duplicate favorites
    favorites_collection.create_index([
        ("user_id", ASCENDING),
        ("college_id", ASCENDING)
    ], unique=True, name="unique_user_college_favorite")
    
    return True


# ============================================================================
# INDEX MANAGEMENT
# ============================================================================

@handle_exceptions
def create_all_indexes():
    """Create all indexes for optimal performance"""
    print("Creating MongoDB indexes...")
    
    create_users_indexes()
    print("✅ Users indexes created")
    
    create_colleges_indexes()
    print("✅ Colleges indexes created")
    
    create_reviews_indexes()
    print("✅ Reviews indexes created")
    
    create_comparisons_indexes()
    print("✅ Comparisons indexes created")
    
    create_favorites_indexes()
    print("✅ Favorites indexes created")
    
    print("🎉 All indexes created successfully!")
    return True


@handle_exceptions
def drop_all_indexes():
    """Drop all custom indexes (useful for testing)"""
    print("Dropping all custom indexes...")
    
    collections = [
        get_users_collection(),
        get_colleges_collection(),
        get_reviews_collection(),
        get_comparisons_collection(),
        get_favorites_collection()
    ]
    
    for collection in collections:
        # Get all indexes except the default _id index
        indexes = collection.list_indexes()
        for index in indexes:
            if index['name'] != '_id_':
                collection.drop_index(index['name'])
                print(f"✅ Dropped index: {index['name']}")
    
    print("🗑️ All custom indexes dropped!")
    return True


@handle_exceptions
def list_all_indexes():
    """List all indexes for debugging"""
    collections_info = {
        'users': get_users_collection(),
        'colleges': get_colleges_collection(),
        'reviews': get_reviews_collection(),
        'comparisons': get_comparisons_collection(),
        'favorites': get_favorites_collection()
    }
    
    print("=== MONGODB INDEXES ===")
    
    for collection_name, collection in collections_info.items():
        print(f"\n{collection_name.upper()} COLLECTION:")
        indexes = collection.list_indexes()
        
        for index in indexes:
            print(f"  - {index['name']}: {index.get('key', 'N/A')}")
            if index.get('unique'):
                print(f"    (UNIQUE)")
    
    return True


# ============================================================================
# QUERY OPTIMIZATION HELPERS
# ============================================================================

@handle_exceptions
def get_optimized_sort_options():
    """Get optimized sort options based on indexes"""
    return {
        'colleges': {
            'name': [("name", ASCENDING)],
            'ranking': [("rankings.nirf_ranking", ASCENDING)],
            'fees': [("fees.total", ASCENDING)],
            'location': [("location.city", ASCENDING), ("location.state", ASCENDING)]
        },
        'reviews': {
            'latest': [("created_at", DESCENDING)],
            'rating': [("ratings.overall", DESCENDING)],
            'college_latest': [("college_id", ASCENDING), ("created_at", DESCENDING)]
        },
        'users': {
            'name': [("name", ASCENDING)],
            'email': [("email", ASCENDING)],
            'role': [("role", ASCENDING)]
        }
    }


@handle_exceptions
def get_aggregation_pipelines():
    """Pre-defined aggregation pipelines for common queries"""
    return {
        'college_rating_stats': [
            {
                "$match": {
                    "college_id": "COLLEGE_ID_PLACEHOLDER",
                    "status": REVIEW_STATUS_APPROVED
                }
            },
            {
                "$group": {
                    "_id": "$college_id",
                    "total_reviews": {"$sum": 1},
                    "average_overall": {"$avg": "$ratings.overall"},
                    "average_teaching": {"$avg": "$ratings.teaching_quality"},
                    "average_infrastructure": {"$avg": "$ratings.infrastructure"},
                    "average_placements": {"$avg": "$ratings.placements"},
                    "average_hostel": {"$avg": "$ratings.hostel"},
                    "average_student_life": {"$avg": "$ratings.student_life"}
                }
            }
        ],
        'popular_colleges_by_favorites': [
            {
                "$group": {
                    "_id": "$college_id",
                    "favorite_count": {"$sum": 1}
                }
            },
            {
                "$sort": {"favorite_count": DESCENDING}
            },
            {
                "$limit": 10
            }
        ],
        'user_activity_summary': [
            {
                "$match": {"user_id": "USER_ID_PLACEHOLDER"}
            },
            {
                "$group": {
                    "_id": "$user_id",
                    "total_reviews": {"$sum": 1},
                    "average_rating_given": {"$avg": "$ratings.overall"}
                }
            }
        ]
    }


# ============================================================================
# PERFORMANCE MONITORING
# ============================================================================

@handle_exceptions
def explain_query_performance(collection_name, query):
    """Explain query performance for optimization"""
    collection = get_collection(collection_name)
    
    explanation = collection.find(query).explain()
    
    return {
        'execution_stats': explanation.get('executionStats', {}),
        'index_used': explanation.get('winningPlan', {}).get('inputStage', {}).get('indexName'),
        'documents_examined': explanation.get('executionStats', {}).get('docsExamined'),
        'documents_returned': explanation.get('executionStats', {}).get('docsReturned'),
        'execution_time': explanation.get('executionStats', {}).get('executionTimeMillis')
    }