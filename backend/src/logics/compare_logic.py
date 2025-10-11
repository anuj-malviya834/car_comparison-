from src.database import db, College, Comparison
from src.utils.exception_handler import AppException
from src.utils.logger import logger


def compare_colleges_data(college_ids):
    """Compare multiple colleges"""
    if not college_ids or len(college_ids) < 2:
        raise AppException("At least 2 colleges are required for comparison", 400)
    
    if len(college_ids) > 5:
        raise AppException("Maximum 5 colleges can be compared at once", 400)
    
    # Get colleges
    colleges = College.query.filter(College.id.in_(college_ids)).all()
    
    if len(colleges) != len(college_ids):
        raise AppException("One or more colleges not found", 404)
    
    comparison_data = []
    for college in colleges:
        comparison_data.append({
            'id': college.id,
            'name': college.name,
            'location': f"{college.location_city}, {college.location_state}",
            'type': college.college_type,
            'established_year': college.established_year,
            'nirf_ranking': college.nirf_ranking,
            'fees': {
                'tuition': college.tuition_fee,
                'hostel': college.hostel_fee,
                'other': college.other_fees,
                'total': college.total_fee
            },
            'placements': {
                'percentage': college.placement_percentage,
                'average_salary': college.average_salary,
                'highest_salary': college.highest_salary
            },
            'ratings': {
                'overall': college.average_rating
            },
            'facilities': college.get_facilities(),
            'accreditations': college.get_accreditations(),
            'courses_count': len(college.courses)
        })
    
    return {
        'success': True,
        'comparison': comparison_data
    }


def save_comparison_data(user_id, college_ids, name=None):
    """Save a comparison for later reference"""
    if not college_ids or len(college_ids) < 2:
        raise AppException("At least 2 colleges are required for comparison", 400)
    
    # Verify colleges exist
    colleges = College.query.filter(College.id.in_(college_ids)).all()
    if len(colleges) != len(college_ids):
        raise AppException("One or more colleges not found", 404)
    
    # Generate name if not provided
    if not name:
        college_names = [c.name for c in colleges[:2]]
        name = f"Comparison: {' vs '.join(college_names)}"
        if len(colleges) > 2:
            name += f" and {len(colleges) - 2} more"
    
    comparison = Comparison(
        user_id=user_id,
        name=name
    )
    comparison.set_college_ids(college_ids)
    
    db.session.add(comparison)
    db.session.commit()
    
    logger.info(f"Comparison saved by user {user_id}: {name}")
    
    return {
        'success': True,
        'message': 'Comparison saved successfully',
        'comparison': comparison.to_dict()
    }


def get_saved_comparisons_data(user_id):
    """Get user's saved comparisons"""
    comparisons = Comparison.query.filter_by(user_id=user_id).order_by(
        Comparison.created_at.desc()
    ).all()
    
    comparisons_data = []
    for comparison in comparisons:
        college_ids = comparison.get_college_ids()
        colleges = College.query.filter(College.id.in_(college_ids)).all()
        
        comparisons_data.append({
            'id': comparison.id,
            'name': comparison.name,
            'created_at': comparison.created_at.isoformat(),
            'college_count': len(colleges),
            'colleges': [{'id': c.id, 'name': c.name} for c in colleges]
        })
    
    return {
        'success': True,
        'comparisons': comparisons_data
    }


def get_saved_comparison_data(comparison_id, user_id):
    """Get a specific saved comparison"""
    comparison = Comparison.query.filter_by(id=comparison_id, user_id=user_id).first()
    
    if not comparison:
        raise AppException("Comparison not found", 404)
    
    college_ids = comparison.get_college_ids()
    comparison_result = compare_colleges_data(college_ids)
    
    return {
        'success': True,
        'comparison_info': comparison.to_dict(),
        'comparison_data': comparison_result['comparison']
    }


def delete_saved_comparison_data(comparison_id, user_id):
    """Delete a saved comparison"""
    comparison = Comparison.query.filter_by(id=comparison_id, user_id=user_id).first()
    
    if not comparison:
        raise AppException("Comparison not found", 404)
    
    comparison_name = comparison.name
    db.session.delete(comparison)
    db.session.commit()
    
    logger.info(f"Comparison deleted by user {user_id}: {comparison_name}")
    
    return {
        'success': True,
        'message': 'Comparison deleted successfully'
    }