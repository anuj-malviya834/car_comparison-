from src.database.college_operations import (
    fetch_colleges_filtered, find_college_by_id, find_college_by_name_city,
    insert_college, update_college_data, remove_college, search_colleges_by_term,
    fetch_distinct_cities, fetch_distinct_states, fetch_distinct_course_names,
    fetch_fee_range, find_courses_by_college, find_course_duplicate, insert_course,
    update_course_data, remove_course, find_course_by_id
)
from src.utils.exception_handler import AppException
from src.utils.logger import logger


def get_colleges_list(page=1, per_page=10, filters=None):
    """Get paginated list of colleges with filtering"""
    page = max(1, page)
    per_page = min(max(1, per_page), 50)  # Limit between 1 and 50
    
    colleges, total, pages = fetch_colleges_filtered(filters or {}, page, per_page)
    
    return {
        "success": True,
        "colleges": [college.to_dict() for college in colleges],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages
        }
    }


def get_college_details(college_id):
    """Get detailed information about a college"""
    college = find_college_by_id(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    return {
        "success": True,
        "college": college.to_dict()
    }


def create_new_college(college_data):
    """Create a new college"""
    # Validate required fields
    required_fields = ['name', 'location_city', 'location_state', 'college_type']
    for field in required_fields:
        if not college_data.get(field):
            raise AppException(f"{field} is required", 400)
    
    if college_data['college_type'] not in ['private', 'government', 'deemed']:
        raise AppException("Invalid college type", 400)
    
    # Check for existing college
    existing_college = find_college_by_name_city(
        college_data['name'], college_data['location_city']
    )
    if existing_college:
        raise AppException("College already exists in this city", 409)
    
    college = insert_college(college_data)
    
    logger.info(f"New college created: {college.name}")
    
    return {
        "success": True,
        "message": "College created successfully",
        "college": college.to_dict()
    }


def update_college_info(college_id, college_data):
    """Update college information"""
    if not college_data:
        raise AppException("No data provided", 400)
    
    college = find_college_by_id(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    college = update_college_data(college_id, college_data)
    
    logger.info(f"College updated: {college.name}")
    
    return {
        "success": True,
        "message": "College updated successfully",
        "college": college.to_dict()
    }


def remove_college_logic(college_id):
    """Delete a college"""
    college = find_college_by_id(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    college_name = remove_college(college_id)
    
    logger.info(f"College deleted: {college_name}")
    
    return {
        "success": True,
        "message": "College deleted successfully"
    }


def search_colleges_by_query(query_param):
    """Search colleges by query string"""
    if not query_param or len(query_param.strip()) < 2:
        raise AppException("Search query is required", 400)
    
    search_term = f'%{query_param.strip()}%'
    colleges = search_colleges_by_term(search_term)
    
    return {
        "success": True,
        "query": query_param,
        "results": [college.to_dict() for college in colleges]
    }


def get_available_filters():
    """Get available filter options"""
    cities = fetch_distinct_cities()
    states = fetch_distinct_states()
    courses = fetch_distinct_course_names()
    fee_stats = fetch_fee_range()
    
    filters = {
        "cities": sorted(cities),
        "states": sorted(states),
        "college_types": ["private", "government", "deemed"],
        "courses": sorted(courses),
        "fee_range": {
            "min": fee_stats[0] or 0,
            "max": fee_stats[1] or 1000000
        }
    }
    
    return {
        "success": True,
        "filters": filters
    }


def get_courses_for_college(college_id):
    """Get all courses for a specific college"""
    college = find_college_by_id(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    courses = find_courses_by_college(college_id)
    
    return {
        "success": True,
        "courses": [course.to_dict() for course in courses]
    }


def add_course_to_college_logic(college_id, course_data):
    """Add a new course to a college"""
    if not course_data:
        raise AppException("No data provided", 400)
    
    college = find_college_by_id(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    if not course_data.get('course_name'):
        raise AppException("Course name is required", 400)
    
    # Check for existing course
    existing_course = find_course_duplicate(
        college_id, 
        course_data['course_name'],
        course_data.get('specialization', '')
    )
    if existing_course:
        raise AppException("Course already exists for this college", 409)
    
    course_data['college_id'] = college_id
    course = insert_course(course_data)
    
    logger.info(f"Course added: {course.course_name} to {college.name}")
    
    return {
        "success": True,
        "message": "Course added successfully",
        "course": course.to_dict()
    }


def update_course_info(course_id, course_data):
    """Update course information"""
    if not course_data:
        raise AppException("No data provided", 400)
    
    course = find_course_by_id(course_id)
    if not course:
        raise AppException("Course not found", 404)
    
    course = update_course_data(course_id, course_data)
    
    logger.info(f"Course updated: {course.course_name}")
    
    return {
        "success": True,
        "message": "Course updated successfully",
        "course": course.to_dict()
    }


def remove_course_logic(course_id):
    """Delete a course"""
    course = find_course_by_id(course_id)
    if not course:
        raise AppException("Course not found", 404)
    
    course_name, college_name = remove_course(course_id)
    
    logger.info(f"Course deleted: {course_name} from {college_name}")
    
    return {
        "success": True,
        "message": "Course deleted successfully"
    }