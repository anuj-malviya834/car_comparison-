from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt
from src.database import db, User
from src.utils.exception_handler import handle_route_exceptions
from src.utils.logger import logger
import re

auth_bp = Blueprint('auth', __name__)


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, "Valid password"


@auth_bp.route('/register', methods=['POST'])
@handle_route_exceptions
def register():
    data = request.get_json()
    
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    role = data.get('role', 'student').lower()
    
    if not name:
        return jsonify({"success": False, "message": "Name is required"}), 400
    
    if not email:
        return jsonify({"success": False, "message": "Email is required"}), 400
    
    if not validate_email(email):
        return jsonify({"success": False, "message": "Invalid email format"}), 400
    
    if not password:
        return jsonify({"success": False, "message": "Password is required"}), 400
    
    is_valid_password, password_message = validate_password(password)
    if not is_valid_password:
        return jsonify({"success": False, "message": password_message}), 400
    
    if role not in ['student', 'admin']:
        return jsonify({"success": False, "message": "Invalid role. Must be 'student' or 'admin'"}), 400
    
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"success": False, "message": "Email already registered"}), 409
    
    new_user = User(name=name, email=email, role=role)
    new_user.set_password(password)
    
    db.session.add(new_user)
    db.session.commit()
    
    logger.info(f"New user registered: {email} with role {role}")
    
    user_data = new_user.to_dict()
    user_data.pop('id', None)
    
    return jsonify({
        "success": True,
        "message": "User registered successfully",
        "user": user_data
    }), 201


@auth_bp.route('/login', methods=['POST'])
@handle_route_exceptions
def login():
    data = request.get_json()
    
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({"success": False, "message": "Email and password are required"}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return jsonify({"success": False, "message": "Invalid email or password"}), 401
    
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    
    logger.info(f"User logged in: {email}")
    
    return jsonify({
        "success": True,
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict()
    }), 200


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
@handle_route_exceptions
def refresh():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    
    new_access_token = create_access_token(identity=str(current_user_id))
    
    return jsonify({
        "success": True,
        "access_token": new_access_token
    }), 200


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
@handle_route_exceptions
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))
    
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    
    return jsonify({
        "success": True,
        "user": user.to_dict()
    }), 200


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
@handle_route_exceptions
def update_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))
    
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    if 'name' in data:
        name = data['name'].strip()
        if name:
            user.name = name
    
    if 'preferred_courses' in data:
        preferred_courses = data['preferred_courses']
        if isinstance(preferred_courses, list):
            user.set_preferred_courses(preferred_courses)
    
    if 'budget_min' in data:
        budget_min = data['budget_min']
        if isinstance(budget_min, int) and budget_min >= 0:
            user.budget_min = budget_min
    
    if 'budget_max' in data:
        budget_max = data['budget_max']
        if isinstance(budget_max, int) and budget_max >= 0:
            user.budget_max = budget_max
    
    if 'preferred_locations' in data:
        preferred_locations = data['preferred_locations']
        if isinstance(preferred_locations, list):
            user.set_preferred_locations(preferred_locations)
    
    db.session.commit()
    
    logger.info(f"User profile updated: {user.email}")
    
    return jsonify({
        "success": True,
        "message": "Profile updated successfully",
        "user": user.to_dict()
    }), 200


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
@handle_route_exceptions
def change_password():
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))
    
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')
    
    if not current_password or not new_password:
        return jsonify({"success": False, "message": "Current and new passwords are required"}), 400
    
    if not user.check_password(current_password):
        return jsonify({"success": False, "message": "Current password is incorrect"}), 401
    
    is_valid_password, password_message = validate_password(new_password)
    if not is_valid_password:
        return jsonify({"success": False, "message": password_message}), 400
    
    user.set_password(new_password)
    db.session.commit()
    
    logger.info(f"Password changed for user: {user.email}")
    
    return jsonify({
        "success": True,
        "message": "Password changed successfully"
    }), 200