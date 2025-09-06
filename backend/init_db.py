#!/usr/bin/env python3
"""
Database initialization script for College Comparison App
Run this script to create all database tables and add sample data
"""

from src import create_app
from src.database import db, User, College, Course, Review, Comparison, Favorite

def init_database():
    """Initialize database with tables and sample data"""
    app = create_app()
    
    with app.app_context():
        print("🗄️  Creating database tables...")
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Check if we already have data
        if User.query.first():
            print("📊 Database already contains data. Skipping sample data creation.")
            return
        
        print("📝 Adding sample data...")
        
        # Create sample users
        admin_user = User(
            name="Admin User",
            email="admin@college-compare.com",
            role="admin"
        )
        admin_user.set_password("admin123")
        
        student_user = User(
            name="John Doe",
            email="john@example.com",
            role="student",
            budget_min=100000,
            budget_max=500000
        )
        student_user.set_password("student123")
        student_user.set_preferred_courses(["B.Tech", "Computer Science"])
        student_user.set_preferred_locations(["Delhi", "Mumbai", "Bangalore"])
        
        db.session.add_all([admin_user, student_user])
        db.session.commit()
        
        # Create sample colleges
        iit_delhi = College(
            name="Indian Institute of Technology Delhi",
            location_city="New Delhi",
            location_state="Delhi",
            college_type="government",
            established_year=1961,
            website="https://home.iitd.ac.in/",
            tuition_fee=250000,
            hostel_fee=50000,
            other_fees=25000,
            placement_percentage=95.5,
            average_salary=1500000,
            highest_salary=5000000,
            nirf_ranking=2,
            description="Premier engineering institute known for excellence in technology and research."
        )
        iit_delhi.set_top_recruiters(["Google", "Microsoft", "Amazon", "Goldman Sachs"])
        iit_delhi.set_accreditations(["AICTE", "UGC", "NBA"])
        iit_delhi.set_facilities(["Library", "Hostel", "Sports Complex", "Labs", "WiFi", "Cafeteria"])
        
        bits_pilani = College(
            name="Birla Institute of Technology and Science Pilani",
            location_city="Pilani",
            location_state="Rajasthan",
            college_type="private",
            established_year=1964,
            website="https://www.bits-pilani.ac.in/",
            tuition_fee=400000,
            hostel_fee=80000,
            other_fees=30000,
            placement_percentage=92.0,
            average_salary=1200000,
            highest_salary=4500000,
            nirf_ranking=25,
            description="Leading private technical university with strong industry connections."
        )
        bits_pilani.set_top_recruiters(["TCS", "Infosys", "Wipro", "Accenture", "IBM"])
        bits_pilani.set_accreditations(["AICTE", "UGC"])
        bits_pilani.set_facilities(["Library", "Hostel", "Sports", "Labs", "WiFi", "Medical Center"])
        
        nit_trichy = College(
            name="National Institute of Technology Tiruchirappalli",
            location_city="Tiruchirappalli",
            location_state="Tamil Nadu",
            college_type="government",
            established_year=1964,
            website="https://www.nitt.edu/",
            tuition_fee=180000,
            hostel_fee=40000,
            other_fees=20000,
            placement_percentage=88.5,
            average_salary=1000000,
            highest_salary=3500000,
            nirf_ranking=9,
            description="Top-tier National Institute of Technology with excellent academic programs."
        )
        nit_trichy.set_top_recruiters(["Infosys", "TCS", "L&T", "BHEL", "Cognizant"])
        nit_trichy.set_accreditations(["AICTE", "UGC", "NBA"])
        nit_trichy.set_facilities(["Library", "Hostel", "Sports", "Labs", "WiFi"])
        
        db.session.add_all([iit_delhi, bits_pilani, nit_trichy])
        db.session.commit()
        
        # Create sample courses
        courses_data = [
            # IIT Delhi courses
            {"college": iit_delhi, "course_name": "B.Tech", "specialization": "Computer Science", "duration": "4 years", "degree_type": "undergraduate"},
            {"college": iit_delhi, "course_name": "B.Tech", "specialization": "Electrical Engineering", "duration": "4 years", "degree_type": "undergraduate"},
            {"college": iit_delhi, "course_name": "M.Tech", "specialization": "Computer Science", "duration": "2 years", "degree_type": "postgraduate"},
            
            # BITS Pilani courses
            {"college": bits_pilani, "course_name": "B.E.", "specialization": "Computer Science", "duration": "4 years", "degree_type": "undergraduate"},
            {"college": bits_pilani, "course_name": "B.E.", "specialization": "Electronics", "duration": "4 years", "degree_type": "undergraduate"},
            {"college": bits_pilani, "course_name": "MBA", "specialization": "General", "duration": "2 years", "degree_type": "postgraduate"},
            
            # NIT Trichy courses
            {"college": nit_trichy, "course_name": "B.Tech", "specialization": "Computer Science", "duration": "4 years", "degree_type": "undergraduate"},
            {"college": nit_trichy, "course_name": "B.Tech", "specialization": "Mechanical Engineering", "duration": "4 years", "degree_type": "undergraduate"},
        ]
        
        for course_data in courses_data:
            course = Course(**course_data)
            course.set_entrance_exams(["JEE Advanced"] if "IIT" in course_data["college"].name else ["JEE Main"])
            db.session.add(course)
        
        db.session.commit()
        
        # Create sample reviews
        review1 = Review(
            user_id=student_user.id,
            college_id=iit_delhi.id,
            overall_rating=4.5,
            teaching_quality=4.8,
            infrastructure=4.2,
            placements=4.9,
            hostel=3.8,
            student_life=4.0,
            title="Excellent academic environment",
            comment="Great faculty and research opportunities. Placements are outstanding.",
            status="approved"
        )
        
        review2 = Review(
            user_id=student_user.id,
            college_id=bits_pilani.id,
            overall_rating=4.2,
            teaching_quality=4.5,
            infrastructure=4.0,
            placements=4.3,
            hostel=4.1,
            student_life=4.4,
            title="Good overall experience",
            comment="Strong industry connections and practical learning approach.",
            status="approved"
        )
        
        db.session.add_all([review1, review2])
        
        # Create sample favorite
        favorite = Favorite(user_id=student_user.id, college_id=iit_delhi.id)
        db.session.add(favorite)
        
        # Create sample comparison
        comparison = Comparison(
            user_id=student_user.id,
            name="Top Engineering Colleges",
        )
        comparison.set_college_ids([iit_delhi.id, bits_pilani.id, nit_trichy.id])
        db.session.add(comparison)
        
        db.session.commit()
        
        print("✅ Sample data added successfully!")
        print("\n📊 Database Summary:")
        print(f"   Users: {User.query.count()}")
        print(f"   Colleges: {College.query.count()}")
        print(f"   Courses: {Course.query.count()}")
        print(f"   Reviews: {Review.query.count()}")
        print(f"   Comparisons: {Comparison.query.count()}")
        print(f"   Favorites: {Favorite.query.count()}")
        
        print("\n🔑 Test Credentials:")
        print("   Admin: admin@college-compare.com / admin123")
        print("   Student: john@example.com / student123")

if __name__ == "__main__":
    init_database()