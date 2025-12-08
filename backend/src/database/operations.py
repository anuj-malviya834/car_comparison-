"""
Pure PyMongo Database Operations
Following backend rules: functions 10-20 lines, @handle_exceptions decorator
"""

from bson import ObjectId
from datetime import datetime
from pymongo import ASCENDING, DESCENDING
from src.database.connection import *
from src.database.schemas import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions


# ============================================================================
# USER OPERATIONS
# ============================================================================

@handle_exceptions
def create_user_db(name, email, password_hash, role=ROLE_STUDENT):
    """Create new user in MongoDB"""
    users_collection = get_users_collection()
    
    user_doc = create_user_document(name, email, password_hash, role)
    result = users_collection.insert_one(user_doc)
    
    user_doc['_id'] = result.inserted_id
    return user_doc


@handle_exceptions
def find_user_by_email_db(email):
    """Find user by email address"""
    users_collection = get_users_collection()
    return users_collection.find_one({"email": email})


@handle_exceptions
def find_user_by_id_db(user_id):
    """Find user by ObjectId"""
    users_collection = get_users_collection()
    return users_collection.find_one({"_id": ObjectId(user_id)})


@handle_exceptions
def update_user_db(user_id, updates):
    """Update user document with provided data"""
    users_collection = get_users_collection()
    
    updates['updated_at'] = datetime.utcnow()
    result = users_collection  (
        {"_id": ObjectId(user_id)},
        {"$set": updates}
    )
    
    return result.modified_count > 0


@handle_exceptions
def update_user_password_db(user_id, password_hash):
    """Update user password hash"""
    users_collection = get_users_collection()
    
    result = users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"password_hash": password_hash, "updated_at": datetime.utcnow()}}
    )
    
    return result.modified_count > 0


@handle_exceptions
def delete_user_db(user_id):
    """Delete user from database"""
    users_collection = get_users_collection()
    
    user = users_collection.find_one({"_id": ObjectId(user_id)})
    result = users_collection.delete_one({"_id": ObjectId(user_id)})
    
    return user['email'] if user else None


@handle_exceptions
def fetch_users_paginated_db(page, per_page, search_term=None, role_filter=None):
    """Fetch paginated users with optional filters"""
    users_collection = get_users_collection()
    
    query = {}
    if search_term:
        query["$text"] = {"$search": search_term}
    if role_filter and role_filter != 'all':
        query["role"] = role_filter
    
    total = users_collection.count_documents(query)
    skip = (page - 1) * per_page
    
    users = list(users_collection.find(query)
                 .sort("created_at", DESCENDING)
                 .skip(skip)
                 .limit(per_page))
    
    pages = (total + per_page - 1) // per_page
    return users, total, pages


@handle_exceptions
def update_user_role_db(user_id, new_role):
    """Update user role in database"""
    users_collection = get_users_collection()
    
    user = users_collection.find_one({"_id": ObjectId(user_id)})
    old_role = user['role'] if user else None
    
    users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"role": new_role, "updated_at": datetime.utcnow()}}
    )
    
    return user, old_role


@handle_exceptions
def count_admin_users_db():
    """Count total admin users"""
    users_collection = get_users_collection()
    return users_collection.count_documents({"role": ROLE_ADMIN})


@handle_exceptions
def count_total_users_db():
    """Count all users"""
    users_collection = get_users_collection()
    return users_collection.count_documents({})


@handle_exceptions
def count_users_before_date_db(date):
    """Count users created before specific date"""
    users_collection = get_users_collection()
    return users_collection.count_documents({"created_at": {"$lte": date}})


# ============================================================================
# COLLEGE OPERATIONS
# ============================================================================

@handle_exceptions
def create_college_db(college_data):
    """Create new college in MongoDB"""
    colleges_collection = get_colleges_collection()
    
    college_doc = create_college_document(
        college_data['name'],
        college_data['location']['city'],
        college_data['location']['state'],
        college_data['college_type']
    )
    
    # Update with additional data
    college_doc.update(college_data)
    college_doc['updated_at'] = datetime.utcnow()
    
    result = colleges_collection.insert_one(college_doc)
    college_doc['_id'] = result.inserted_id
    return college_doc


@handle_exceptions
def find_college_by_id_db(college_id):
    """Find college by ObjectId"""
    colleges_collection = get_colleges_collection()
    return colleges_collection.find_one({"_id": ObjectId(college_id)})


@handle_exceptions
def find_college_by_name_city_db(name, city):
    """Find college by name and city"""
    colleges_collection = get_colleges_collection()
    return colleges_collection.find_one({
        "name": name,
        "location.city": city
    })


@handle_exceptions
def update_college_db(college_id, updates):
    """Update college document"""
    colleges_collection = get_colleges_collection()
    
    updates['updated_at'] = datetime.utcnow()
    result = colleges_collection.update_one(
        {"_id": ObjectId(college_id)},
        {"$set": updates}
    )
    
    return result.modified_count > 0


@handle_exceptions
def delete_college_db(college_id):
    """Delete college from database"""
    colleges_collection = get_colleges_collection()
    
    college = colleges_collection.find_one({"_id": ObjectId(college_id)})
    result = colleges_collection.delete_one({"_id": ObjectId(college_id)})
    
    return college['name'] if college else None


@handle_exceptions
def fetch_colleges_filtered_db(filters, page, per_page):
    """Fetch colleges with filters and pagination"""
    colleges_collection = get_colleges_collection()
    
    query = {}
    if filters.get('search'):
        query["$text"] = {"$search": filters['search']}
    if filters.get('city'):
        query["location.city"] = {"$regex": filters['city'], "$options": "i"}
    if filters.get('state'):
        query["location.state"] = {"$regex": filters['state'], "$options": "i"}
    if filters.get('college_type'):
        query["college_type"] = filters['college_type']
    if filters.get('min_fee') and filters.get('max_fee'):
        query["fees.total"] = {"$gte": filters['min_fee'], "$lte": filters['max_fee']}
    
    total = colleges_collection.count_documents(query)
    skip = (page - 1) * per_page
    
    colleges = list(colleges_collection.find(query)
                   .sort("name", ASCENDING)
                   .skip(skip)
                   .limit(per_page))
    
    pages = (total + per_page - 1) // per_page
    return colleges, total, pages


@handle_exceptions
def search_colleges_db(search_term):
    """Search colleges by text"""
    colleges_collection = get_colleges_collection()
    
    return list(colleges_collection.find(
        {"$text": {"$search": search_term}}
    ).limit(10))


@handle_exceptions
def fetch_distinct_cities_db():
    """Fetch all distinct cities"""
    colleges_collection = get_colleges_collection()
    return colleges_collection.distinct("location.city")


@handle_exceptions
def fetch_distinct_states_db():
    """Fetch all distinct states"""
    colleges_collection = get_colleges_collection()
    return colleges_collection.distinct("location.state")


@handle_exceptions
def fetch_distinct_course_names_db():
    """Fetch all distinct course names"""
    colleges_collection = get_colleges_collection()
    return colleges_collection.distinct("academics.courses.course_name")


@handle_exceptions
def count_total_colleges_db():
    """Count all colleges"""
    colleges_collection = get_colleges_collection()
    return colleges_collection.count_documents({})


# ============================================================================
# COURSE OPERATIONS (Embedded in Colleges)
# ============================================================================

@handle_exceptions
def add_course_to_college_db(college_id, course_data):
    """Add course to college's embedded courses array"""
    colleges_collection = get_colleges_collection()
    
    result = colleges_collection.update_one(
        {"_id": ObjectId(college_id)},
        {
            "$push": {"academics.courses": course_data},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    return result.modified_count > 0


@handle_exceptions
def update_course_in_college_db(college_id, course_index, course_data):
    """Update specific course in college"""
    colleges_collection = get_colleges_collection()
    
    update_fields = {}
    for key, value in course_data.items():
        update_fields[f"academics.courses.{course_index}.{key}"] = value
    
    update_fields["updated_at"] = datetime.utcnow()
    
    result = colleges_collection.update_one(
        {"_id": ObjectId(college_id)},
        {"$set": update_fields}
    )
    
    return result.modified_count > 0


@handle_exceptions
def remove_course_from_college_db(college_id, course_name, specialization):
    """Remove course from college's courses array"""
    colleges_collection = get_colleges_collection()
    
    result = colleges_collection.update_one(
        {"_id": ObjectId(college_id)},
        {
            "$pull": {
                "academics.courses": {
                    "course_name": course_name,
                    "specialization": specialization or ""
                }
            },
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    return result.modified_count > 0


# ============================================================================
# REVIEW OPERATIONS
# ============================================================================

@handle_exceptions
def create_review_db(review_data):
    """Create new review in MongoDB"""
    reviews_collection = get_reviews_collection()
    
    review_doc = create_review_document(
        review_data['user_id'],
        review_data['college_id'],
        review_data['ratings']['overall']
    )
    
    # Update with additional data
    review_doc.update(review_data)
    
    result = reviews_collection.insert_one(review_doc)
    review_doc['_id'] = result.inserted_id
    return review_doc


@handle_exceptions
def find_review_by_id_db(review_id):
    """Find review by ObjectId"""
    reviews_collection = get_reviews_collection()
    return reviews_collection.find_one({"_id": ObjectId(review_id)})


@handle_exceptions
def find_review_by_user_college_db(user_id, college_id):
    """Find review by user and college"""
    reviews_collection = get_reviews_collection()
    return reviews_collection.find_one({
        "user_id": ObjectId(user_id),
        "college_id": ObjectId(college_id)
    })


@handle_exceptions
def update_review_db(review_id, updates):
    """Update review document"""
    reviews_collection = get_reviews_collection()
    
    updates['updated_at'] = datetime.utcnow()
    result = reviews_collection.update_one(
        {"_id": ObjectId(review_id)},
        {"$set": updates}
    )
    
    return result.modified_count > 0


@handle_exceptions
def delete_review_db(review_id):
    """Delete review from database"""
    reviews_collection = get_reviews_collection()
    
    review = reviews_collection.find_one({"_id": ObjectId(review_id)})
    result = reviews_collection.delete_one({"_id": ObjectId(review_id)})
    
    return review if result.deleted_count > 0 else None


@handle_exceptions
def fetch_college_reviews_db(college_id, status, page, per_page):
    """Fetch reviews for specific college"""
    reviews_collection = get_reviews_collection()
    
    query = {"college_id": ObjectId(college_id), "status": status}
    total = reviews_collection.count_documents(query)
    skip = (page - 1) * per_page
    
    reviews = list(reviews_collection.find(query)
                  .sort("created_at", DESCENDING)
                  .skip(skip)
                  .limit(per_page))
    
    pages = (total + per_page - 1) // per_page
    has_next = page * per_page < total
    has_prev = page > 1
    
    return reviews, total, pages, has_next, has_prev


@handle_exceptions
def fetch_user_reviews_db(user_id, page, per_page):
    """Fetch reviews by specific user"""
    reviews_collection = get_reviews_collection()
    
    query = {"user_id": ObjectId(user_id)}
    total = reviews_collection.count_documents(query)
    skip = (page - 1) * per_page
    
    reviews = list(reviews_collection.find(query)
                  .sort("created_at", DESCENDING)
                  .skip(skip)
                  .limit(per_page))
    
    pages = (total + per_page - 1) // per_page
    has_next = page * per_page < total
    has_prev = page > 1
    
    return reviews, total, pages, has_next, has_prev


@handle_exceptions
def fetch_pending_reviews_db(page, per_page):
    """Fetch pending reviews for moderation"""
    reviews_collection = get_reviews_collection()
    
    query = {"status": REVIEW_STATUS_PENDING}
    total = reviews_collection.count_documents(query)
    skip = (page - 1) * per_page
    
    reviews = list(reviews_collection.find(query)
                  .sort("created_at", DESCENDING)
                  .skip(skip)
                  .limit(per_page))
    
    pages = (total + per_page - 1) // per_page
    has_next = page * per_page < total
    has_prev = page > 1
    
    return reviews, total, pages, has_next, has_prev


@handle_exceptions
def update_review_status_db(review_id, new_status, moderator_id=None):
    """Update review status for moderation"""
    reviews_collection = get_reviews_collection()
    
    updates = {
        "status": new_status,
        "updated_at": datetime.utcnow()
    }
    
    if moderator_id:
        updates["moderation.moderated_by"] = ObjectId(moderator_id)
        updates["moderation.moderated_at"] = datetime.utcnow()
    
    result = reviews_collection.update_one(
        {"_id": ObjectId(review_id)},
        {"$set": updates}
    )
    
    return result.modified_count > 0


@handle_exceptions
def count_total_reviews_db():
    """Count all reviews"""
    reviews_collection = get_reviews_collection()
    return reviews_collection.count_documents({})


@handle_exceptions
def count_approved_reviews_db():
    """Count approved reviews"""
    reviews_collection = get_reviews_collection()
    return reviews_collection.count_documents({"status": REVIEW_STATUS_APPROVED})


# ============================================================================
# AGGREGATION OPERATIONS
# ============================================================================

@handle_exceptions
def get_college_rating_stats_db(college_id):
    """Get rating statistics for college using aggregation"""
    reviews_collection = get_reviews_collection()
    
    pipeline = [
        {
            "$match": {
                "college_id": ObjectId(college_id),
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
                "average_student_life": {"$avg": "$ratings.student_life"},
                # Calculate rating distribution
                "rating_5_count": {
                    "$sum": {
                        "$cond": [
                            {"$gte": ["$ratings.overall", 4.5]},
                            1,
                            0
                        ]
                    }
                },
                "rating_4_count": {
                    "$sum": {
                        "$cond": [
                            {"$and": [
                                {"$gte": ["$ratings.overall", 3.5]},
                                {"$lt": ["$ratings.overall", 4.5]}
                            ]},
                            1,
                            0
                        ]
                    }
                },
                "rating_3_count": {
                    "$sum": {
                        "$cond": [
                            {"$and": [
                                {"$gte": ["$ratings.overall", 2.5]},
                                {"$lt": ["$ratings.overall", 3.5]}
                            ]},
                            1,
                            0
                        ]
                    }
                },
                "rating_2_count": {
                    "$sum": {
                        "$cond": [
                            {"$and": [
                                {"$gte": ["$ratings.overall", 1.5]},
                                {"$lt": ["$ratings.overall", 2.5]}
                            ]},
                            1,
                            0
                        ]
                    }
                },
                "rating_1_count": {
                    "$sum": {
                        "$cond": [
                            {"$lt": ["$ratings.overall", 1.5]},
                            1,
                            0
                        ]
                    }
                }
            }
        },
        {
            "$addFields": {
                "rating_distribution": {
                    "5": "$rating_5_count",
                    "4": "$rating_4_count", 
                    "3": "$rating_3_count",
                    "2": "$rating_2_count",
                    "1": "$rating_1_count"
                }
            }
        },
        {
            "$project": {
                "total_reviews": 1,
                "average_overall": 1,
                "average_teaching": 1,
                "average_infrastructure": 1,
                "average_placements": 1,
                "average_hostel": 1,
                "average_student_life": 1,
                "rating_distribution": 1
            }
        }
    ]
    
    result = list(reviews_collection.aggregate(pipeline))
    return result[0] if result else None


# ============================================================================
# COMPARISON OPERATIONS
# ============================================================================

@handle_exceptions
def create_comparison_db(user_id, name, college_ids):
    """Create new comparison in MongoDB"""
    comparisons_collection = get_comparisons_collection()
    
    comparison_doc = create_comparison_document(user_id, name, college_ids)
    result = comparisons_collection.insert_one(comparison_doc)
    
    comparison_doc['_id'] = result.inserted_id
    return comparison_doc


@handle_exceptions
def find_comparison_by_id_db(comparison_id):
    """Find comparison by ObjectId"""
    comparisons_collection = get_comparisons_collection()
    return comparisons_collection.find_one({"_id": ObjectId(comparison_id)})


@handle_exceptions
def find_user_comparison_db(comparison_id, user_id):
    """Find comparison by ID and user"""
    comparisons_collection = get_comparisons_collection()
    return comparisons_collection.find_one({
        "_id": ObjectId(comparison_id),
        "user_id": ObjectId(user_id)
    })


@handle_exceptions
def fetch_user_comparisons_db(user_id):
    """Fetch all comparisons for a user"""
    comparisons_collection = get_comparisons_collection()
    
    return list(comparisons_collection.find({"user_id": ObjectId(user_id)})
               .sort("created_at", DESCENDING))


@handle_exceptions
def delete_comparison_db(comparison_id):
    """Delete comparison from database"""
    comparisons_collection = get_comparisons_collection()
    
    comparison = comparisons_collection.find_one({"_id": ObjectId(comparison_id)})
    result = comparisons_collection.delete_one({"_id": ObjectId(comparison_id)})
    
    return comparison['name'] if comparison else None


@handle_exceptions
def count_total_comparisons_db():
    """Count all comparisons"""
    comparisons_collection = get_comparisons_collection()
    return comparisons_collection.count_documents({})


# ============================================================================
# FAVORITES OPERATIONS
# ============================================================================

@handle_exceptions
def create_favorite_db(user_id, college_id):
    """Create new favorite in MongoDB"""
    favorites_collection = get_favorites_collection()
    
    favorite_doc = create_favorite_document(user_id, college_id)
    result = favorites_collection.insert_one(favorite_doc)
    
    favorite_doc['_id'] = result.inserted_id
    return favorite_doc


@handle_exceptions
def find_user_favorite_db(user_id, college_id):
    """Find specific favorite by user and college"""
    favorites_collection = get_favorites_collection()
    return favorites_collection.find_one({
        "user_id": ObjectId(user_id),
        "college_id": ObjectId(college_id)
    })


@handle_exceptions
def fetch_user_favorites_db(user_id, limit=None):
    """Fetch user's favorite colleges"""
    favorites_collection = get_favorites_collection()
    
    query_result = favorites_collection.find({"user_id": ObjectId(user_id)}).sort("created_at", DESCENDING)
    
    if limit:
        query_result = query_result.limit(limit)
    
    return list(query_result)


@handle_exceptions
def delete_favorite_db(user_id, college_id):
    """Delete favorite from database"""
    favorites_collection = get_favorites_collection()
    
    result = favorites_collection.delete_one({
        "user_id": ObjectId(user_id),
        "college_id": ObjectId(college_id)
    })
    
    return result.deleted_count > 0


@handle_exceptions
def count_user_favorites_db(user_id):
    """Count user's favorites"""
    favorites_collection = get_favorites_collection()
    return favorites_collection.count_documents({"user_id": ObjectId(user_id)})


@handle_exceptions
def count_college_favorites_db(college_id):
    """Count favorites for specific college"""
    favorites_collection = get_favorites_collection()
    return favorites_collection.count_documents({"college_id": ObjectId(college_id)})


# ============================================================================
# DASHBOARD AGGREGATION OPERATIONS
# ============================================================================

@handle_exceptions
def fetch_user_activity_summary_db(user_id):
    """Fetch user activity summary using aggregation"""
    reviews_collection = get_reviews_collection()
    
    pipeline = [
        {"$match": {"user_id": ObjectId(user_id)}},
        {
            "$group": {
                "_id": "$user_id",
                "total_reviews": {"$sum": 1},
                "average_rating_given": {"$avg": "$ratings.overall"}
            }
        }
    ]
    
    result = list(reviews_collection.aggregate(pipeline))
    return result[0] if result else None


@handle_exceptions
def fetch_popular_colleges_db(limit=10):
    """Fetch popular colleges by favorites count"""
    favorites_collection = get_favorites_collection()
    
    pipeline = [
        {
            "$group": {
                "_id": "$college_id",
                "favorite_count": {"$sum": 1}
            }
        },
        {"$sort": {"favorite_count": DESCENDING}},
        {"$limit": limit}
    ]
    
    return list(favorites_collection.aggregate(pipeline))


@handle_exceptions
def fetch_recent_favorites_with_colleges_db(user_id, limit=5):
    """Fetch recent favorites with college details using lookup"""
    favorites_collection = get_favorites_collection()
    
    pipeline = [
        {"$match": {"user_id": ObjectId(user_id)}},
        {"$sort": {"created_at": DESCENDING}},
        {"$limit": limit},
        {
            "$lookup": {
                "from": COLLECTION_COLLEGES,
                "localField": "college_id",
                "foreignField": "_id",
                "as": "college"
            }
        },
        {"$unwind": "$college"}
    ]
    
    return list(favorites_collection.aggregate(pipeline))


@handle_exceptions
def fetch_recent_reviews_with_colleges_db(user_id, limit=5):
    """Fetch recent reviews with college details using lookup"""
    reviews_collection = get_reviews_collection()
    
    pipeline = [
        {"$match": {"user_id": ObjectId(user_id)}},
        {"$sort": {"created_at": DESCENDING}},
        {"$limit": limit},
        {
            "$lookup": {
                "from": COLLECTION_COLLEGES,
                "localField": "college_id",
                "foreignField": "_id",
                "as": "college"
            }
        },
        {"$unwind": "$college"}
    ]
    
    return list(reviews_collection.aggregate(pipeline))


# ============================================================================
# UTILITY OPERATIONS
# ============================================================================

@handle_exceptions
def fetch_colleges_by_ids_db(college_ids):
    """Fetch multiple colleges by ObjectIds"""
    colleges_collection = get_colleges_collection()
    
    object_ids = [ObjectId(cid) for cid in college_ids]
    return list(colleges_collection.find({"_id": {"$in": object_ids}}))


@handle_exceptions
def fetch_users_by_ids_db(user_ids):
    """Fetch multiple users by ObjectIds"""
    users_collection = get_users_collection()
    
    object_ids = [ObjectId(uid) for uid in user_ids]
    return list(users_collection.find({"_id": {"$in": object_ids}}))


@handle_exceptions
def check_collection_exists_db(collection_name):
    """Check if collection exists in database"""
    database = get_database()
    return collection_name in database.list_collection_names()


@handle_exceptions
def get_collection_stats_db(collection_name):
    """Get statistics for a collection"""
    database = get_database()
    return database.command("collStats", collection_name)


@handle_exceptions
def create_indexes_if_not_exist_db():
    """Create indexes if they don't exist"""
    from src.database.indexes import create_all_indexes
    return create_all_indexes()


# ============================================================================
# CONVERSION HELPERS (for backward compatibility)
# ============================================================================

@handle_exceptions
def convert_doc_to_dict(doc):
    """Convert MongoDB document to dictionary with string IDs"""
    if not doc:
        return None
    
    # Convert ObjectId to string for JSON serialization
    if '_id' in doc:
        doc['id'] = str(doc['_id'])
        del doc['_id']
    
    # Convert nested ObjectIds and datetime objects
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            doc[key] = str(value)
        elif isinstance(value, datetime):
            doc[key] = value.isoformat()
        elif isinstance(value, list):
            doc[key] = [
                str(item) if isinstance(item, ObjectId) 
                else item.isoformat() if isinstance(item, datetime)
                else convert_doc_to_dict(item) if isinstance(item, dict)
                else item 
                for item in value
            ]
        elif isinstance(value, dict):
            doc[key] = convert_doc_to_dict(value)
    
    return doc


@handle_exceptions
def convert_docs_to_dicts(docs):
    """Convert list of MongoDB documents to dictionaries"""
    return [convert_doc_to_dict(doc.copy()) for doc in docs]