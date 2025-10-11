from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from src.utils.logger import logger


@handle_exceptions
def get_colleges_list(page=1, per_page=10, filters=None):
    """Get paginated list of colleges with filtering"""
    page = max(DEFAULT_PAGE, page)
    per_page = min(max(DEFAULT_PAGE, per_page), MAX_PER_PAGE)
    
    colleges, total, pages = fetch_colleges_filtered_db(filters or {}, page, per_page)
    colleges_list = convert_docs_to_dicts(colleges)
    
    response_data = {
        "success": True,
        "colleges": colleges_list,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages
        }
    }
    return response_data


@handle_exceptions
def get_college_details(college_id):
    """Get detailed information about a college"""
    college_doc = find_college_by_id_db(college_id)
    
    college_dict = convert_doc_to_dict(college_doc.copy())
    response_data = {
        "success": True,
        "college": college_dict
    }
    return response_data


@handle_exceptions
def create_new_college(college_data):
    """Create a new college"""
    # Check for existing college
    existing_college = find_college_by_name_city_db(
        college_data['name'], college_data['location']['city']
    )
    
    college_doc = create_college_db(college_data)
    
    logger.info(f"New college created: {college_doc['name']}")
    
    college_dict = convert_doc_to_dict(college_doc.copy())
    response_data = {
        "success": True,
        "message": "College created successfully",
        "college": college_dict
    }
    return response_data


@handle_exceptions
def update_college_info(college_id, college_data):
    """Update college information"""
    update_college_db(college_id, college_data)
    college_doc = find_college_by_id_db(college_id)
    
    logger.info(f"College updated: {college_doc['name']}")
    
    college_dict = convert_doc_to_dict(college_doc.copy())
    response_data = {
        "success": True,
        "message": "College updated successfully",
        "college": college_dict
    }
    return response_data


@handle_exceptions
def remove_college_logic(college_id):
    """Delete a college"""
    college_name = delete_college_db(college_id)
    
    logger.info(f"College deleted: {college_name}")
    
    response_data = {
        "success": True,
        "message": "College deleted successfully"
    }
    return response_data


@handle_exceptions
def search_colleges_by_query(query_param):
    """Search colleges by query string"""
    colleges = search_colleges_db(query_param.strip())
    colleges_list = convert_docs_to_dicts(colleges)
    
    response_data = {
        "success": True,
        "query": query_param,
        "results": colleges_list
    }
    return response_data


@handle_exceptions
def get_available_filters():
    """Get available filter options"""
    cities = fetch_distinct_cities_db()
    states = fetch_distinct_states_db()
    courses = fetch_distinct_course_names_db()
    
    filters = {
        "cities": sorted(cities),
        "states": sorted(states),
        "college_types": VALID_COLLEGE_TYPES,
        "courses": sorted(courses),
        "fee_range": {
            "min": 0,
            "max": DEFAULT_FEE_RANGE_MAX
        }
    }
    
    response_data = {
        "success": True,
        "filters": filters
    }
    return response_data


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