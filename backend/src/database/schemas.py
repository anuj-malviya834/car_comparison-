"""
MongoDB Document Schemas for College Comparison Application
Defines the structure and validation rules for all collections
"""

from datetime import datetime
from bson import ObjectId
from src.constants import *
from src.utils.exception_handler import handle_exceptions

# ============================================================================
# SCHEMA DEFINITIONS
# ============================================================================

def users_schema():
    """
    Users Collection Schema
    Stores user authentication and profile data
    """
    return {
        "_id": "ObjectId",  # MongoDB auto-generated
        "name": "string",
        "email": "string",  # unique index
        "password_hash": "string",
        "role": "string",  # student|admin
        "preferences": {
            "courses": ["array of strings"],
            "locations": ["array of strings"],
            "budget_min": "number",
            "budget_max": "number"
        },
        "created_at": "datetime",
        "updated_at": "datetime"
    }


def colleges_schema():
    """
    Colleges Collection Schema
    Stores college information with embedded courses
    """
    return {
        "_id": "ObjectId",
        "name": "string",
        "location": {
            "city": "string",
            "state": "string"
        },
        "college_type": "string",  # private|government|deemed
        "established_year": "number",
        "contact": {
            "website": "string",
            "phone": "string",
            "email": "string"
        },
        "fees": {
            "tuition": "number",
            "hostel": "number",
            "other": "number",
            "total": "number"  # calculated field
        },
        "academics": {
            "courses": [
                {
                    "course_name": "string",
                    "specialization": "string",
                    "duration": "string",
                    "degree_type": "string",
                    "course_fee": "number",
                    "eligibility": "string",
                    "entrance_exams": ["array of strings"]
                }
            ]
        },
        "placements": {
            "percentage": "number",
            "average_salary": "number",
            "highest_salary": "number",
            "top_recruiters": ["array of strings"]
        },
        "infrastructure": {
            "facilities": ["array of strings"],
            "hostel_available": "boolean"
        },
        "rankings": {
            "nirf_ranking": "number"
        },
        "accreditations": ["array of strings"],
        "description": "string",
        "media": {
            "image_url": "string",
            "brochure_url": "string"
        },
        "created_at": "datetime",
        "updated_at": "datetime"
    }


def reviews_schema():
    """
    Reviews Collection Schema
    Stores user reviews with college/user references
    """
    return {
        "_id": "ObjectId",
        "user_id": "ObjectId",  # reference to users collection
        "college_id": "ObjectId",  # reference to colleges collection
        "ratings": {
            "overall": "number",  # 1-5
            "teaching_quality": "number",
            "infrastructure": "number",
            "placements": "number",
            "hostel": "number",
            "student_life": "number"
        },
        "content": {
            "title": "string",
            "comment": "string"
        },
        "status": "string",  # pending|approved|rejected
        "moderation": {
            "moderated_by": "ObjectId",  # admin user_id
            "moderated_at": "datetime"
        },
        "created_at": "datetime",
        "updated_at": "datetime"
    }


def comparisons_schema():
    """
    Comparisons Collection Schema
    Stores user's saved college comparisons
    """
    return {
        "_id": "ObjectId",
        "user_id": "ObjectId",  # reference to users collection
        "name": "string",
        "college_ids": ["array of ObjectIds"],  # references to colleges
        "created_at": "datetime"
    }


def favorites_schema():
    """
    Favorites Collection Schema
    Stores user's favorite colleges
    """
    return {
        "_id": "ObjectId",
        "user_id": "ObjectId",  # reference to users collection
        "college_id": "ObjectId",  # reference to colleges collection
        "created_at": "datetime"
    }


# ============================================================================
# DATA RELATIONSHIP STRATEGY
# ============================================================================

def get_relationship_strategy():
    """
    Defines how data relationships are handled in MongoDB
    """
    return {
        "embedded_documents": {
            "colleges.academics.courses": "1-to-many, embedded for performance",
            "colleges.contact": "1-to-1, embedded for atomicity",
            "colleges.fees": "1-to-1, embedded for calculations",
            "colleges.placements": "1-to-1, embedded for grouping",
            "colleges.infrastructure": "1-to-1, embedded for organization",
            "reviews.ratings": "1-to-1, embedded for atomic updates",
            "reviews.content": "1-to-1, embedded for organization",
            "users.preferences": "1-to-1, embedded for user settings"
        },
        "referenced_documents": {
            "reviews.user_id": "Many-to-one reference to users",
            "reviews.college_id": "Many-to-one reference to colleges", 
            "comparisons.user_id": "Many-to-one reference to users",
            "comparisons.college_ids": "Many-to-many references to colleges",
            "favorites.user_id": "Many-to-one reference to users",
            "favorites.college_id": "Many-to-one reference to colleges"
        },
        "rationale": {
            "embed_courses": "Courses are tightly coupled with colleges, rarely accessed independently",
            "reference_reviews": "Reviews can be large, need independent querying and pagination",
            "reference_users": "User data accessed independently, normalized for consistency",
            "embed_contact_fees": "Small, frequently accessed together with college data"
        }
    }


# ============================================================================
# VALIDATION RULES
# ============================================================================

@handle_exceptions
def validate_user_document(user_doc):
    """Validate user document structure"""
    required_fields = ['name', 'email', 'password_hash', 'role']
    
    for field in required_fields:
        if field not in user_doc:
            return False, f"Missing required field: {field}"
    
    if user_doc['role'] not in VALID_ROLES:
        return False, f"Invalid role: {user_doc['role']}"
    
    return True, "Valid"


@handle_exceptions
def validate_college_document(college_doc):
    """Validate college document structure"""
    required_fields = ['name', 'location', 'college_type']
    
    for field in required_fields:
        if field not in college_doc:
            return False, f"Missing required field: {field}"
    
    if college_doc['college_type'] not in VALID_COLLEGE_TYPES:
        return False, f"Invalid college type: {college_doc['college_type']}"
    
    if 'location' in college_doc:
        if 'city' not in college_doc['location'] or 'state' not in college_doc['location']:
            return False, "Location must have city and state"
    
    return True, "Valid"


@handle_exceptions
def validate_review_document(review_doc):
    """Validate review document structure"""
    required_fields = ['user_id', 'college_id', 'ratings', 'status']
    
    for field in required_fields:
        if field not in review_doc:
            return False, f"Missing required field: {field}"
    
    if review_doc['status'] not in VALID_REVIEW_STATUS:
        return False, f"Invalid review status: {review_doc['status']}"
    
    if 'ratings' in review_doc and 'overall' in review_doc['ratings']:
        rating = review_doc['ratings']['overall']
        if not (MIN_RATING <= rating <= MAX_RATING):
            return False, f"Invalid rating: {rating}"
    
    return True, "Valid"


# ============================================================================
# DOCUMENT HELPERS
# ============================================================================

@handle_exceptions
def create_user_document(name, email, password_hash, role=ROLE_STUDENT):
    """Create a properly structured user document"""
    return {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "role": role,
        "preferences": {
            "courses": [],
            "locations": [],
            "budget_min": None,
            "budget_max": None
        },
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


@handle_exceptions
def create_college_document(name, city, state, college_type):
    """Create a properly structured college document"""
    return {
        "name": name,
        "location": {
            "city": city,
            "state": state
        },
        "college_type": college_type,
        "established_year": None,
        "contact": {
            "website": None,
            "phone": None,
            "email": None
        },
        "fees": {
            "tuition": 0,
            "hostel": 0,
            "other": 0,
            "total": 0
        },
        "academics": {
            "courses": []
        },
        "placements": {
            "percentage": None,
            "average_salary": None,
            "highest_salary": None,
            "top_recruiters": []
        },
        "infrastructure": {
            "facilities": [],
            "hostel_available": False
        },
        "rankings": {
            "nirf_ranking": None
        },
        "accreditations": [],
        "description": None,
        "media": {
            "image_url": None,
            "brochure_url": None
        },
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


@handle_exceptions
def create_review_document(user_id, college_id, overall_rating):
    """Create a properly structured review document"""
    return {
        "user_id": ObjectId(user_id),
        "college_id": ObjectId(college_id),
        "ratings": {
            "overall": overall_rating,
            "teaching_quality": None,
            "infrastructure": None,
            "placements": None,
            "hostel": None,
            "student_life": None
        },
        "content": {
            "title": None,
            "comment": None
        },
        "status": REVIEW_STATUS_PENDING,
        "moderation": {
            "moderated_by": None,
            "moderated_at": None
        },
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


@handle_exceptions
def create_comparison_document(user_id, name, college_ids):
    """Create a properly structured comparison document"""
    return {
        "user_id": ObjectId(user_id),
        "name": name,
        "college_ids": [ObjectId(cid) for cid in college_ids],
        "created_at": datetime.utcnow()
    }


@handle_exceptions
def create_favorite_document(user_id, college_id):
    """Create a properly structured favorite document"""
    return {
        "user_id": ObjectId(user_id),
        "college_id": ObjectId(college_id),
        "created_at": datetime.utcnow()
    }