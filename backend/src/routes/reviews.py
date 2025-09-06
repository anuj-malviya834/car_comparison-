from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.database import db, Review, College, User
from src.utils.exception_handler import handle_route_exceptions
from src.utils.auth_decorators import any_authenticated_user, admin_required
from src.utils.logger import logger
from sqlalchemy import func

reviews_bp = Blueprint('reviews', __name__)


@reviews_bp.route('', methods=['POST'])
@any_authenticated_user
@handle_route_exceptions
def create_review():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    # Required fields
    college_id = data.get('college_id')
    overall_rating = data.get('overall_rating')
    
    if not college_id:
        return jsonify({"success": False, "message": "College ID is required"}), 400
    
    if not overall_rating:
        return jsonify({"success": False, "message": "Overall rating is required"}), 400
    
    # Validate rating range
    if not (1 <= overall_rating <= 5):
        return jsonify({"success": False, "message": "Rating must be between 1 and 5"}), 400
    
    # Check if college exists
    college = College.query.get(college_id)
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    # Check if user already reviewed this college
    existing_review = Review.query.filter_by(
        user_id=int(current_user_id),
        college_id=college_id
    ).first()
    
    if existing_review:
        return jsonify({"success": False, "message": "You have already reviewed this college"}), 409
    
    # Validate individual ratings
    rating_fields = ['teaching_quality', 'infrastructure', 'placements', 'hostel', 'student_life']
    for field in rating_fields:
        rating = data.get(field)
        if rating is not None and not (1 <= rating <= 5):
            return jsonify({"success": False, "message": f"{field} rating must be between 1 and 5"}), 400
    
    # Create review
    review = Review(
        user_id=int(current_user_id),
        college_id=college_id,
        overall_rating=overall_rating,
        teaching_quality=data.get('teaching_quality'),
        infrastructure=data.get('infrastructure'),
        placements=data.get('placements'),
        hostel=data.get('hostel'),
        student_life=data.get('student_life'),
        title=data.get('title', '').strip(),
        comment=data.get('comment', '').strip(),
        status='pending'  # Reviews need admin approval
    )
    
    db.session.add(review)
    db.session.commit()
    
    logger.info(f"Review created by user {current_user_id} for college {college_id}")
    
    return jsonify({
        "success": True,
        "message": "Review submitted successfully. It will be visible after admin approval.",
        "review": review.to_dict()
    }), 201


@reviews_bp.route('/college/<int:college_id>', methods=['GET'])
@handle_route_exceptions
def get_college_reviews(college_id):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', 'approved')
    
    # Check if college exists
    college = College.query.get(college_id)
    if not college:
        return jsonify({"success": False, "message": "College not found"}), 404
    
    # Build query
    query = Review.query.filter_by(college_id=college_id, status=status)
    
    # Pagination
    per_page = min(per_page, 50)  # Limit to 50 per page
    reviews = query.order_by(Review.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    # Calculate rating statistics
    rating_stats = get_college_rating_stats(college_id)
    
    return jsonify({
        "success": True,
        "reviews": [review.to_dict() for review in reviews.items],
        "rating_stats": rating_stats,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews.total,
            "pages": reviews.pages,
            "has_next": reviews.has_next,
            "has_prev": reviews.has_prev
        }
    }), 200


@reviews_bp.route('/<int:review_id>', methods=['GET'])
@handle_route_exceptions
def get_review(review_id):
    review = Review.query.get(review_id)
    
    if not review:
        return jsonify({"success": False, "message": "Review not found"}), 404
    
    return jsonify({
        "success": True,
        "review": review.to_dict()
    }), 200


@reviews_bp.route('/<int:review_id>', methods=['PUT'])
@any_authenticated_user
@handle_route_exceptions
def update_review(review_id):
    current_user_id = get_jwt_identity()
    review = Review.query.get(review_id)
    
    if not review:
        return jsonify({"success": False, "message": "Review not found"}), 404
    
    # Check if user owns this review
    if review.user_id != int(current_user_id):
        return jsonify({"success": False, "message": "You can only edit your own reviews"}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No data provided"}), 400
    
    # Update fields
    if 'overall_rating' in data:
        if not (1 <= data['overall_rating'] <= 5):
            return jsonify({"success": False, "message": "Overall rating must be between 1 and 5"}), 400
        review.overall_rating = data['overall_rating']
    
    # Update individual ratings
    rating_fields = ['teaching_quality', 'infrastructure', 'placements', 'hostel', 'student_life']
    for field in rating_fields:
        if field in data:
            rating = data[field]
            if rating is not None and not (1 <= rating <= 5):
                return jsonify({"success": False, "message": f"{field} rating must be between 1 and 5"}), 400
            setattr(review, field, rating)
    
    # Update text fields
    if 'title' in data:
        review.title = data['title'].strip()
    
    if 'comment' in data:
        review.comment = data['comment'].strip()
    
    # Reset status to pending when review is updated
    review.status = 'pending'
    
    db.session.commit()
    
    logger.info(f"Review {review_id} updated by user {current_user_id}")
    
    return jsonify({
        "success": True,
        "message": "Review updated successfully. It will be visible after admin approval.",
        "review": review.to_dict()
    }), 200


@reviews_bp.route('/<int:review_id>', methods=['DELETE'])
@any_authenticated_user
@handle_route_exceptions
def delete_review(review_id):
    current_user_id = get_jwt_identity()
    review = Review.query.get(review_id)
    
    if not review:
        return jsonify({"success": False, "message": "Review not found"}), 404
    
    # Check if user owns this review
    if review.user_id != int(current_user_id):
        return jsonify({"success": False, "message": "You can only delete your own reviews"}), 403
    
    db.session.delete(review)
    db.session.commit()
    
    logger.info(f"Review {review_id} deleted by user {current_user_id}")
    
    return jsonify({
        "success": True,
        "message": "Review deleted successfully"
    }), 200


@reviews_bp.route('', methods=['GET'])
@handle_route_exceptions
def get_all_reviews():
    """Get all reviews with optional filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', 'all')
    
    # Build query
    query = Review.query
    
    # Filter by status if specified
    if status != 'all':
        query = query.filter_by(status=status)
    
    # Pagination
    per_page = min(per_page, 50)
    try:
        reviews = query.order_by(Review.created_at.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    except Exception as e:
        logger.error(f"Review pagination error: {str(e)}")
        # Fallback to simple query
        review_items = query.order_by(Review.created_at.desc()).limit(per_page).offset((page - 1) * per_page).all()
        total = query.count()
        reviews = type('obj', (object,), {
            'items': review_items,
            'total': total,
            'pages': (total + per_page - 1) // per_page,
            'has_next': page * per_page < total,
            'has_prev': page > 1
        })
    
    return jsonify({
        "success": True,
        "reviews": [review.to_dict() for review in reviews.items],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews.total,
            "pages": reviews.pages,
            "has_next": reviews.has_next,
            "has_prev": reviews.has_prev
        }
    }), 200


@reviews_bp.route('/pending', methods=['GET'])
@admin_required
@handle_route_exceptions
def get_pending_reviews():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Get pending reviews
    per_page = min(per_page, 50)
    reviews = Review.query.filter_by(status='pending').order_by(Review.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return jsonify({
        "success": True,
        "reviews": [review.to_dict() for review in reviews.items],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews.total,
            "pages": reviews.pages,
            "has_next": reviews.has_next,
            "has_prev": reviews.has_prev
        }
    }), 200


@reviews_bp.route('/<int:review_id>/moderate', methods=['POST'])
@admin_required
@handle_route_exceptions
def moderate_review(review_id):
    current_user_id = get_jwt_identity()
    review = Review.query.get(review_id)
    
    if not review:
        return jsonify({"success": False, "message": "Review not found"}), 404
    
    data = request.get_json()
    if not data or 'action' not in data:
        return jsonify({"success": False, "message": "Action is required"}), 400
    
    action = data['action']
    if action not in ['approve', 'reject']:
        return jsonify({"success": False, "message": "Action must be 'approve' or 'reject'"}), 400
    
    if action == 'approve':
        review.status = 'approved'
        message = "Review approved successfully"
    else:
        review.status = 'rejected'
        message = "Review rejected successfully"
    
    db.session.commit()
    
    logger.info(f"Review {review_id} {action}d by admin {current_user_id}")
    
    return jsonify({
        "success": True,
        "message": message,
        "review": review.to_dict()
    }), 200


@reviews_bp.route('/user', methods=['GET'])
@any_authenticated_user
@handle_route_exceptions
def get_user_reviews():
    current_user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Get user's reviews
    per_page = min(per_page, 50)
    reviews = Review.query.filter_by(user_id=int(current_user_id)).order_by(Review.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return jsonify({
        "success": True,
        "reviews": [review.to_dict() for review in reviews.items],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": reviews.total,
            "pages": reviews.pages,
            "has_next": reviews.has_next,
            "has_prev": reviews.has_prev
        }
    }), 200


def get_college_rating_stats(college_id):
    """Calculate rating statistics for a college"""
    
    # Get approved reviews only
    reviews = Review.query.filter_by(college_id=college_id, status='approved').all()
    
    if not reviews:
        return {
            "total_reviews": 0,
            "average_overall": 0,
            "average_teaching": 0,
            "average_infrastructure": 0,
            "average_placements": 0,
            "average_hostel": 0,
            "average_student_life": 0,
            "rating_distribution": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        }
    
    # Calculate averages
    total_reviews = len(reviews)
    
    def safe_average(values):
        filtered_values = [v for v in values if v is not None]
        return sum(filtered_values) / len(filtered_values) if filtered_values else 0
    
    stats = {
        "total_reviews": total_reviews,
        "average_overall": safe_average([r.overall_rating for r in reviews]),
        "average_teaching": safe_average([r.teaching_quality for r in reviews]),
        "average_infrastructure": safe_average([r.infrastructure for r in reviews]),
        "average_placements": safe_average([r.placements for r in reviews]),
        "average_hostel": safe_average([r.hostel for r in reviews]),
        "average_student_life": safe_average([r.student_life for r in reviews])
    }
    
    # Rating distribution
    rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for review in reviews:
        rating = int(review.overall_rating)
        rating_distribution[rating] += 1
    
    stats["rating_distribution"] = rating_distribution
    
    return stats