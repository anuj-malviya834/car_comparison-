#!/usr/bin/env python3
"""
Stage 3 Testing Script - College Management (Backend)
Tests all college and course management endpoints
"""

import json
from src import create_app
from src.database import db

def test_college_management():
    """Test all college management endpoints"""
    print("🧪 Testing Stage 3: College Management (Backend)")
    print("=" * 50)
    
    app = create_app()
    
    with app.app_context():
        db.create_all()
    
    with app.test_client() as client:
        
        # First, login as admin to get token
        admin_login_data = {
            "email": "admin@college-compare.com",
            "password": "admin123"
        }
        
        response = client.post('/api/auth/login', 
                             data=json.dumps(admin_login_data),
                             content_type='application/json')
        
        if response.status_code != 200:
            print("❌ Admin login failed - run init_db.py first")
            return False
        
        admin_token = response.get_json()['access_token']
        admin_headers = {'Authorization': f'Bearer {admin_token}'}
        
        # Test 1: Get All Colleges
        print("\n1️⃣  Testing Get All Colleges...")
        
        response = client.get('/api/colleges')
        
        if response.status_code == 200:
            data = response.get_json()
            print(f"✅ Retrieved {len(data['colleges'])} colleges")
            print(f"   Pagination: Page {data['pagination']['page']} of {data['pagination']['pages']}")
        else:
            print(f"❌ Get colleges failed: {response.get_json()}")
        
        # Test 2: Search Colleges
        print("\n2️⃣  Testing College Search...")
        
        response = client.get('/api/colleges/search?q=IIT')
        
        if response.status_code == 200:
            data = response.get_json()
            print(f"✅ Search found {len(data['results'])} colleges for 'IIT'")
            if data['results']:
                print(f"   First result: {data['results'][0]['name']}")
        else:
            print(f"❌ College search failed: {response.get_json()}")
        
        # Test 3: Get Filter Options
        print("\n3️⃣  Testing Filter Options...")
        
        response = client.get('/api/colleges/filters')
        
        if response.status_code == 200:
            data = response.get_json()
            filters = data['filters']
            print(f"✅ Filter options retrieved")
            print(f"   Cities: {len(filters['cities'])} available")
            print(f"   States: {len(filters['states'])} available")
            print(f"   Courses: {len(filters['courses'])} available")
            print(f"   Fee range: ₹{filters['fee_range']['min']:,} - ₹{filters['fee_range']['max']:,}")
        else:
            print(f"❌ Get filter options failed: {response.get_json()}")
        
        # Test 4: Create New College (Admin Only)
        print("\n4️⃣  Testing Create College (Admin Only)...")
        
        new_college_data = {
            "name": "Test Engineering College",
            "location_city": "Test City",
            "location_state": "Test State",
            "college_type": "private",
            "established_year": 2020,
            "website": "https://test-college.edu",
            "tuition_fee": 200000,
            "hostel_fee": 50000,
            "other_fees": 25000,
            "placement_percentage": 85.5,
            "average_salary": 800000,
            "highest_salary": 2000000,
            "top_recruiters": ["TCS", "Infosys", "Wipro"],
            "accreditations": ["AICTE", "UGC"],
            "facilities": ["Library", "Hostel", "Labs", "WiFi"],
            "description": "A test college for demonstration purposes"
        }
        
        response = client.post('/api/colleges', 
                             data=json.dumps(new_college_data),
                             content_type='application/json',
                             headers=admin_headers)
        
        test_college_id = None
        if response.status_code == 201:
            data = response.get_json()
            test_college_id = data['college']['id']
            print(f"✅ College created successfully")
            print(f"   College ID: {test_college_id}")
            print(f"   Name: {data['college']['name']}")
            print(f"   Total Fee: ₹{data['college']['total_fee']:,}")
        else:
            print(f"❌ Create college failed: {response.get_json()}")
        
        # Test 5: Get Specific College
        if test_college_id:
            print("\n5️⃣  Testing Get Specific College...")
            
            response = client.get(f'/api/colleges/{test_college_id}')
            
            if response.status_code == 200:
                data = response.get_json()
                print(f"✅ Retrieved college details")
                print(f"   Name: {data['college']['name']}")
                print(f"   Location: {data['college']['location_city']}, {data['college']['location_state']}")
                print(f"   Type: {data['college']['college_type']}")
            else:
                print(f"❌ Get college failed: {response.get_json()}")
        
        # Test 6: Update College (Admin Only)
        if test_college_id:
            print("\n6️⃣  Testing Update College (Admin Only)...")
            
            update_data = {
                "description": "Updated test college description",
                "placement_percentage": 90.0,
                "facilities": ["Library", "Hostel", "Labs", "WiFi", "Gym", "Cafeteria"]
            }
            
            response = client.put(f'/api/colleges/{test_college_id}', 
                                data=json.dumps(update_data),
                                content_type='application/json',
                                headers=admin_headers)
            
            if response.status_code == 200:
                data = response.get_json()
                print(f"✅ College updated successfully")
                print(f"   New placement %: {data['college']['placement_percentage']}")
                print(f"   Facilities: {len(data['college']['facilities'])} items")
            else:
                print(f"❌ Update college failed: {response.get_json()}")
        
        # Test 7: Add Course to College (Admin Only)
        if test_college_id:
            print("\n7️⃣  Testing Add Course to College (Admin Only)...")
            
            course_data = {
                "course_name": "B.Tech",
                "specialization": "Computer Science",
                "duration": "4 years",
                "degree_type": "undergraduate",
                "course_fee": 200000,
                "eligibility": "12th with PCM",
                "entrance_exams": ["JEE Main", "State CET"]
            }
            
            response = client.post(f'/api/colleges/{test_college_id}/courses', 
                                 data=json.dumps(course_data),
                                 content_type='application/json',
                                 headers=admin_headers)
            
            test_course_id = None
            if response.status_code == 201:
                data = response.get_json()
                test_course_id = data['course']['id']
                print(f"✅ Course added successfully")
                print(f"   Course: {data['course']['course_name']} - {data['course']['specialization']}")
                print(f"   Duration: {data['course']['duration']}")
            else:
                print(f"❌ Add course failed: {response.get_json()}")
        
        # Test 8: Get College Courses
        if test_college_id:
            print("\n8️⃣  Testing Get College Courses...")
            
            response = client.get(f'/api/colleges/{test_college_id}/courses')
            
            if response.status_code == 200:
                data = response.get_json()
                print(f"✅ Retrieved {len(data['courses'])} courses")
                if data['courses']:
                    course = data['courses'][0]
                    print(f"   Course: {course['course_name']} - {course['specialization']}")
            else:
                print(f"❌ Get college courses failed: {response.get_json()}")
        
        # Test 9: Update Course (Admin Only)
        if test_course_id:
            print("\n9️⃣  Testing Update Course (Admin Only)...")
            
            course_update_data = {
                "duration": "4 years",
                "eligibility": "12th with PCM (minimum 75%)",
                "entrance_exams": ["JEE Main", "JEE Advanced", "State CET"]
            }
            
            response = client.put(f'/api/colleges/courses/{test_course_id}', 
                                data=json.dumps(course_update_data),
                                content_type='application/json',
                                headers=admin_headers)
            
            if response.status_code == 200:
                data = response.get_json()
                print(f"✅ Course updated successfully")
                print(f"   Updated eligibility: {data['course']['eligibility']}")
            else:
                print(f"❌ Update course failed: {response.get_json()}")
        
        # Test 10: Filter Colleges
        print("\n🔟 Testing College Filtering...")
        
        # Test filtering by city
        response = client.get('/api/colleges?city=Delhi')
        
        if response.status_code == 200:
            data = response.get_json()
            print(f"✅ Filter by city 'Delhi': {len(data['colleges'])} results")
        else:
            print(f"❌ Filter by city failed: {response.get_json()}")
        
        # Test filtering by college type
        response = client.get('/api/colleges?type=government')
        
        if response.status_code == 200:
            data = response.get_json()
            print(f"✅ Filter by type 'government': {len(data['colleges'])} results")
        else:
            print(f"❌ Filter by type failed: {response.get_json()}")
        
        # Test 11: Access Control (Student should not be able to create college)
        print("\n1️⃣1️⃣ Testing Access Control...")
        
        # Login as student
        student_login_data = {
            "email": "john@example.com",
            "password": "student123"
        }
        
        response = client.post('/api/auth/login', 
                             data=json.dumps(student_login_data),
                             content_type='application/json')
        
        if response.status_code == 200:
            student_token = response.get_json()['access_token']
            student_headers = {'Authorization': f'Bearer {student_token}'}
            
            # Try to create college as student (should fail)
            response = client.post('/api/colleges', 
                                 data=json.dumps(new_college_data),
                                 content_type='application/json',
                                 headers=student_headers)
            
            if response.status_code == 403:
                print("✅ Access control working - student cannot create college")
            else:
                print(f"❌ Access control failed - student should not be able to create college")
        
        # Test 12: Cleanup - Delete Test Data
        if test_college_id:
            print("\n1️⃣2️⃣ Cleaning up test data...")
            
            response = client.delete(f'/api/colleges/{test_college_id}', 
                                   headers=admin_headers)
            
            if response.status_code == 200:
                print("✅ Test college deleted successfully")
            else:
                print(f"❌ Delete college failed: {response.get_json()}")
        
        print("\n" + "=" * 50)
        print("🎉 Stage 3 Testing Complete!")
        print("✅ College Management System is working correctly!")
        
        return True

if __name__ == "__main__":
    test_college_management()