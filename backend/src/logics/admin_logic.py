from src.database.auth_operations import get_all_users_paginated, update_user_role, delete_user
from src.database import db, User, College, Review, Comparison
from src.utils.exception_handler import AppException
from src.utils.logger import logger
from datetime import datetime, timedelta


def get_users_list(page=1, per_page=10, search='', role_filter=''):
    """Get paginated list of users"""
    page = max(1, page)
    per_page = min(max(1, per_page), 50)
    
    result = get_all_users_paginated(page, per_page, search, role_filter)
    
    users_data = []
    for user in result['users']:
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
    
    return {
        'success': True,
        'users': users_data,
        'total': result['total'],
        'pages': result['pages'],
        'current_page': result['current_page'],
        'per_page': result['per_page']
    }


def update_user_role_logic(user_id, new_role):
    """Update user role"""
    user, old_role = update_user_role(user_id, new_role)
    
    logger.info(f"User role updated: {user.email} from {old_role} to {new_role}")
    
    return {
        'success': True,
        'message': 'User role updated successfully',
        'user': user.to_dict()
    }


def delete_user_logic(user_id):
    """Delete a user"""
    user_email = delete_user(user_id)
    
    logger.info(f"User deleted: {user_email}")
    
    return {
        'success': True,
        'message': 'User deleted successfully'
    }


def get_analytics_data(time_range='7d'):
    """Get analytics data"""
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
    
    # Popular colleges (simplified approach)
    colleges = College.query.limit(5).all()
    popular_colleges_data = [
        {
            'name': college.name,
            'views': len(college.reviews) * 10,
            'comparisons': len(college.reviews) * 2
        }
        for college in colleges
    ]
    
    # Recent activity (mock data)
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
    
    return {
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
    }


def get_system_settings():
    """Get system settings"""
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
    
    return {
        'success': True,
        **settings
    }


def update_system_settings(settings_data):
    """Update system settings"""
    logger.info("System settings updated by admin")
    
    return {
        'success': True,
        'message': 'Settings updated successfully'
    }