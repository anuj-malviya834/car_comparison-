from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from datetime import datetime, timedelta


@handle_exceptions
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


@handle_exceptions
def get_recommendation_reason(college_doc, user_doc):
    """Generate a reason why this college is recommended"""
    reasons = []
    
    if college_doc.get('rankings', {}).get('nirf_ranking', 0) <= 50:
        reasons.append("Top NIRF ranking")
    
    if college_doc.get('fees', {}).get('total', 0) > 0:
        user_budget = user_doc.get('preferences', {})
        budget_min = user_budget.get('budget_min')
        budget_max = user_budget.get('budget_max')
        
        if budget_min and budget_max:
            college_fee = college_doc['fees']['total']
            if budget_min <= college_fee <= budget_max:
                reasons.append("Within your budget range")
    
    if not reasons:
        reasons.append("Popular choice among students")
    
    return reasons[0]


@handle_exceptions
def get_user_dashboard_statistics(current_user_id):
    """Get dashboard statistics for the current user"""
    user_doc = find_user_by_id_db(current_user_id)
    
    # Get user-specific statistics
    favorite_colleges_count = count_user_favorites_db(current_user_id)
    user_reviews_count = len(fetch_user_reviews_db(current_user_id, 1, 1000)[0])  # Get total count
    user_comparisons_count = len(fetch_user_comparisons_db(current_user_id))
    
    # Get recent activities using aggregation
    recent_favorites = fetch_recent_favorites_with_colleges_db(current_user_id, 5)
    recent_reviews = fetch_recent_reviews_with_colleges_db(current_user_id, 5)
    
    # Build activities list
    recent_activities = []
    
    for item in recent_favorites:
        recent_activities.append({
            'type': 'favorite',
            'action': f'Added {item["college"]["name"]} to favorites',
            'timestamp': item['created_at'],
            'college_name': item['college']['name']
        })
    
    for item in recent_reviews:
        recent_activities.append({
            'type': 'review',
            'action': f'Reviewed {item["college"]["name"]}',
            'timestamp': item['created_at'],
            'college_name': item['college']['name'],
            'rating': item['ratings']['overall']
        })
    
    # Sort and format activities
    recent_activities.sort(key=lambda x: x['timestamp'], reverse=True)
    recent_activities = recent_activities[:10]
    
    for activity in recent_activities:
        activity['time_ago'] = get_time_ago(activity['timestamp'])
        activity['timestamp'] = activity['timestamp'].isoformat()
    
    # Platform stats
    total_colleges = count_total_colleges_db()
    total_reviews = count_approved_reviews_db()
    
    # Favorite colleges data
    favorite_colleges_data = []
    for item in recent_favorites:
        college = item['college']
        favorite_colleges_data.append({
            'id': str(college['_id']),
            'name': college['name'],
            'location': f"{college['location']['city']}, {college['location']['state']}",
            'type': college['college_type'],
            'added_date': item['created_at'].isoformat()
        })
    
    user_dict = convert_doc_to_dict(user_doc.copy())
    response_data = {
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
        'user_info': user_dict
    }
    return response_data


@handle_exceptions
def get_user_recommendations_data(current_user_id):
    """Get personalized college recommendations for the user"""
    user_doc = find_user_by_id_db(current_user_id)
    
    # Get user preferences
    preferences = user_doc.get('preferences', {})
    budget_min = preferences.get('budget_min')
    budget_max = preferences.get('budget_max')
    preferred_locations = preferences.get('locations', [])
    
    # Get favorited college IDs to exclude
    user_favorites = fetch_user_favorites_db(current_user_id)
    favorited_college_ids = [fav['college_id'] for fav in user_favorites]
    
    # Get recommendations using existing filters
    filters = {}
    if budget_min and budget_max:
        filters['min_fee'] = budget_min
        filters['max_fee'] = budget_max
    if preferred_locations:
        filters['city'] = preferred_locations[0] if preferred_locations else None
    
    # Get recommendations (exclude favorited ones)
    recommendations, _, _ = fetch_colleges_filtered_db(filters, 1, 10)
    
    recommendations_data = []
    for college_doc in recommendations:
        college_dict = convert_doc_to_dict(college_doc.copy())
        college_dict.update({
            'location': f"{college_doc['location']['city']}, {college_doc['location']['state']}",
            'total_fee': college_doc.get('fees', {}).get('total', 0),
            'nirf_ranking': college_doc.get('rankings', {}).get('nirf_ranking'),
            'reason': get_recommendation_reason(college_doc, user_doc)
        })
        recommendations_data.append(college_dict)
    
    response_data = {
        'success': True,
        'recommendations': recommendations_data
    }
    return response_data