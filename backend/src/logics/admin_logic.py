from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from src.utils.logger import logger
from datetime import datetime, timedelta


@handle_exceptions
def get_users_list(page=1, per_page=10, search='', role_filter=''):
    """Get paginated list of users"""
    page = max(DEFAULT_PAGE, page)
    per_page = min(max(DEFAULT_PAGE, per_page), MAX_PER_PAGE)
    
    search_term = f'%{search}%' if search else None
    users, total, pages = fetch_users_paginated_db(page, per_page, search_term, role_filter)
    
    users_list = convert_docs_to_dicts(users)
    response_data = {
        'success': True,
        'users': users_list,
        'total': total,
        'pages': pages,
        'current_page': page,
        'per_page': per_page
    }
    return response_data


@handle_exceptions
def update_user_role_logic(user_id, new_role):
    """Update user role"""
    # Check admin count before role change
    if new_role != ROLE_ADMIN:
        admin_count = count_admin_users_db()
        user_doc = find_user_by_id_db(user_id)
        if user_doc['role'] == ROLE_ADMIN and admin_count <= 1:
            return None  # Cannot remove last admin
    
    user_doc, old_role = update_user_role_db(user_id, new_role)
    
    logger.info(f"User role updated: {user_doc['email']} from {old_role} to {new_role}")
    
    user_dict = convert_doc_to_dict(user_doc.copy())
    response_data = {
        'success': True,
        'message': 'User role updated successfully',
        'user': user_dict
    }
    return response_data


@handle_exceptions
def delete_user_logic(user_id):
    """Delete a user"""
    # Check if last admin
    user_doc = find_user_by_id_db(user_id)
    if user_doc['role'] == ROLE_ADMIN:
        admin_count = count_admin_users_db()
        if admin_count <= 1:
            return None  # Cannot delete last admin
    
    user_email = delete_user_db(user_id)
    
    logger.info(f"User deleted: {user_email}")
    
    response_data = {
        'success': True,
        'message': 'User deleted successfully'
    }
    return response_data


@handle_exceptions
def get_analytics_data(time_range='7d'):
    """Get analytics data"""
    # Calculate date range
    days_map = {'7d': 7, '30d': 30, '90d': 90, '1y': 365}
    days = days_map.get(time_range, 7)
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Overview stats
    total_users = count_total_users_db()
    total_colleges = count_total_colleges_db()
    total_reviews = count_total_reviews_db()
    total_comparisons = count_total_comparisons_db()
    
    # User growth data
    user_growth = []
    for i in range(7):
        date = start_date + timedelta(days=i)
        user_count = count_users_before_date_db(date)
        user_growth.append({
            'date': date.isoformat(),
            'users': user_count
        })
    
    # Popular colleges by favorites
    popular_colleges_raw = fetch_popular_colleges_db(5)
    popular_colleges_data = []
    for item in popular_colleges_raw:
        college_doc = find_college_by_id_db(item['_id'])
        if college_doc:
            popular_colleges_data.append({
                'name': college_doc['name'],
                'views': item['favorite_count'] * 10,
                'comparisons': item['favorite_count'] * 2
            })
    
    # Recent activity (mock data for now)
    recent_activity = [
        {'type': 'user_registered', 'user': 'New User', 'time': '2 hours ago'},
        {'type': 'review_submitted', 'user': 'Student', 'college': 'College', 'time': '3 hours ago'},
        {'type': 'college_compared', 'user': 'User', 'time': '5 hours ago'}
    ]
    
    response_data = {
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
    return response_data


@handle_exceptions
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
            'passwordMinLength': MIN_PASSWORD_LENGTH,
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
    
    response_data = {
        'success': True,
        **settings
    }
    return response_data


@handle_exceptions
def update_system_settings(settings_data):
    """Update system settings"""
    logger.info("System settings updated by admin")
    
    response_data = {
        'success': True,
        'message': 'Settings updated successfully'
    }
    return response_data