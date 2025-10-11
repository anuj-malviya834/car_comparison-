import re
from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.security import generate_password_hash
from src.database.models import *
from src.constants import *
from src.utils.logger import logger


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, "Valid password"


@handle_route_exceptions
def register_user(name, email, password):
    """Register a new user"""
    password_hash = generate_password_hash(password)
    
    user = create_user_db(
        name=name.strip(),
        email=email.strip().lower(),
        password_hash=password_hash,
        role=ROLE_STUDENT
    )
    
    logger.info(f"New user registered: {user.email}")
    
    response_data = {
        "success": True,
        "message": "User registered successfully",
        "user": user.to_dict()
    }
    return response_data


@handle_route_exceptions
def login_user(email, password):
    """Authenticate user and generate tokens"""
    user = find_user_by_email_db(email.strip().lower())
    
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    
    logger.info(f"User logged in: {user.email}")
    
    response_data = {
        "success": True,
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict()
    }
    return response_data


def refresh_user_token(current_user_id):
    """Generate new access token from refresh token"""
    user = find_user_by_id(current_user_id)
    if not user:
        raise AppException("User not found", 404)
    
    new_token = create_access_token(identity=str(user.id))
    
    return {
        "success": True,
        "access_token": new_token
    }


def get_user_profile(current_user_id):
    """Get current user profile"""
    user = find_user_by_id(current_user_id)
    if not user:
        raise AppException("User not found", 404)
    
    return {
        "success": True,
        "user": user.to_dict()
    }


def update_profile(current_user_id, profile_data):
    """Update user profile"""
    if not profile_data:
        raise AppException("No data provided", 400)
    
    # Prepare updates dictionary
    updates = {}
    if 'name' in profile_data:
        updates['name'] = profile_data['name'].strip()
    if 'budget_min' in profile_data:
        updates['budget_min'] = profile_data['budget_min']
    if 'budget_max' in profile_data:
        updates['budget_max'] = profile_data['budget_max']
    
    user = update_user_data(current_user_id, updates)
    
    # Handle JSON fields separately
    if 'preferred_courses' in profile_data:
        user.set_preferred_courses(profile_data['preferred_courses'])
    if 'preferred_locations' in profile_data:
        user.set_preferred_locations(profile_data['preferred_locations'])
    
    logger.info(f"Profile updated for user: {user.email}")
    
    return {
        "success": True,
        "message": "Profile updated successfully",
        "user": user.to_dict()
    }


def change_password(current_user_id, current_password, new_password):
    """Change user password"""
    if not current_password or not new_password:
        raise AppException("Current and new passwords are required", 400)
    
    is_valid_password, password_message = validate_password(new_password)
    if not is_valid_password:
        raise AppException(password_message, 400)
    
    # Validate current password
    user = find_user_by_id(current_user_id)
    if not user:
        raise AppException("User not found", 404)
    
    if not user.check_password(current_password):
        raise AppException("Current password is incorrect", 401)
    
    # Generate new password hash
    from werkzeug.security import generate_password_hash
    new_password_hash = generate_password_hash(new_password)
    
    user = update_user_password_hash(current_user_id, new_password_hash)
    
    logger.info(f"Password changed for user: {user.email}")
    
    return {
        "success": True,
        "message": "Password changed successfully"
    }