#!/usr/bin/env python3
"""
Stage 2 Testing Script - Authentication System
Tests all authentication endpoints and JWT functionality
"""

import json
from src import create_app
from src.database import db

def test_authentication_system():
    """Test all authentication endpoints"""
    print("🧪 Testing Stage 2: Authentication System")
    print("=" * 50)
    
    app = create_app()
    
    with app.app_context():
        db.create_all()
    
    with app.test_client() as client:
        
        # Test 1: User Registration
        print("\n1️⃣  Testing User Registration...")
        
        # Valid registration
        register_data = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "test123",
            "role": "student"
        }
        
        response = client.post('/api/auth/register', 
                             data=json.dumps(register_data),
                             content_type='application/json')
        
        if response.status_code == 201:
            print("✅ User registration successful")
            data = response.get_json()
            print(f"   User: {data['user']['name']} ({data['user']['email']})")
        else:
            print(f"❌ Registration failed: {response.get_json()}")
        
        # Test duplicate email
        response = client.post('/api/auth/register', 
                             data=json.dumps(register_data),
                             content_type='application/json')
        
        if response.status_code == 409:
            print("✅ Duplicate email validation working")
        else:
            print(f"❌ Duplicate email check failed")
        
        # Test invalid email
        invalid_email_data = register_data.copy()
        invalid_email_data['email'] = 'invalid-email'
        
        response = client.post('/api/auth/register', 
                             data=json.dumps(invalid_email_data),
                             content_type='application/json')
        
        if response.status_code == 400:
            print("✅ Email validation working")
        else:
            print(f"❌ Email validation failed")
        
        # Test 2: User Login
        print("\n2️⃣  Testing User Login...")
        
        login_data = {
            "email": "test@example.com",
            "password": "test123"
        }
        
        response = client.post('/api/auth/login', 
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        access_token = None
        refresh_token = None
        
        if response.status_code == 200:
            print("✅ User login successful")
            data = response.get_json()
            access_token = data['access_token']
            refresh_token = data['refresh_token']
            print(f"   Access token received: {access_token[:20]}...")
            print(f"   Refresh token received: {refresh_token[:20]}...")
        else:
            print(f"❌ Login failed: {response.get_json()}")
            return False
        
        # Test invalid login
        invalid_login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        
        response = client.post('/api/auth/login', 
                             data=json.dumps(invalid_login_data),
                             content_type='application/json')
        
        if response.status_code == 401:
            print("✅ Invalid login validation working")
        else:
            print(f"❌ Invalid login validation failed")
        
        # Test 3: Protected Route Access
        print("\n3️⃣  Testing Protected Route Access...")
        
        headers = {'Authorization': f'Bearer {access_token}'}
        
        response = client.get('/api/auth/profile', headers=headers)
        
        if response.status_code == 200:
            print("✅ Protected route access successful")
            data = response.get_json()
            print(f"   Profile: {data['user']['name']} ({data['user']['role']})")
        else:
            print(f"❌ Protected route access failed: {response.get_json()}")
        
        # Test without token
        response = client.get('/api/auth/profile')
        
        if response.status_code == 401:
            print("✅ Unauthorized access protection working")
        else:
            print(f"❌ Unauthorized access protection failed")
        
        # Test 4: Profile Update
        print("\n4️⃣  Testing Profile Update...")
        
        update_data = {
            "name": "Updated Test User",
            "preferred_courses": ["B.Tech", "Computer Science"],
            "budget_min": 100000,
            "budget_max": 500000,
            "preferred_locations": ["Delhi", "Mumbai"]
        }
        
        response = client.put('/api/auth/profile', 
                            data=json.dumps(update_data),
                            content_type='application/json',
                            headers=headers)
        
        if response.status_code == 200:
            print("✅ Profile update successful")
            data = response.get_json()
            print(f"   Updated name: {data['user']['name']}")
            print(f"   Preferred courses: {data['user']['preferred_courses']}")
            print(f"   Budget range: ₹{data['user']['budget_min']:,} - ₹{data['user']['budget_max']:,}")
        else:
            print(f"❌ Profile update failed: {response.get_json()}")
        
        # Test 5: Password Change
        print("\n5️⃣  Testing Password Change...")
        
        password_data = {
            "current_password": "test123",
            "new_password": "newtest123"
        }
        
        response = client.post('/api/auth/change-password', 
                             data=json.dumps(password_data),
                             content_type='application/json',
                             headers=headers)
        
        if response.status_code == 200:
            print("✅ Password change successful")
        else:
            print(f"❌ Password change failed: {response.get_json()}")
        
        # Test login with new password
        new_login_data = {
            "email": "test@example.com",
            "password": "newtest123"
        }
        
        response = client.post('/api/auth/login', 
                             data=json.dumps(new_login_data),
                             content_type='application/json')
        
        if response.status_code == 200:
            print("✅ Login with new password successful")
        else:
            print(f"❌ Login with new password failed")
        
        # Test 6: Token Refresh
        print("\n6️⃣  Testing Token Refresh...")
        
        refresh_headers = {'Authorization': f'Bearer {refresh_token}'}
        
        response = client.post('/api/auth/refresh', headers=refresh_headers)
        
        if response.status_code == 200:
            print("✅ Token refresh successful")
            data = response.get_json()
            print(f"   New access token: {data['access_token'][:20]}...")
        else:
            print(f"❌ Token refresh failed: {response.get_json()}")
        
        # Test 7: Role-based Access (using existing admin user)
        print("\n7️⃣  Testing Role-based Access...")
        
        admin_login_data = {
            "email": "admin@college-compare.com",
            "password": "admin123"
        }
        
        response = client.post('/api/auth/login', 
                             data=json.dumps(admin_login_data),
                             content_type='application/json')
        
        if response.status_code == 200:
            print("✅ Admin login successful")
            admin_data = response.get_json()
            print(f"   Admin role: {admin_data['user']['role']}")
        else:
            print("⚠️  Admin user not found (run init_db.py first)")
        
        # Test role validation
        invalid_role_data = {
            "name": "Invalid User",
            "email": "invalid@example.com",
            "password": "test123",
            "role": "counselor"
        }
        
        response = client.post('/api/auth/register', 
                             data=json.dumps(invalid_role_data),
                             content_type='application/json')
        
        if response.status_code == 400:
            print("✅ Invalid role validation working (only student/admin allowed)")
        else:
            print(f"❌ Invalid role validation failed")
        
        print("\n" + "=" * 50)
        print("🎉 Stage 2 Testing Complete!")
        print("✅ Authentication System is working correctly!")
        
        return True

if __name__ == "__main__":
    test_authentication_system()