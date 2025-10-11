import os
from datetime import datetime
from werkzeug.utils import secure_filename
from src.database import db, College
from src.utils.exception_handler import AppException
from src.utils.logger import logger

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def upload_college_image(college_id, file, upload_folder):
    """Upload college image"""
    college = College.query.get(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    if not file:
        raise AppException("No file provided", 400)
    
    if file.filename == '':
        raise AppException("No file selected", 400)
    
    if not allowed_file(file.filename):
        raise AppException("Invalid file type. Allowed: png, jpg, jpeg, gif", 400)
    
    # Generate secure filename
    filename = secure_filename(file.filename)
    timestamp = str(int(datetime.now().timestamp()))
    filename = f"college_{college_id}_{timestamp}_{filename}"
    
    # Create images directory if it doesn't exist
    images_dir = os.path.join(upload_folder, 'images')
    os.makedirs(images_dir, exist_ok=True)
    
    file_path = os.path.join(images_dir, filename)
    file.save(file_path)
    
    # Update college with image URL
    college.image_url = f"/api/uploads/images/{filename}"
    db.session.commit()
    
    logger.info(f"Image uploaded for college {college_id}: {filename}")
    
    return {
        'success': True,
        'message': 'Image uploaded successfully',
        'image_url': college.image_url
    }


def upload_college_brochure(college_id, file, upload_folder):
    """Upload college brochure"""
    college = College.query.get(college_id)
    if not college:
        raise AppException("College not found", 404)
    
    if not file:
        raise AppException("No file provided", 400)
    
    if file.filename == '':
        raise AppException("No file selected", 400)
    
    if not allowed_file(file.filename):
        raise AppException("Invalid file type. Allowed: png, jpg, jpeg, gif, pdf", 400)
    
    # Generate secure filename
    filename = secure_filename(file.filename)
    timestamp = str(int(datetime.now().timestamp()))
    filename = f"brochure_{college_id}_{timestamp}_{filename}"
    
    # Create brochures directory if it doesn't exist
    brochures_dir = os.path.join(upload_folder, 'brochures')
    os.makedirs(brochures_dir, exist_ok=True)
    
    file_path = os.path.join(brochures_dir, filename)
    file.save(file_path)
    
    # Update college with brochure URL
    college.brochure_url = f"/api/uploads/brochures/{filename}"
    db.session.commit()
    
    logger.info(f"Brochure uploaded for college {college_id}: {filename}")
    
    return {
        'success': True,
        'message': 'Brochure uploaded successfully',
        'brochure_url': college.brochure_url
    }


def get_uploaded_file(file_type, filename, upload_folder):
    """Get uploaded file"""
    if file_type not in ['images', 'brochures']:
        raise AppException("Invalid file type", 400)
    
    file_path = os.path.join(upload_folder, file_type, filename)
    
    if not os.path.exists(file_path):
        raise AppException("File not found", 404)
    
    return file_path