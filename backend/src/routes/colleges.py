from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.database import db, College, Course, User
from src.utils.exception_handler import handle_route_exceptions
from src.utils.auth_decorators import admin_required, any_authenticated_user
from src.utils.logger import logger
from sqlalchemy import or_, and_
import os
from werkzeug.utils import secure_filename

colleges_bp = Blueprint('colleges', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@colleges_bp.route('', methods=['GET'])
@handle_route_exceptions
def get_colleges():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Search parameters
    search = request.args.get('search', '').strip()
    city = request.args.get('city', '').strip()
    state = request.args.get('state', '').strip()
    college_type = request.args.get('type', '').strip()
    min_fee = request.args.get('min_fee', type=int)
    max_fee = request.args.get('max_fee', type=int)
    course = request.args.get('course', '').strip()
    
    # Build query
    query = College.query
    
    # Search by name
    if search:
        query = query.filter(College.name.ilike(f'%{search}%'))
    
    # Filter by location
    if city:
        query = query.filter(College.location_city.ilike(f'%{city}%'))
    
    if state:
        query = query.filter(College.location_state.ilike(f'%{state}%'))
    
    # Filter by college type
    if college_type and college_type in ['private', 'government', 'deemed']:
        query = query.filter(College.college_type == college_type)
    
    # Filter by fee range
    if min_fee is not None:
        query = query.filter(
            (College.tuition_fee + College.hostel_fee + College.other_fees) >= min_fee
        )
    
    if max_fee is not None:
        query = query.filter(
            (College.tuition_fee + College.hostel_fee + College.other_fees) <= max_fee
        )
    
    # Filter by course
    if course:
        query = query.join(Course).filter(
            or_(
                Course.course_name.ilike(f'%{course}%'),
                Course.specialization.ilike(f'%{course}%')
            )
        ).distinct()
    
    # Pagination
    per_page = min(per_page, 50)  # Limit to 50 per page
    colleges = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    return jsonify({
        "success": True,
        "colleges": [college.to_dict() for college in colleges.items],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": colleges.total,
            "pages": colleges.pages,
            "has_next": colleges.has_next,
            "has_prev": colleges.has_prev
        }
    }), 200


@colleges_bp.route('/<int:college_id>', methods=['GET'])
@handle_route_exceptions
def get_college(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    return jsonify({
        "success": True,
        "college": college.to_dict()
    }), 200


@colleges_bp.route('', methods=['POST'])
@admin_required
@handle_route_exceptions
def create_college():
    data = request.get_json()
    
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    # Required fields
    required_fields = ['name', 'location_city', 'location_state', 'college_type']
    for field in required_fields:
        if not data.get(field):
            return jsonify({"success": False, "message": f"{field} is required"}), 400
    
    # Validate college type
    if data['college_type'] not in ['private', 'government', 'deemed']:
        return jsonify({"success": False, "message": "Invalid college type"}), 400
    
    # Check if college already exists
    existing_college = College.query.filter_by(
        name=data['name'],
        location_city=data['location_city']
    ).first()
    
    if existing_college:
        return jsonify({"success": False, "message": "College already exists in this city"}), 409
    
    # Create new college
    college = College(
        name=data['name'],
        location_city=data['location_city'],
        location_state=data['location_state'],
        college_type=data['college_type'],
        established_year=data.get('established_year'),
        website=data.get('website'),
        phone=data.get('phone'),
        email=data.get('email'),
        tuition_fee=data.get('tuition_fee'),
        hostel_fee=data.get('hostel_fee'),
        other_fees=data.get('other_fees'),
        placement_percentage=data.get('placement_percentage'),
        average_salary=data.get('average_salary'),
        highest_salary=data.get('highest_salary'),
        nirf_ranking=data.get('nirf_ranking'),
        description=data.get('description')
    )
    
    # Set JSON fields
    if data.get('top_recruiters'):
        college.set_top_recruiters(data['top_recruiters'])
    
    if data.get('accreditations'):
        college.set_accreditations(data['accreditations'])
    
    if data.get('facilities'):
        college.set_facilities(data['facilities'])
    
    db.session.add(college)
    db.session.commit()
    
    current_user_id = get_jwt_identity()
    logger.info(f"College created by admin {current_user_id}: {college.name}")
    
    return jsonify({
        "success": True,
        "message": "College created successfully",
        "college": college.to_dict()
    }), 201


@colleges_bp.route('/<int:college_id>', methods=['PUT'])
@admin_required
@handle_route_exceptions
def update_college(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    # Update fields
    updatable_fields = [
        'name', 'location_city', 'location_state', 'college_type',
        'established_year', 'website', 'phone', 'email',
        'tuition_fee', 'hostel_fee', 'other_fees',
        'placement_percentage', 'average_salary', 'highest_salary',
        'nirf_ranking', 'description'
    ]
    
    for field in updatable_fields:
        if field in data:
            setattr(college, field, data[field])
    
    # Update JSON fields
    if 'top_recruiters' in data:
        college.set_top_recruiters(data['top_recruiters'])
    
    if 'accreditations' in data:
        college.set_accreditations(data['accreditations'])
    
    if 'facilities' in data:
        college.set_facilities(data['facilities'])
    
    db.session.commit()
    
    current_user_id = get_jwt_identity()
    logger.info(f"College updated by admin {current_user_id}: {college.name}")
    
    return jsonify({
        "success": True,
        "message": "College updated successfully",
        "college": college.to_dict()
    }), 200


@colleges_bp.route('/<int:college_id>', methods=['DELETE'])
@admin_required
@handle_route_exceptions
def delete_college(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    college_name = college.name
    db.session.delete(college)
    db.session.commit()
    
    current_user_id = get_jwt_identity()
    logger.info(f"College deleted by admin {current_user_id}: {college_name}")
    
    return jsonify({
        "success": True,
        "message": "College deleted successfully"
    }), 200


@colleges_bp.route('/<int:college_id>/courses', methods=['GET'])
@handle_route_exceptions
def get_college_courses(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    courses = Course.query.filter_by(college_id=college_id).all()
    
    return jsonify({
        "success": True,
        "college_name": college.name,
        "courses": [course.to_dict() for course in courses]
    }), 200


@colleges_bp.route('/<int:college_id>/courses', methods=['POST'])
@admin_required
@handle_route_exceptions
def add_course_to_college(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    # Required fields
    if not data.get('course_name'):
        return jsonify({"success": False, "message": "Course name is required"}), 400
    
    # Check if course already exists for this college
    existing_course = Course.query.filter_by(
        college_id=college_id,
        course_name=data['course_name'],
        specialization=data.get('specialization', '')
    ).first()
    
    if existing_course:
        return jsonify({"success": False, "message": "Course already exists for this college"}), 409
    
    # Create new course
    course = Course(
        college_id=college_id,
        course_name=data['course_name'],
        specialization=data.get('specialization'),
        duration=data.get('duration'),
        degree_type=data.get('degree_type'),
        course_fee=data.get('course_fee'),
        eligibility=data.get('eligibility')
    )
    
    if data.get('entrance_exams'):
        course.set_entrance_exams(data['entrance_exams'])
    
    db.session.add(course)
    db.session.commit()
    
    current_user_id = get_jwt_identity()
    logger.info(f"Course added by admin {current_user_id}: {course.course_name} to {college.name}")
    
    return jsonify({
        "success": True,
        "message": "Course added successfully",
        "course": course.to_dict()
    }), 201


@colleges_bp.route('/courses/<int:course_id>', methods=['PUT'])
@admin_required
@handle_route_exceptions
def update_course(course_id):
    course = Course.query.get(course_id)
    
    if not course:
        return jsonify({"success": False, "message": "Course not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    # Update fields
    updatable_fields = [
        'course_name', 'specialization', 'duration', 'degree_type',
        'course_fee', 'eligibility'
    ]
    
    for field in updatable_fields:
        if field in data:
            setattr(course, field, data[field])
    
    if 'entrance_exams' in data:
        course.set_entrance_exams(data['entrance_exams'])
    
    db.session.commit()
    
    current_user_id = get_jwt_identity()
    logger.info(f"Course updated by admin {current_user_id}: {course.course_name}")
    
    return jsonify({
        "success": True,
        "message": "Course updated successfully",
        "course": course.to_dict()
    }), 200


@colleges_bp.route('/courses/<int:course_id>', methods=['DELETE'])
@admin_required
@handle_route_exceptions
def delete_course(course_id):
    course = Course.query.get(course_id)
    
    if not course:
        return jsonify({"success": False, "message": "Course not found"}), 404
    
    course_name = course.course_name
    college_name = course.college.name
    
    db.session.delete(course)
    db.session.commit()
    
    current_user_id = get_jwt_identity()
    logger.info(f"Course deleted by admin {current_user_id}: {course_name} from {college_name}")
    
    return jsonify({
        "success": True,
        "message": "Course deleted successfully"
    }), 200


@colleges_bp.route('/search', methods=['GET'])
@handle_route_exceptions
def search_colleges():
    query_param = request.args.get('q', '').strip()
    
    if not query_param:
        return jsonify({"success": False, "message": "Search query is required"}), 400
    
    # Search in college names, cities, and course names
    colleges = College.query.join(Course, isouter=True).filter(
        or_(
            College.name.ilike(f'%{query_param}%'),
            College.location_city.ilike(f'%{query_param}%'),
            College.location_state.ilike(f'%{query_param}%'),
            Course.course_name.ilike(f'%{query_param}%'),
            Course.specialization.ilike(f'%{query_param}%')
        )
    ).distinct().limit(20).all()
    
    return jsonify({
        "success": True,
        "query": query_param,
        "results": [college.to_dict() for college in colleges]
    }), 200


@colleges_bp.route('/filters', methods=['GET'])
@handle_route_exceptions
def get_filter_options():
    # Get unique cities
    cities = db.session.query(College.location_city).distinct().all()
    cities = [city[0] for city in cities]
    
    # Get unique states
    states = db.session.query(College.location_state).distinct().all()
    states = [state[0] for state in states]
    
    # Get unique course names
    courses = db.session.query(Course.course_name).distinct().all()
    courses = [course[0] for course in courses]
    
    # Get fee ranges
    fee_stats = db.session.query(
        db.func.min(College.tuition_fee + College.hostel_fee + College.other_fees),
        db.func.max(College.tuition_fee + College.hostel_fee + College.other_fees)
    ).first()
    
    return jsonify({
        "success": True,
        "filters": {
            "cities": sorted(cities),
            "states": sorted(states),
            "college_types": ["private", "government", "deemed"],
            "courses": sorted(courses),
            "fee_range": {
                "min": fee_stats[0] or 0,
                "max": fee_stats[1] or 1000000
            }
        }
    }), 200