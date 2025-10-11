from functools import wraps
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.database.operations import find_user_by_id_db
from src.constants import *


def require_role(*allowed_roles):
    def decorator(func):
        @wraps(func)
        @jwt_required()
        def wrapper(*args, **kwargs):
            current_user_id = get_jwt_identity()
            user_doc = find_user_by_id_db(current_user_id)
            
            if not user_doc:
                return jsonify({"success": False, "message": "User not found"}), 404
            
            if user_doc['role'] not in allowed_roles:
                return jsonify({
                    "success": False, 
                    "message": f"Access denied. Required role: {' or '.join(allowed_roles)}"
                }), 403
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def admin_required(func):
    return require_role('admin')(func)


def student_required(func):
    return require_role('student')(func)


def any_authenticated_user(func):
    return require_role('student', 'admin')(func)