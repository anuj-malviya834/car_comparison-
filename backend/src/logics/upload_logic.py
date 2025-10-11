import os
from datetime import datetime
from werkzeug.utils import secure_filename
from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from src.utils.logger import logger


@handle_exceptions
def allowed_file(filename):
    """Check if file extension is allowed"""
    if not filename or '.' not in filename:
        return False
    extension = filename.rsplit('.', 1)[1].lower()
    return extension in ALLOWED_FILE_EXTENSIONS


@handle_exceptions
def upload_college_image(college_id, file, upload_folder):
    """Upload college image"""
    college_doc = find_college_by_id_db(college_id)
    
    # Generate secure filename
    filename = secure_filename(file.filename)
    timestamp = str(int(datetime.now().timestamp()))
    filename = f"college_{college_id}_{timestamp}_{filename}"
    
    # Create images directory
    images_dir = os.path.join(upload_folder, 'images')
    os.makedirs(images_dir, exist_ok=True)
    
    file_path = os.path.join(images_dir, filename)
    file.save(file_path)
    
    # Update college with image URL
    image_url = f"/api/uploads/images/{filename}"
    update_college_db(college_id, {"media.image_url": image_url})
    
    logger.info(f"Image uploaded for college {college_id}: {filename}")
    
    response_data = {
        'success': True,
        'message': 'Image uploaded successfully',
        'image_url': image_url
    }
    return response_data


@handle_exceptions
def upload_college_brochure(college_id, file, upload_folder):
    """Upload college brochure"""
    college_doc = find_college_by_id_db(college_id)
    
    # Generate secure filename
    filename = secure_filename(file.filename)
    timestamp = str(int(datetime.now().timestamp()))
    filename = f"brochure_{college_id}_{timestamp}_{filename}"
    
    # Create brochures directory
    brochures_dir = os.path.join(upload_folder, 'brochures')
    os.makedirs(brochures_dir, exist_ok=True)
    
    file_path = os.path.join(brochures_dir, filename)
    file.save(file_path)
    
    # Update college with brochure URL
    brochure_url = f"/api/uploads/brochures/{filename}"
    update_college_db(college_id, {"media.brochure_url": brochure_url})
    
    logger.info(f"Brochure uploaded for college {college_id}: {filename}")
    
    response_data = {
        'success': True,
        'message': 'Brochure uploaded successfully',
        'brochure_url': brochure_url
    }
    return response_data


@handle_exceptions
def get_uploaded_file(file_type, filename, upload_folder):
    """Get uploaded file path"""
    valid_types = ['images', 'brochures']
    if file_type not in valid_types:
        return None
    
    file_path = os.path.join(upload_folder, file_type, filename)
    
    if not os.path.exists(file_path):
        return None
    
    return file_path