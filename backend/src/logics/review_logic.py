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
    # Check for existing review
    existing_review = find_review_by_user_college_db(user_id, college_id)
    
    # Prepare review data
    review_data['user_id'] = user_id
    review_data['college_id'] = college_id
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
    response_data = {
        "success": True,
        "reviews": reviews_list,
        "rating_stats": rating_stats or {},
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


def get_single_review(review_id):
    """Get a single review by ID"""
    review = get_review_by_id(review_id)
    if not review:
        raise AppException("Review not found", 404)
    
    return {
        "success": True,
        "review": review.to_dict()
    }


def update_user_review(review_id, user_id, review_data):
    """Update a review"""
    if not review_data:
        raise AppException("No data provided", 400)
    
    # Validate ratings if provided
    if 'overall_rating' in review_data:
        validate_rating(review_data['overall_rating'], "Overall rating")
    
    rating_fields = ['teaching_quality', 'infrastructure', 'placements', 'hostel', 'student_life']
    for field in rating_fields:
        if field in review_data:
            rating = review_data[field]
            if rating is not None:
                validate_rating(rating, field)
    
    review = update_review(review_id, user_id, review_data)
    
    logger.info(f"Review {review_id} updated by user {user_id}")
    
    return {
        "success": True,
        "message": "Review updated successfully. It will be visible after admin approval.",
        "review": review.to_dict()
    }


def delete_user_review(review_id, user_id):
    """Delete a review"""
    review = delete_review(review_id, user_id)
    
    logger.info(f"Review {review_id} deleted by user {user_id}")
    
    return {
        "success": True,
        "message": "Review deleted successfully"
    }


def get_all_reviews(page=1, per_page=20, status='all'):
    """Get all reviews with optional filtering"""
    page = max(1, page)
    per_page = min(max(1, per_page), 50)
    
    reviews_data = get_all_reviews_paginated(page, per_page, status)
    
    return {
        "success": True,
        "reviews": [review.to_dict() for review in reviews_data['items']],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews_data['total'],
            "pages": reviews_data['pages'],
            "has_next": reviews_data['has_next'],
            "has_prev": reviews_data['has_prev']
        }
    }


def get_pending_reviews(page=1, per_page=20):
    """Get pending reviews for admin moderation"""
    page = max(1, page)
    per_page = min(max(1, per_page), 50)
    
    reviews_data = get_pending_reviews_paginated(page, per_page)
    
    return {
        "success": True,
        "reviews": [review.to_dict() for review in reviews_data['items']],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews_data['total'],
            "pages": reviews_data['pages'],
            "has_next": reviews_data['has_next'],
            "has_prev": reviews_data['has_prev']
        }
    }


def moderate_review_status(review_id, action, admin_user_id):
    """Moderate a review (approve/reject)"""
    review = moderate_review(review_id, action)
    
    logger.info(f"Review {review_id} {action}d by admin {admin_user_id}")
    
    message = "Review approved successfully" if action == 'approve' else "Review rejected successfully"
    
    return {
        "success": True,
        "message": message,
        "review": review.to_dict()
    }


def get_user_reviews(user_id, page=1, per_page=10):
    """Get user's reviews"""
    page = max(1, page)
    per_page = min(max(1, per_page), 50)
    
    reviews_data = get_user_reviews_paginated(user_id, page, per_page)
    
    return {
        "success": True,
        "reviews": [review.to_dict() for review in reviews_data['items']],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews_data['total'],
            "pages": reviews_data['pages'],
            "has_next": reviews_data['has_next'],
            "has_prev": reviews_data['has_prev']
        }
    }