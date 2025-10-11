from src.database.review_operations import (
    create_review, get_college_reviews_paginated, get_review_by_id,
    update_review, delete_review, get_all_reviews_paginated,
    get_pending_reviews_paginated, moderate_review, get_user_reviews_paginated,
    get_college_rating_stats
)
from src.utils.exception_handler import AppException
from src.utils.logger import logger


def validate_rating(rating, field_name="rating"):
    """Validate rating value"""
    if rating is not None and not (1 <= rating <= 5):
        raise AppException(f"{field_name} must be between 1 and 5", 400)


def submit_review(user_id, college_id, review_data):
    """Submit a new review"""
    if not review_data:
        raise AppException("No data provided", 400)
    
    # Validate overall rating
    overall_rating = review_data.get('overall_rating')
    if not overall_rating:
        raise AppException("Overall rating is required", 400)
    
    validate_rating(overall_rating, "Overall rating")
    
    # Validate individual ratings
    rating_fields = ['teaching_quality', 'infrastructure', 'placements', 'hostel', 'student_life']
    for field in rating_fields:
        rating = review_data.get(field)
        if rating is not None:
            validate_rating(rating, field)
    
    review = create_review(user_id, college_id, review_data)
    
    logger.info(f"Review created by user {user_id} for college {college_id}")
    
    return {
        "success": True,
        "message": "Review submitted successfully. It will be visible after admin approval.",
        "review": review.to_dict()
    }


def get_college_reviews(college_id, page=1, per_page=10, status='approved'):
    """Get reviews for a college with pagination"""
    page = max(1, page)
    per_page = min(max(1, per_page), 50)
    
    reviews_data = get_college_reviews_paginated(college_id, page, per_page, status)
    rating_stats = get_college_rating_stats(college_id)
    
    return {
        "success": True,
        "reviews": [review.to_dict() for review in reviews_data['items']],
        "rating_stats": rating_stats,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews_data['total'],
            "pages": reviews_data['pages'],
            "has_next": reviews_data['has_next'],
            "has_prev": reviews_data['has_prev']
        }
    }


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