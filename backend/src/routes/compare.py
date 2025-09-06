from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.database import db, College, Comparison, User
from src.utils.exception_handler import handle_route_exceptions
from src.utils.auth_decorators import any_authenticated_user
from src.utils.logger import logger

compare_bp = Blueprint('compare', __name__)


@compare_bp.route('', methods=['POST'])
@handle_route_exceptions
def compare_colleges():
    data = request.get_json()
    
    if not data or 'college_ids' not in data:
        return jsonify({"success": False, "message": "College IDs are required"}), 400
    
    college_ids = data['college_ids']
    
    if not isinstance(college_ids, list) or len(college_ids) < 2:
        return jsonify({"success": False, "message": "At least 2 colleges are required for comparison"}), 400
    
    if len(college_ids) > 4:
        return jsonify({"success": False, "message": "Maximum 4 colleges can be compared at once"}), 400
    
    # Fetch colleges
    colleges = College.query.filter(College.id.in_(college_ids)).all()
    
    if len(colleges) != len(college_ids):
        return jsonify({"success": False, "message": "One or more colleges not found"}), 404
    
    # Sort colleges by the order of IDs provided
    college_dict = {college.id: college for college in colleges}
    ordered_colleges = [college_dict[college_id] for college_id in college_ids if college_id in college_dict]
    
    # Build comparison data
    comparison_data = {
        "success": True,
        "comparison": {
            "colleges": [college.to_dict() for college in ordered_colleges],
            "comparison_table": build_comparison_table(ordered_colleges)
        }
    }
    
    return jsonify(comparison_data), 200


@compare_bp.route('/save', methods=['POST'])
@any_authenticated_user
@handle_route_exceptions
def save_comparison():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or 'college_ids' not in data:
        return jsonify({"success": False, "message": "College IDs are required"}), 400
    
    college_ids = data['college_ids']
    comparison_name = data.get('name', f'Comparison {len(college_ids)} colleges')
    
    if not isinstance(college_ids, list) or len(college_ids) < 2:
        return jsonify({"success": False, "message": "At least 2 colleges are required"}), 400
    
    # Verify colleges exist
    colleges = College.query.filter(College.id.in_(college_ids)).all()
    if len(colleges) != len(college_ids):
        return jsonify({"success": False, "message": "One or more colleges not found"}), 404
    
    # Create comparison record
    comparison = Comparison(
        user_id=int(current_user_id),
        name=comparison_name
    )
    comparison.set_college_ids(college_ids)
    
    db.session.add(comparison)
    db.session.commit()
    
    logger.info(f"Comparison saved by user {current_user_id}: {comparison_name}")
    
    return jsonify({
        "success": True,
        "message": "Comparison saved successfully",
        "comparison": comparison.to_dict()
    }), 201


@compare_bp.route('/saved', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_saved_comparisons():
    current_user_id = get_jwt_identity()
    
    comparisons = Comparison.query.filter_by(user_id=int(current_user_id)).order_by(Comparison.created_at.desc()).all()
    
    return jsonify({
        "success": True,
        "comparisons": [comparison.to_dict() for comparison in comparisons]
    }), 200


@compare_bp.route('/saved/<int:comparison_id>', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_saved_comparison(comparison_id):
    current_user_id = get_jwt_identity()
    
    comparison = Comparison.query.filter_by(
        id=comparison_id,
        user_id=int(current_user_id)
    ).first()
    
    if not comparison:
        return jsonify({"success": False, "message": "Comparison not found"}), 404
    
    # Get colleges for this comparison
    college_ids = comparison.get_college_ids()
    colleges = College.query.filter(College.id.in_(college_ids)).all()
    
    # Sort colleges by the order in comparison
    college_dict = {college.id: college for college in colleges}
    ordered_colleges = [college_dict[college_id] for college_id in college_ids if college_id in college_dict]
    
    comparison_data = {
        "success": True,
        "comparison": {
            "id": comparison.id,
            "name": comparison.name,
            "created_at": comparison.created_at.isoformat(),
            "colleges": [college.to_dict() for college in ordered_colleges],
            "comparison_table": build_comparison_table(ordered_colleges)
        }
    }
    
    return jsonify(comparison_data), 200


@compare_bp.route('/saved/<int:comparison_id>', methods=['DELETE'])
@any_authenticated_user
@handle_route_exceptions
def delete_saved_comparison(comparison_id):
    current_user_id = get_jwt_identity()
    
    comparison = Comparison.query.filter_by(
        id=comparison_id,
        user_id=int(current_user_id)
    ).first()
    
    if not comparison:
        return jsonify({"success": False, "message": "Comparison not found"}), 404
    
    comparison_name = comparison.name
    db.session.delete(comparison)
    db.session.commit()
    
    logger.info(f"Comparison deleted by user {current_user_id}: {comparison_name}")
    
    return jsonify({
        "success": True,
        "message": "Comparison deleted successfully"
    }), 200


def build_comparison_table(colleges):
    """Build structured comparison table data"""
    
    comparison_table = {
        "basic_info": [],
        "fees": [],
        "placements": [],
        "academics": [],
        "facilities": []
    }
    
    # Basic Information
    comparison_table["basic_info"] = [
        {
            "parameter": "College Name",
            "values": [college.name for college in colleges]
        },
        {
            "parameter": "Location",
            "values": [f"{college.location_city}, {college.location_state}" for college in colleges]
        },
        {
            "parameter": "Type",
            "values": [college.college_type.title() for college in colleges]
        },
        {
            "parameter": "Established",
            "values": [str(college.established_year) if college.established_year else "N/A" for college in colleges]
        },
        {
            "parameter": "NIRF Ranking",
            "values": [str(college.nirf_ranking) if college.nirf_ranking else "Not Ranked" for college in colleges]
        }
    ]
    
    # Fee Structure
    comparison_table["fees"] = [
        {
            "parameter": "Tuition Fee",
            "values": [format_currency(college.tuition_fee) for college in colleges]
        },
        {
            "parameter": "Hostel Fee",
            "values": [format_currency(college.hostel_fee) for college in colleges]
        },
        {
            "parameter": "Other Fees",
            "values": [format_currency(college.other_fees) for college in colleges]
        },
        {
            "parameter": "Total Fee",
            "values": [format_currency(college.total_fee) for college in colleges],
            "highlight": True
        }
    ]
    
    # Placement Statistics
    comparison_table["placements"] = [
        {
            "parameter": "Placement Rate",
            "values": [f"{college.placement_percentage}%" if college.placement_percentage else "N/A" for college in colleges]
        },
        {
            "parameter": "Average Salary",
            "values": [format_currency(college.average_salary) for college in colleges]
        },
        {
            "parameter": "Highest Salary",
            "values": [format_currency(college.highest_salary) for college in colleges]
        },
        {
            "parameter": "Top Recruiters",
            "values": [", ".join(college.get_top_recruiters()[:3]) if college.get_top_recruiters() else "N/A" for college in colleges]
        }
    ]
    
    # Academic Information
    comparison_table["academics"] = [
        {
            "parameter": "Total Courses",
            "values": [str(len(college.courses)) for college in colleges]
        },
        {
            "parameter": "Popular Courses",
            "values": [", ".join([course.course_name for course in college.courses[:3]]) if college.courses else "N/A" for college in colleges]
        },
        {
            "parameter": "Accreditations",
            "values": [", ".join(college.get_accreditations()) if college.get_accreditations() else "N/A" for college in colleges]
        }
    ]
    
    # Facilities
    comparison_table["facilities"] = [
        {
            "parameter": "Total Facilities",
            "values": [str(len(college.get_facilities())) for college in colleges]
        },
        {
            "parameter": "Key Facilities",
            "values": [", ".join(college.get_facilities()[:5]) if college.get_facilities() else "N/A" for college in colleges]
        }
    ]
    
    return comparison_table


def format_currency(amount):
    """Format currency for display"""
    if not amount:
        return "N/A"
    if amount >= 100000:
        return f"₹{amount/100000:.1f}L"
    else:
        return f"₹{amount:,}"