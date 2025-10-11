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


@handle_exceptions
def get_courses_for_college(college_id):
    """Get all courses for a specific college"""
    college_doc = find_college_by_id_db(college_id)
    courses = college_doc.get('academics', {}).get('courses', [])
    
    response_data = {
        "success": True,
        "courses": courses
    }
    return response_data


@handle_exceptions
def add_course_to_college_logic(college_id, course_data):
    """Add a new course to a college"""
    college_doc = find_college_by_id_db(college_id)
    course_name = course_data.get('course_name', '').strip()
    
    # Get existing courses
    existing_courses = college_doc.get('academics', {}).get('courses', [])
    
    # Check for duplicate course
    for course in existing_courses:
        if course.get('name', '').lower() == course_name.lower():
            return None
    
    # Add new course
    new_course = {
        'name': course_name,
        'specialization': course_data.get('specialization', ''),
        'duration': course_data.get('duration', ''),
        'degree_type': course_data.get('degree_type', '')
    }
    existing_courses.append(new_course)
    
    # Update college
    update_data = {'academics.courses': existing_courses}
    update_college_db(college_id, update_data)
    
    logger.info(f"Course added: {course_name} to {college_doc['name']}")
    
    response_data = {
        "success": True,
        "message": "Course added successfully",
        "course": new_course
    }
    return response_data


@handle_exceptions
def update_course_info(college_id, course_index, course_data):
    """Update course information"""
    college_doc = find_college_by_id_db(college_id)
    existing_courses = college_doc.get('academics', {}).get('courses', [])
    
    # Update the course at the specified index
    if 0 <= course_index < len(existing_courses):
        existing_courses[course_index].update(course_data)
        
        update_data = {'academics.courses': existing_courses}
        update_college_db(college_id, update_data)
        
        updated_course = existing_courses[course_index]
        logger.info(f"Course updated: {updated_course.get('name')} in {college_doc['name']}")
        
        response_data = {
            "success": True,
            "message": "Course updated successfully",
            "course": updated_course
        }
        return response_data
    
    return None


@handle_exceptions
def remove_course_logic(college_id, course_index):
    """Delete a course"""
    college_doc = find_college_by_id_db(college_id)
    existing_courses = college_doc.get('academics', {}).get('courses', [])
    
    # Remove course at the specified index
    if 0 <= course_index < len(existing_courses):
        removed_course = existing_courses.pop(course_index)
        
        update_data = {'academics.courses': existing_courses}
        update_college_db(college_id, update_data)
        
        course_name = removed_course.get('name', 'Unknown')
        logger.info(f"Course deleted: {course_name} from {college_doc['name']}")
        
        response_data = {
            "success": True,
            "message": "Course deleted successfully"
        }
        return response_data
    
    return None