import re
from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.security import generate_password_hash, check_password_hash
from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from src.utils.logger import logger


@handle_exceptions
def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


@handle_exceptions
def validate_password(password):
    """Validate password strength"""
    if len(password) < MIN_PASSWORD_LENGTH:
        return False
    return True


@handle_exceptions
def register_user(name, email, password):
    """Register a new user"""
    # Check if user exists
    existing_user = find_user_by_email_db(email.strip().lower())
    
    password_hash = generate_password_hash(password)
    user_doc = create_user_db(name.strip(), email.strip().lower(), password_hash, ROLE_STUDENT)
    
    logger.info(f"New user registered: {user_doc['email']}")
    
    user_dict = convert_doc_to_dict(user_doc.copy())
    response_data = {
        "success": True,
        "message": "User registered successfully",
        "user": user_dict
    }
    return response_data


@handle_exceptions
def login_user(email, password):
    """Authenticate user and generate tokens"""
    user_doc = find_user_by_email_db(email.strip().lower())
    
    # Verify password
    if not check_password_hash(user_doc['password_hash'], password):
        return None
    
    access_token = create_access_token(identity=str(user_doc['_id']))
    refresh_token = create_refresh_token(identity=str(user_doc['_id']))
    
    logger.info(f"User logged in: {user_doc['email']}")
    
    user_dict = convert_doc_to_dict(user_doc.copy())
    response_data = {
        "success": True,
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user_dict
    }
    return response_data


@handle_exceptions
def refresh_user_token(current_user_id):
    """Generate new access token from refresh token"""
    user_doc = find_user_by_id_db(current_user_id)
    
    new_token = create_access_token(identity=str(user_doc['_id']))
    
    response_data = {
        "success": True,
        "access_token": new_token
    }
    return response_data


@handle_exceptions
def get_user_profile(current_user_id):
    """Get current user profile"""
    user_doc = find_user_by_id_db(current_user_id)
    
    user_dict = convert_doc_to_dict(user_doc.copy())
    response_data = {
        "success": True,
        "user": user_dict
    }
    return response_data


@handle_exceptions
def update_profile(current_user_id, profile_data):
    """Update user profile"""
    updates = {}
    if 'name' in profile_data:
        updates['name'] = profile_data['name'].strip()
    if 'budget_min' in profile_data:
        updates['budget_min'] = profile_data['budget_min']
    if 'budget_max' in profile_data:
        updates['budget_max'] = profile_data['budget_max']
    if 'preferences' in profile_data:
        updates['preferences'] = profile_data['preferences']
    
    update_user_db(current_user_id, updates)
    user_doc = find_user_by_id_db(current_user_id)
    
    logger.info(f"Profile updated for user: {user_doc['email']}")
    
    user_dict = convert_doc_to_dict(user_doc.copy())
    response_data = {
        "success": True,
        "message": "Profile updated successfully",
        "user": user_dict
    }
    return response_data


@handle_exceptions
def change_password(current_user_id, current_password, new_password):
    """Change user password"""
    user_doc = find_user_by_id_db(current_user_id)
    
    # Verify current password
    if not check_password_hash(user_doc['password_hash'], current_password):
        return None
    
    new_password_hash = generate_password_hash(new_password)
    update_user_password_db(current_user_id, new_password_hash)
    
    logger.info(f"Password changed for user: {user_doc['email']}")
    
    response_data = {
        "success": True,
        "message": "Password changed successfully"
    }
    return response_data