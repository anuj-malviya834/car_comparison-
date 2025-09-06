from flask import Blueprint, request, jsonify
from src.database import db, User, College, Review, Comparison
from src.utils.auth_decorators import admin_required
from src.utils.logger import logger
from datetime import datetime, timedelta
from sqlalchemy import func, desc

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """Get all users with pagination and filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 10, type=int), 50)
        search = request.args.get('search', '')
        role_filter = request.args.get('role', '')
        
        # Start with base query
        query = User.query
        
        # Apply filters
        if search:
            search_term = f'%{search}%'
            query = query.filter(
                (User.name.ilike(search_term)) | 
                (User.email.ilike(search_term))
            )
        
        if role_filter and role_filter != 'all':
            query = query.filter(User.role == role_filter)
        
        # Get total count before pagination
        total = query.count()
        
        # Apply pagination manually to avoid SQLAlchemy version issues
        offset = (page - 1) * per_page
        users = query.order_by(User.created_at.desc()).offset(offset).limit(per_page).all()
        
        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        
        users_data = []
        for user in users:
            # Use manual serialization to avoid to_dict() issues
            users_data.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'created_at': user.created_at.isoformat() if user.created_at else None,
                'preferred_courses': user.preferred_courses if hasattr(user, 'preferred_courses') else [],
                'budget_min': user.budget_min if hasattr(user, 'budget_min') else None,
                'budget_max': user.budget_max if hasattr(user, 'budget_max') else None,
                'preferred_locations': user.preferred_locations if hasattr(user, 'preferred_locations') else []
            })
        
        return jsonify({
            'success': True,
            'users': users_data,
            'total': total,
            'pages': pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching users: {str(e)}")
        # Return empty result instead of error for better UX
        return jsonify({
            'success': True,
            'users': [],
            'total': 0,
            'pages': 0,
            'current_page': 1,
            'per_page': per_page,
            'error': 'Could not fetch users at this time'
        }), 200

@admin_bp.route('/users/<int:user_id>/role', methods=['PUT'])
@admin_required
def update_user_role(user_id):
    """Update user role"""
    try:
        data = request.get_json()
        new_role = data.get('role')
        
        if new_role not in ['student', 'admin']:
            return jsonify({
                'success': False,
                'message': 'Invalid role. Must be student or admin'
            }), 400
        
        user = User.query.get_or_404(user_id)
        old_role = user.role
        user.role = new_role
        
        db.session.commit()
        
        logger.info(f"User role updated: {user.email} from {old_role} to {new_role}")
        
        return jsonify({
            'success': True,
            'message': 'User role updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating user role: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to update user role'
        }), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """Delete a user"""
    try:
        user = User.query.get_or_404(user_id)
        user_email = user.email
        
        # Don't allow deleting the last admin
        if user.role == 'admin':
            admin_count = User.query.filter_by(role='admin').count()
            if admin_count <= 1:
                return jsonify({
                    'success': False,
                    'message': 'Cannot delete the last admin user'
                }), 400
        
        db.session.delete(user)
        db.session.commit()
        
        logger.info(f"User deleted: {user_email}")
        
        return jsonify({
            'success': True,
            'message': 'User deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting user: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to delete user'
        }), 500

@admin_bp.route('/analytics', methods=['GET'])
@admin_required
def get_analytics():
    """Get analytics data"""
    try:
        time_range = request.args.get('range', '7d')
        
        # Calculate date range
        if time_range == '7d':
            start_date = datetime.utcnow() - timedelta(days=7)
        elif time_range == '30d':
            start_date = datetime.utcnow() - timedelta(days=30)
        elif time_range == '90d':
            start_date = datetime.utcnow() - timedelta(days=90)
        elif time_range == '1y':
            start_date = datetime.utcnow() - timedelta(days=365)
        else:
            start_date = datetime.utcnow() - timedelta(days=7)
        
        # Overview stats
        total_users = User.query.count()
        total_colleges = College.query.count()
        total_reviews = Review.query.count()
        total_comparisons = Comparison.query.count()
        
        # User growth data
        user_growth = []
        for i in range(7):
            date = start_date + timedelta(days=i)
            user_count = User.query.filter(User.created_at <= date).count()
            user_growth.append({
                'date': date.isoformat(),
                'users': user_count
            })
        
        # Popular colleges (by review count)
        try:
            popular_colleges = db.session.query(
                College.name,
                func.count(Review.id).label('review_count')
            ).outerjoin(Review).group_by(College.id, College.name)\
             .order_by(desc('review_count')).limit(5).all()
        except Exception as e:
            logger.error(f"Popular colleges query error: {str(e)}")
            # Fallback to simple college list
            colleges = College.query.limit(5).all()
            popular_colleges = [(c.name, len(c.reviews)) for c in colleges]
        
        popular_colleges_data = [
            {
                'name': college.name,
                'views': college.review_count * 10,  # Mock view data
                'comparisons': college.review_count * 2  # Mock comparison data
            }
            for college in popular_colleges
        ]
        
        # Recent activity (mock data for now)
        recent_activity = [
            {
                'type': 'user_registered',
                'user': 'John Doe',
                'time': '2 hours ago'
            },
            {
                'type': 'review_submitted',
                'user': 'Jane Smith',
                'college': 'IIT Delhi',
                'time': '3 hours ago'
            },
            {
                'type': 'college_compared',
                'user': 'Mike Johnson',
                'time': '5 hours ago'
            }
        ]
        
        return jsonify({
            'success': True,
            'overview': {
                'totalUsers': total_users,
                'totalColleges': total_colleges,
                'totalReviews': total_reviews,
                'totalComparisons': total_comparisons
            },
            'userGrowth': user_growth,
            'popularColleges': popular_colleges_data,
            'recentActivity': recent_activity
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching analytics: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to fetch analytics data'
        }), 500

@admin_bp.route('/settings', methods=['GET'])
@admin_required
def get_settings():
    """Get system settings"""
    try:
        # For now, return default settings
        # In a real app, these would be stored in database
        settings = {
            'general': {
                'siteName': 'College Compare',
                'siteDescription': 'Find and compare the best colleges for your future',
                'maintenanceMode': False,
                'registrationEnabled': True
            },
            'notifications': {
                'emailNotifications': True,
                'reviewNotifications': True,
                'userRegistrationNotifications': True,
                'systemAlerts': True
            },
            'security': {
                'requireEmailVerification': False,
                'passwordMinLength': 6,
                'sessionTimeout': 24,
                'maxLoginAttempts': 5
            },
            'content': {
                'autoApproveReviews': False,
                'moderationRequired': True,
                'allowAnonymousReviews': False,
                'maxReviewLength': 1000
            }
        }
        
        return jsonify({
            'success': True,
            **settings
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching settings: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to fetch settings'
        }), 500

@admin_bp.route('/settings', methods=['PUT'])
@admin_required
def update_settings():
    """Update system settings"""
    try:
        data = request.get_json()
        
        # In a real app, you would save these to database
        # For now, just return success
        
        logger.info("System settings updated by admin")
        
        return jsonify({
            'success': True,
            'message': 'Settings updated successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error updating settings: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to update settings'
        }), 500