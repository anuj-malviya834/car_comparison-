from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from src.utils.logger import logger


@handle_exceptions
def validate_rating(rating):
    """Validate rating value"""
    if rating is not None and not (MIN_RATING <= rating <= MAX_RATING):
        return False
    return True


@handle_exceptions
def submit_review(user_id, college_id, review_data):
    """Submit a new review"""
    from bson import ObjectId
    
    # Convert IDs to ObjectId for database operations
    user_object_id = ObjectId(user_id)
    college_object_id = ObjectId(college_id)
    
    # Check for existing review
    existing_review = find_review_by_user_college_db(user_object_id, college_object_id)
    
    if existing_review:
        return {
            "success": False,
            "message": "You have already submitted a review for this college. You can edit your existing review instead.",
            "error": "DUPLICATE_REVIEW"
        }
    
    # Prepare review data with ObjectIds
    review_data['user_id'] = user_object_id
    review_data['college_id'] = college_object_id
    review_data['status'] = REVIEW_STATUS_PENDING
    
    review_doc = create_review_db(review_data)
    
    logger.info(f"Review created by user {user_id} for college {college_id}")
    
    review_dict = convert_doc_to_dict(review_doc.copy())
    response_data = {
        "success": True,
        "message": "Review submitted successfully. It will be visible after admin approval.",
        "review": review_dict
    }
    return response_data


@handle_exceptions
def get_college_reviews(college_id, page=1, per_page=10, status=REVIEW_STATUS_APPROVED):
    """Get reviews for a college with pagination"""
    page = max(DEFAULT_PAGE, page)
    per_page = min(max(DEFAULT_PAGE, per_page), MAX_PER_PAGE)
    
    reviews, total, pages, has_next, has_prev = fetch_college_reviews_db(college_id, status, page, per_page)
    rating_stats = get_college_rating_stats_db(college_id)
    
    reviews_list = convert_docs_to_dicts(reviews)
    
    # Clean rating_stats to remove ObjectId
    clean_rating_stats = {}
    if rating_stats:
        clean_rating_stats = {k: v for k, v in rating_stats.items() if k != '_id'}
    
    response_data = {
        "success": True,
        "reviews": reviews_list,
        "rating_stats": clean_rating_stats,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }
    return response_data


@handle_exceptions
def get_single_review(review_id):
    """Get a single review by ID"""
    review_doc = find_review_by_id_db(review_id)
    
    review_dict = convert_doc_to_dict(review_doc.copy())
    response_data = {
        "success": True,
        "review": review_dict
    }
    return response_data


@handle_exceptions
def update_user_review(review_id, user_id, review_data):
    """Update a review"""
    # Validate ratings if provided
    rating_fields = ['overall', 'teaching_quality', 'infrastructure', 'placements', 'hostel', 'student_life']
    for field in rating_fields:
        if field in review_data.get('ratings', {}):
            rating = review_data['ratings'][field]
            if rating is not None and not validate_rating(rating):
                return None
    
    # Set status to pending for re-approval
    review_data['status'] = REVIEW_STATUS_PENDING
    
    review_doc = update_review_db(review_id, user_id, review_data)
    
    logger.info(f"Review {review_id} updated by user {user_id}")
    
    review_dict = convert_doc_to_dict(review_doc.copy())
    response_data = {
        "success": True,
        "message": "Review updated successfully. It will be visible after admin approval.",
        "review": review_dict
    }
    return response_data


@handle_exceptions
def delete_user_review(review_id, user_id):
    """Delete a review"""
    delete_review_db(review_id)
    
    logger.info(f"Review {review_id} deleted by user {user_id}")
    
    response_data = {
        "success": True,
        "message": "Review deleted successfully"
    }
    return response_data


@handle_exceptions
def get_all_reviews(page=1, per_page=20, status='all'):
    """Get all reviews with optional filtering"""
    page = max(DEFAULT_PAGE, page)
    per_page = min(max(DEFAULT_PAGE, per_page), MAX_PER_PAGE)
    
    status_filter = None if status == 'all' else status
    reviews, total, pages, has_next, has_prev = fetch_all_reviews_db(status_filter, page, per_page)
    
    reviews_list = convert_docs_to_dicts(reviews)
    response_data = {
        "success": True,
        "reviews": reviews_list,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }
    return response_data


@handle_exceptions
def get_pending_reviews(page=1, per_page=20):
    """Get pending reviews for admin moderation"""
    page = max(DEFAULT_PAGE, page)
    per_page = min(max(DEFAULT_PAGE, per_page), MAX_PER_PAGE)
    
    reviews, total, pages, has_next, has_prev = fetch_pending_reviews_db(page, per_page)
    
    reviews_list = convert_docs_to_dicts(reviews)
    response_data = {
        "success": True,
        "reviews": reviews_list,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }
    return response_data


@handle_exceptions
def moderate_review_status(review_id, action, admin_user_id):
    """Moderate a review (approve/reject)"""
    from bson import ObjectId
    
    new_status = REVIEW_STATUS_APPROVED if action == 'approve' else REVIEW_STATUS_REJECTED
    
    # Update the review status with moderator info
    update_success = update_review_status_db(review_id, new_status, admin_user_id)
    
    if not update_success:
        return {
            "success": False,
            "message": "Review not found or could not be updated",
            "error": "UPDATE_FAILED"
        }
    
    # Fetch the updated review
    review_doc = find_review_by_id_db(review_id)
    
    logger.info(f"Review {review_id} {action}d by admin {admin_user_id}")
    
    message = "Review approved successfully" if action == 'approve' else "Review rejected successfully"
    
    review_dict = convert_doc_to_dict(review_doc.copy())
    response_data = {
        "success": True,
        "message": message,
        "review": review_dict
    }
    return response_data


@handle_exceptions
def get_user_reviews(user_id, page=1, per_page=10):
    """Get user's reviews"""
    page = max(DEFAULT_PAGE, page)
    per_page = min(max(DEFAULT_PAGE, per_page), MAX_PER_PAGE)
    
    reviews, total, pages, has_next, has_prev = fetch_user_reviews_db(user_id, page, per_page)
    
    reviews_list = convert_docs_to_dicts(reviews)
    response_data = {
        "success": True,
        "reviews": reviews_list,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }
    return response_data