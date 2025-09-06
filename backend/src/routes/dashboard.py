from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.database import db, User, College, Review, Comparison, Favorite
from src.utils.auth_decorators import any_authenticated_user
from src.utils.logger import logger
from sqlalchemy import func, desc
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/stats', methods=['GET'])
@any_authenticated_user
def get_user_dashboard_stats():
    """Get dashboard statistics for the current user"""
    try:
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get user-specific statistics
        favorite_colleges_count = Favorite.query.filter_by(user_id=current_user_id).count()
        user_reviews_count = Review.query.filter_by(user_id=current_user_id).count()
        user_comparisons_count = Comparison.query.filter_by(user_id=current_user_id).count()
        
        # Get user's recent activities
        recent_favorites = db.session.query(Favorite, College.name).join(
            College, Favorite.college_id == College.id
        ).filter(Favorite.user_id == current_user_id).order_by(
            desc(Favorite.created_at)
        ).limit(5).all()
        
        recent_reviews = db.session.query(Review, College.name).join(
            College, Review.college_id == College.id
        ).filter(Review.user_id == current_user_id).order_by(
            desc(Review.created_at)
        ).limit(5).all()
        
        recent_comparisons = Comparison.query.filter_by(
            user_id=current_user_id
        ).order_by(desc(Comparison.created_at)).limit(5).all()
        
        # Build recent activities list
        recent_activities = []
        
        # Add recent favorites
        for favorite, college_name in recent_favorites:
            recent_activities.append({
                'type': 'favorite',
                'action': f'Added {college_name} to favorites',
                'timestamp': favorite.created_at,
                'college_name': college_name
            })
        
        # Add recent reviews
        for review, college_name in recent_reviews:
            recent_activities.append({
                'type': 'review',
                'action': f'Reviewed {college_name}',
                'timestamp': review.created_at,
                'college_name': college_name,
                'rating': review.overall_rating
            })
        
        # Add recent comparisons
        for comparison in recent_comparisons:
            college_ids = comparison.get_college_ids()
            college_names = [c.name for c in College.query.filter(College.id.in_(college_ids)).all()]
            recent_activities.append({
                'type': 'comparison',
                'action': f'Compared {len(college_names)} colleges',
                'timestamp': comparison.created_at,
                'comparison_name': comparison.name,
                'college_count': len(college_names)
            })
        
        # Sort activities by timestamp (most recent first)
        recent_activities.sort(key=lambda x: x['timestamp'], reverse=True)
        recent_activities = recent_activities[:10]  # Limit to 10 most recent
        
        # Format timestamps for frontend
        for activity in recent_activities:
            activity['time_ago'] = get_time_ago(activity['timestamp'])
            activity['timestamp'] = activity['timestamp'].isoformat()
        
        # Get some general platform stats for context
        total_colleges = College.query.count()
        total_reviews = Review.query.filter_by(status='approved').count()
        
        # Get user's favorite colleges with details
        favorite_colleges = db.session.query(Favorite, College).join(
            College, Favorite.college_id == College.id
        ).filter(Favorite.user_id == current_user_id).order_by(
            desc(Favorite.created_at)
        ).limit(5).all()
        
        favorite_colleges_data = []
        for favorite, college in favorite_colleges:
            favorite_colleges_data.append({
                'id': college.id,
                'name': college.name,
                'location': f"{college.location_city}, {college.location_state}",
                'type': college.college_type,
                'average_rating': college.average_rating,
                'added_date': favorite.created_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'user_stats': {
                'favorite_colleges': favorite_colleges_count,
                'reviews_written': user_reviews_count,
                'comparisons_made': user_comparisons_count
            },
            'platform_stats': {
                'total_colleges': total_colleges,
                'total_reviews': total_reviews
            },
            'recent_activities': recent_activities,
            'favorite_colleges': favorite_colleges_data,
            'user_info': {
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'member_since': user.created_at.isoformat() if user.created_at else None
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to fetch dashboard statistics'
        }), 500

@dashboard_bp.route('/recommendations', methods=['GET'])
@any_authenticated_user
def get_user_recommendations():
    """Get personalized college recommendations for the user"""
    try:
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get user preferences
        preferred_courses = user.get_preferred_courses()
        preferred_locations = user.get_preferred_locations()
        budget_min = user.budget_min
        budget_max = user.budget_max
        
        # Build recommendation query
        query = College.query
        
        # Filter by budget if specified
        if budget_min and budget_max:
            query = query.filter(
                (College.tuition_fee + College.hostel_fee + College.other_fees).between(budget_min, budget_max)
            )
        
        # Filter by preferred locations
        if preferred_locations:
            location_filters = []
            for location in preferred_locations:
                location_filters.append(College.location_city.ilike(f'%{location}%'))
                location_filters.append(College.location_state.ilike(f'%{location}%'))
            query = query.filter(db.or_(*location_filters))
        
        # Get colleges user hasn't favorited yet
        favorited_college_ids = [f.college_id for f in Favorite.query.filter_by(user_id=current_user_id).all()]
        if favorited_college_ids:
            query = query.filter(~College.id.in_(favorited_college_ids))
        
        # Order by average rating and limit results
        recommendations = query.order_by(desc(College.nirf_ranking)).limit(5).all()
        
        recommendations_data = []
        for college in recommendations:
            recommendations_data.append({
                'id': college.id,
                'name': college.name,
                'location': f"{college.location_city}, {college.location_state}",
                'type': college.college_type,
                'total_fee': college.total_fee,
                'average_rating': college.average_rating,
                'nirf_ranking': college.nirf_ranking,
                'reason': get_recommendation_reason(college, user)
            })
        
        return jsonify({
            'success': True,
            'recommendations': recommendations_data
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching recommendations: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to fetch recommendations'
        }), 500

def get_time_ago(timestamp):
    """Convert timestamp to human-readable time ago format"""
    if not timestamp:
        return "Unknown"
    
    now = datetime.utcnow()
    diff = now - timestamp
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"

def get_recommendation_reason(college, user):
    """Generate a reason why this college is recommended"""
    reasons = []
    
    if college.nirf_ranking and college.nirf_ranking <= 50:
        reasons.append("Top NIRF ranking")
    
    if college.average_rating >= 4.0:
        reasons.append("Highly rated by students")
    
    preferred_locations = user.get_preferred_locations()
    if preferred_locations:
        for location in preferred_locations:
            if (location.lower() in college.location_city.lower() or 
                location.lower() in college.location_state.lower()):
                reasons.append("Matches your location preference")
                break
    
    if user.budget_min and user.budget_max:
        if user.budget_min <= college.total_fee <= user.budget_max:
            reasons.append("Within your budget range")
    
    if not reasons:
        reasons.append("Popular choice among students")
    
    return reasons[0]  # Return the first reason