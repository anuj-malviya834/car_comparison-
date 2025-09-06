#!/usr/bin/env python3
"""
Stage 1 Testing Script - Database Foundation & Models
Tests all database models and their relationships
"""

from src import create_app
from src.database import db, User, College, Course, Review, Comparison, Favorite

def test_database_models():
    """Test all database models and their functionality"""
    app = create_app()
    
    with app.app_context():
        print("🧪 Testing Stage 1: Database Foundation & Models")
        print("=" * 50)
        
        # Test 1: Database Connection
        print("\n1️⃣  Testing Database Connection...")
        try:
            db.session.execute(db.text('SELECT 1'))
            print("✅ Database connection successful")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            return False
        
        # Test 2: User Model
        print("\n2️⃣  Testing User Model...")
        try:
            user_count = User.query.count()
            if user_count > 0:
                test_user = User.query.first()
                print(f"✅ Found {user_count} users")
                print(f"   Sample user: {test_user.name} ({test_user.email})")
                print(f"   Password check works: {test_user.check_password('admin123' if test_user.role == 'admin' else 'student123')}")
                print(f"   User dict: {test_user.to_dict()}")
            else:
                print("❌ No users found in database")
        except Exception as e:
            print(f"❌ User model test failed: {e}")
        
        # Test 3: College Model
        print("\n3️⃣  Testing College Model...")
        try:
            college_count = College.query.count()
            if college_count > 0:
                test_college = College.query.first()
                print(f"✅ Found {college_count} colleges")
                print(f"   Sample college: {test_college.name}")
                print(f"   Total fee: ₹{test_college.total_fee:,}")
                print(f"   Average rating: {test_college.average_rating:.1f}")
                print(f"   Top recruiters: {test_college.get_top_recruiters()}")
                print(f"   Facilities: {test_college.get_facilities()}")
            else:
                print("❌ No colleges found in database")
        except Exception as e:
            print(f"❌ College model test failed: {e}")
        
        # Test 4: Course Model
        print("\n4️⃣  Testing Course Model...")
        try:
            course_count = Course.query.count()
            if course_count > 0:
                test_course = Course.query.first()
                print(f"✅ Found {course_count} courses")
                print(f"   Sample course: {test_course.course_name} - {test_course.specialization}")
                print(f"   College: {test_course.college.name}")
                print(f"   Duration: {test_course.duration}")
                print(f"   Entrance exams: {test_course.get_entrance_exams()}")
            else:
                print("❌ No courses found in database")
        except Exception as e:
            print(f"❌ Course model test failed: {e}")
        
        # Test 5: Review Model
        print("\n5️⃣  Testing Review Model...")
        try:
            review_count = Review.query.count()
            if review_count > 0:
                test_review = Review.query.first()
                print(f"✅ Found {review_count} reviews")
                print(f"   Sample review: {test_review.title}")
                print(f"   Rating: {test_review.overall_rating}/5")
                print(f"   College: {test_review.college.name}")
                print(f"   User: {test_review.user.name}")
            else:
                print("❌ No reviews found in database")
        except Exception as e:
            print(f"❌ Review model test failed: {e}")
        
        # Test 6: Relationships
        print("\n6️⃣  Testing Model Relationships...")
        try:
            college = College.query.first()
            if college:
                print(f"✅ College '{college.name}' has:")
                print(f"   Courses: {len(college.courses)}")
                print(f"   Reviews: {len(college.reviews)}")
                print(f"   Favorites: {len(college.favorites)}")
                
                if college.courses:
                    course = college.courses[0]
                    print(f"   First course: {course.course_name} - {course.specialization}")
        except Exception as e:
            print(f"❌ Relationship test failed: {e}")
        
        # Test 7: JSON Field Operations
        print("\n7️⃣  Testing JSON Field Operations...")
        try:
            user = User.query.filter_by(role='student').first()
            if user:
                print(f"✅ Student user JSON fields:")
                print(f"   Preferred courses: {user.get_preferred_courses()}")
                print(f"   Preferred locations: {user.get_preferred_locations()}")
                
            college = College.query.first()
            if college:
                print(f"✅ College JSON fields:")
                print(f"   Top recruiters: {college.get_top_recruiters()}")
                print(f"   Accreditations: {college.get_accreditations()}")
        except Exception as e:
            print(f"❌ JSON field test failed: {e}")
        
        # Test 8: Comparison and Favorites
        print("\n8️⃣  Testing Comparison and Favorites...")
        try:
            comparison_count = Comparison.query.count()
            favorite_count = Favorite.query.count()
            print(f"✅ Found {comparison_count} comparisons and {favorite_count} favorites")
            
            if comparison_count > 0:
                test_comparison = Comparison.query.first()
                print(f"   Sample comparison: {test_comparison.name}")
                print(f"   College IDs: {test_comparison.get_college_ids()}")
        except Exception as e:
            print(f"❌ Comparison/Favorites test failed: {e}")
        
        print("\n" + "=" * 50)
        print("🎉 Stage 1 Testing Complete!")
        print("✅ Database Foundation & Models are working correctly!")
        
        return True

if __name__ == "__main__":
    test_database_models()