"""
Single Routes File - HTTP Layer Only
Following backend rules: @handle_route_exceptions, no direct returns, constants usage
"""

from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.utils.exception_handler import handle_route_exceptions
from src.utils.auth_decorators import admin_required, any_authenticated_user
from src.constants import *

# Import all logic modules using * (backend rules compliance)
from src.logics.auth_logic import *
from src.logics.college_logic import *
from src.logics.review_logic import *
from src.logics.admin_logic import *
from src.logics.dashboard_logic import *
from src.logics.compare_logic import *
from src.logics.upload_logic import *

# Create all blueprints
auth_bp = Blueprint('auth', __name__)
colleges_bp = Blueprint('colleges', __name__)
reviews_bp = Blueprint('reviews', __name__)
admin_bp = Blueprint('admin', __name__)
dashboard_bp = Blueprint('dashboard', __name__)
compare_bp = Blueprint('compare', __name__)
uploads_bp = Blueprint('uploads', __name__)


# ============================================================================
# AUTH ROUTES
# ============================================================================

@auth_bp.route('/register', methods=['POST'])
@handle_route_exceptions
def register():
    """User registration route"""
    data = request.get_json()
    result = register_user(
        name=data.get('name'),
        email=data.get('email'),
        password=data.get('password')
    )
    status_code = STATUS_CREATED
    return jsonify(result), status_code


@auth_bp.route('/login', methods=['POST'])
@handle_route_exceptions
def login():
    """User login route"""
    data = request.get_json()
    result = login_user(
        email=data.get('email'),
        password=data.get('password')
    )
    status_code = STATUS_OK
    return jsonify(result), status_code


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
@handle_route_exceptions
def refresh():
    """Token refresh route"""
    current_user_id = get_jwt_identity()
    result = refresh_user_token(current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
@handle_route_exceptions
def get_profile():
    """Get user profile route"""
    current_user_id = get_jwt_identity()
    result = get_user_profile(current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
@handle_route_exceptions
def update_profile_route():
    """Update user profile route"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result = update_profile(current_user_id, data)
    status_code = STATUS_OK
    return jsonify(result), status_code


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
@handle_route_exceptions
def change_password_route():
    """Change password route"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result = change_password(
        current_user_id=current_user_id,
        current_password=data.get('current_password'),
        new_password=data.get('new_password')
    )
    status_code = STATUS_OK
    return jsonify(result), status_code


# ============================================================================
# COLLEGE ROUTES
# ============================================================================

@colleges_bp.route('', methods=['GET'])
@handle_route_exceptions
def get_colleges():
    """Get colleges list route"""
    page = request.args.get('page', DEFAULT_PAGE, type=int)
    per_page = request.args.get('per_page', DEFAULT_PER_PAGE, type=int)
    filters = {
        'search': request.args.get('search', '').strip(),
        'city': request.args.get('city', '').strip(),
        'state': request.args.get('state', '').strip(),
        'college_type': request.args.get('type', '').strip(),
        'min_fee': request.args.get('min_fee', type=int),
        'max_fee': request.args.get('max_fee', type=int),
        'course': request.args.get('course', '').strip()
    }
    result = get_colleges_list(page, per_page, filters)
    status_code = STATUS_OK
    return jsonify(result), status_code


@colleges_bp.route('/<college_id>', methods=['GET'])
@handle_route_exceptions
def get_college(college_id):
    """Get college details route"""
    result = get_college_details(college_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@colleges_bp.route('', methods=['POST'])
@admin_required
@handle_route_exceptions
def create_college():
    """Create college route"""
    data = request.get_json()
    result = create_new_college(data)
    status_code = STATUS_CREATED
    return jsonify(result), status_code


@colleges_bp.route('/<college_id>', methods=['PUT'])
@admin_required
@handle_route_exceptions
def update_college(college_id):
    """Update college route"""
    data = request.get_json()
    result = update_college_info(college_id, data)
    status_code = STATUS_OK
    return jsonify(result), status_code


@colleges_bp.route('/<college_id>', methods=['DELETE'])
@admin_required
@handle_route_exceptions
def delete_college(college_id):
    """Delete college route"""
    result = remove_college_logic(college_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@colleges_bp.route('/search', methods=['GET'])
@handle_route_exceptions
def search_colleges():
    """Search colleges route"""
    query_param = request.args.get('q', '').strip()
    result = search_colleges_by_query(query_param)
    status_code = STATUS_OK
    return jsonify(result), status_code


@colleges_bp.route('/filters', methods=['GET'])
@handle_route_exceptions
def get_filter_options():
    """Get filter options route"""
    result = get_available_filters()
    status_code = STATUS_OK
    return jsonify(result), status_code


# ============================================================================
# REVIEW ROUTES
# ============================================================================

@reviews_bp.route('', methods=['POST'])
@any_authenticated_user
@handle_route_exceptions
def create_review():
    """Create review route"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result = submit_review(
        user_id=current_user_id,
        college_id=data.get('college_id'),
        review_data=data
    )
    status_code = STATUS_CREATED
    return jsonify(result), status_code


@reviews_bp.route('/college/<college_id>', methods=['GET'])
@handle_route_exceptions
def get_college_reviews_route(college_id):
    """Get college reviews route"""
    page = request.args.get('page', DEFAULT_PAGE, type=int)
    per_page = request.args.get('per_page', DEFAULT_PER_PAGE, type=int)
    status = request.args.get('status', REVIEW_STATUS_APPROVED)
    result = get_college_reviews(college_id, page, per_page, status)
    status_code = STATUS_OK
    return jsonify(result), status_code


@reviews_bp.route('/<review_id>', methods=['GET'])
@handle_route_exceptions
def get_review(review_id):
    """Get single review route"""
    result = get_single_review(review_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@reviews_bp.route('/<review_id>', methods=['PUT'])
@any_authenticated_user
@handle_route_exceptions
def update_review(review_id):
    """Update review route"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result = update_user_review(review_id, current_user_id, data)
    status_code = STATUS_OK
    return jsonify(result), status_code


@reviews_bp.route('/<review_id>', methods=['DELETE'])
@any_authenticated_user
@handle_route_exceptions
def delete_review(review_id):
    """Delete review route"""
    current_user_id = get_jwt_identity()
    result = delete_user_review(review_id, current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@reviews_bp.route('/pending', methods=['GET'])
@admin_required
@handle_route_exceptions
def get_pending_reviews_route():
    """Get pending reviews route"""
    page = request.args.get('page', DEFAULT_PAGE, type=int)
    per_page = request.args.get('per_page', DEFAULT_PER_PAGE, type=int)
    result = get_pending_reviews(page, per_page)
    status_code = STATUS_OK
    return jsonify(result), status_code


@reviews_bp.route('/<review_id>/moderate', methods=['POST'])
@admin_required
@handle_route_exceptions
def moderate_review(review_id):
    """Moderate review route"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result = moderate_review_status(
        review_id=review_id,
        action=data.get('action'),
        admin_user_id=current_user_id
    )
    status_code = STATUS_OK
    return jsonify(result), status_code


# ============================================================================
# ADMIN ROUTES
# ============================================================================

@admin_bp.route('/users', methods=['GET'])
@admin_required
@handle_route_exceptions
def get_users():
    """Get users list route"""
    page = request.args.get('page', DEFAULT_PAGE, type=int)
    per_page = request.args.get('per_page', DEFAULT_PER_PAGE, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')
    result = get_users_list(page, per_page, search, role_filter)
    status_code = STATUS_OK
    return jsonify(result), status_code


@admin_bp.route('/users/<user_id>/role', methods=['PUT'])
@admin_required
@handle_route_exceptions
def update_user_role(user_id):
    """Update user role route"""
    data = request.get_json()
    result = update_user_role_logic(user_id, data.get('role'))
    status_code = STATUS_OK
    return jsonify(result), status_code


@admin_bp.route('/users/<user_id>', methods=['DELETE'])
@admin_required
@handle_route_exceptions
def delete_user(user_id):
    """Delete user route"""
    result = delete_user_logic(user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@admin_bp.route('/analytics', methods=['GET'])
@admin_required
@handle_route_exceptions
def get_analytics():
    """Get analytics route"""
    time_range = request.args.get('range', '7d')
    result = get_analytics_data(time_range)
    status_code = STATUS_OK
    return jsonify(result), status_code


@admin_bp.route('/settings', methods=['GET'])
@admin_required
@handle_route_exceptions
def get_settings():
    """Get settings route"""
    result = get_system_settings()
    status_code = STATUS_OK
    return jsonify(result), status_code


@admin_bp.route('/settings', methods=['PUT'])
@admin_required
@handle_route_exceptions
def update_settings():
    """Update settings route"""
    data = request.get_json()
    result = update_system_settings(data)
    status_code = STATUS_OK
    return jsonify(result), status_code


# ============================================================================
# DASHBOARD ROUTES
# ============================================================================

@dashboard_bp.route('/stats', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_user_dashboard_stats():
    """Get dashboard stats route"""
    current_user_id = get_jwt_identity()
    result = get_user_dashboard_statistics(current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@dashboard_bp.route('/recommendations', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_user_recommendations():
    """Get user recommendations route"""
    current_user_id = get_jwt_identity()
    result = get_user_recommendations_data(current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


# ============================================================================
# COMPARE ROUTES
# ============================================================================

@compare_bp.route('', methods=['POST'])
@handle_route_exceptions
def compare_colleges():
    """Compare colleges route"""
    data = request.get_json()
    result = compare_colleges_data(data.get('college_ids'))
    status_code = STATUS_OK
    return jsonify(result), status_code


@compare_bp.route('/save', methods=['POST'])
@any_authenticated_user
@handle_route_exceptions
def save_comparison():
    """Save comparison route"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result = save_comparison_data(
        user_id=current_user_id,
        college_ids=data.get('college_ids'),
        name=data.get('name')
    )
    status_code = STATUS_CREATED
    return jsonify(result), status_code


@compare_bp.route('/saved', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_saved_comparisons():
    """Get saved comparisons route"""
    current_user_id = get_jwt_identity()
    result = get_saved_comparisons_data(current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@compare_bp.route('/saved/<comparison_id>', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_saved_comparison(comparison_id):
    """Get saved comparison route"""
    current_user_id = get_jwt_identity()
    result = get_saved_comparison_data(comparison_id, current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


@compare_bp.route('/saved/<comparison_id>', methods=['DELETE'])
@any_authenticated_user
@handle_route_exceptions
def delete_saved_comparison(comparison_id):
    """Delete saved comparison route"""
    current_user_id = get_jwt_identity()
    result = delete_saved_comparison_data(comparison_id, current_user_id)
    status_code = STATUS_OK
    return jsonify(result), status_code


# ============================================================================
# UPLOAD ROUTES
# ============================================================================

@uploads_bp.route('/college/<college_id>/image', methods=['POST'])
@admin_required
@handle_route_exceptions
def upload_image(college_id):
    """Upload college image route"""
    from flask import current_app
    file = request.files.get('image')
    result = upload_college_image(college_id, file, current_app.config['UPLOAD_FOLDER'])
    status_code = STATUS_OK
    return jsonify(result), status_code


@uploads_bp.route('/college/<college_id>/brochure', methods=['POST'])
@admin_required
@handle_route_exceptions
def upload_brochure(college_id):
    """Upload college brochure route"""
    from flask import current_app
    file = request.files.get('brochure')
    result = upload_college_brochure(college_id, file, current_app.config['UPLOAD_FOLDER'])
    status_code = STATUS_OK
    return jsonify(result), status_code


@uploads_bp.route('/<file_type>/<filename>', methods=['GET'])
@handle_route_exceptions
def get_file(file_type, filename):
    """Get uploaded file route"""
    from flask import current_app
    file_path = get_uploaded_file(file_type, filename, current_app.config['UPLOAD_FOLDER'])
    return send_file(file_path)