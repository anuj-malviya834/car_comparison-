from src.database.operations import *
from src.constants import *
from src.utils.exception_handler import handle_exceptions
from src.utils.logger import logger


@handle_exceptions
def compare_colleges_data(college_ids):
    """Compare multiple colleges"""
    # Validate input
    if len(college_ids) < MIN_COLLEGES_COMPARISON:
        return None
    
    if len(college_ids) > MAX_COLLEGES_COMPARISON:
        return None
    
    # Get colleges
    colleges = fetch_colleges_by_ids_db(college_ids)
    
    comparison_data = []
    for college_doc in colleges:
        college_dict = convert_doc_to_dict(college_doc.copy())
        college_dict.update({
            'location': f"{college_doc['location']['city']}, {college_doc['location']['state']}",
            'established_year': college_doc.get('established_year'),
            'nirf_ranking': college_doc.get('rankings', {}).get('nirf_ranking'),
            'fees': college_doc.get('fees', {}),
            'placements': college_doc.get('placements', {}),
            'facilities': college_doc.get('infrastructure', {}).get('facilities', []),
            'accreditations': college_doc.get('accreditations', []),
            'courses_count': len(college_doc.get('academics', {}).get('courses', []))
        })
        comparison_data.append(college_dict)
    
    response_data = {
        'success': True,
        'comparison': comparison_data
    }
    return response_data


@handle_exceptions
def save_comparison_data(user_id, college_ids, name=None):
    """Save a comparison for later reference"""
    # Verify colleges exist
    colleges = fetch_colleges_by_ids_db(college_ids)
    
    # Generate name if not provided
    if not name:
        college_names = [c['name'] for c in colleges[:2]]
        name = f"Comparison: {' vs '.join(college_names)}"
        if len(colleges) > 2:
            name += f" and {len(colleges) - 2} more"
    
    comparison_doc = create_comparison_db(user_id, name, college_ids)
    
    logger.info(f"Comparison saved by user {user_id}: {name}")
    
    comparison_dict = convert_doc_to_dict(comparison_doc.copy())
    response_data = {
        'success': True,
        'message': 'Comparison saved successfully',
        'comparison': comparison_dict
    }
    return response_data


@handle_exceptions
def get_saved_comparisons_data(user_id):
    """Get user's saved comparisons"""
    comparisons = fetch_user_comparisons_db(user_id)
    
    comparisons_data = []
    for comparison_doc in comparisons:
        college_ids = comparison_doc['college_ids']
        colleges = fetch_colleges_by_ids_db([str(cid) for cid in college_ids])
        
        comparison_dict = convert_doc_to_dict(comparison_doc.copy())
        comparison_dict.update({
            'college_count': len(colleges),
            'colleges': [{'id': str(c['_id']), 'name': c['name']} for c in colleges]
        })
        comparisons_data.append(comparison_dict)
    
    response_data = {
        'success': True,
        'comparisons': comparisons_data
    }
    return response_data


@handle_exceptions
def get_saved_comparison_data(comparison_id, user_id):
    """Get a specific saved comparison"""
    comparison_doc = find_user_comparison_db(comparison_id, user_id)
    
    college_ids = [str(cid) for cid in comparison_doc['college_ids']]
    comparison_result = compare_colleges_data(college_ids)
    
    comparison_dict = convert_doc_to_dict(comparison_doc.copy())
    response_data = {
        'success': True,
        'comparison_info': comparison_dict,
        'comparison_data': comparison_result['comparison']
    }
    return response_data


@handle_exceptions
def delete_saved_comparison_data(comparison_id, user_id):
    """Delete a saved comparison"""
    comparison_doc = find_user_comparison_db(comparison_id, user_id)
    comparison_name = delete_comparison_db(comparison_id)
    
    logger.info(f"Comparison deleted by user {user_id}: {comparison_name}")
    
    response_data = {
        'success': True,
        'message': 'Comparison deleted successfully'
    }
    return response_data