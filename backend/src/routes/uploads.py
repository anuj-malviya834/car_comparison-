from flask import Blueprint, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
from src.database import db, College
from src.utils.exception_handler import handle_route_exceptions
from src.utils.auth_decorators import admin_required
from src.utils.logger import logger
import os
import uuid

uploads_bp = Blueprint('uploads', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_unique_filename(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    return unique_name


@uploads_bp.route('/college/<int:college_id>/image', methods=['POST'])
@admin_required
@handle_route_exceptions
def upload_college_image(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    if 'file' not in request.files:
        return jsonify({"success": False, "message": "No file provided"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"success": False, "message": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            "success": False, 
            "message": "Invalid file type. Allowed: png, jpg, jpeg, gif"
        }), 400
    
    # Create images directory
    images_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'images')
    os.makedirs(images_dir, exist_ok=True)
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename)
    file_path = os.path.join(images_dir, filename)
    
    # Save file
    file.save(file_path)
    
    # Update college image URL
    college.image_url = f"/api/uploads/images/{filename}"
    db.session.commit()
    
    logger.info(f"Image uploaded for college {college.name}: {filename}")
    
    return jsonify({
        "success": True,
        "message": "Image uploaded successfully",
        "image_url": college.image_url
    }), 200


@uploads_bp.route('/college/<int:college_id>/brochure', methods=['POST'])
@admin_required
@handle_route_exceptions
def upload_college_brochure(college_id):
    college = College.query.get(college_id)
    
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    if 'file' not in request.files:
        return jsonify({"success": False, "message": "No file provided"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"success": False, "message": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            "success": False, 
            "message": "Invalid file type. Allowed: pdf, doc, docx"
        }), 400
    
    # Create brochures directory
    brochures_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'brochures')
    os.makedirs(brochures_dir, exist_ok=True)
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename)
    file_path = os.path.join(brochures_dir, filename)
    
    # Save file
    file.save(file_path)
    
    # Update college brochure URL
    college.brochure_url = f"/api/uploads/brochures/{filename}"
    db.session.commit()
    
    logger.info(f"Brochure uploaded for college {college.name}: {filename}")
    
    return jsonify({
        "success": True,
        "message": "Brochure uploaded successfully",
        "brochure_url": college.brochure_url
    }), 200


@uploads_bp.route('/images/<filename>')
@handle_route_exceptions
def get_image(filename):
    images_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'images')
    return send_from_directory(images_dir, filename)


@uploads_bp.route('/brochures/<filename>')
@handle_route_exceptions
def get_brochure(filename):
    brochures_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'brochures')
    return send_from_directory(brochures_dir, filename)