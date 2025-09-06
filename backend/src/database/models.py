from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('student', 'admin', name='user_roles'), default='student')
    
    # Profile Information
    preferred_courses = db.Column(db.Text)  # JSON string of preferred courses
    budget_min = db.Column(db.Integer)  # Minimum budget
    budget_max = db.Column(db.Integer)  # Maximum budget
    preferred_locations = db.Column(db.Text)  # JSON string of preferred cities/states
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    reviews = db.relationship('Review', backref='user', lazy=True, cascade='all, delete-orphan')
    comparisons = db.relationship('Comparison', backref='user', lazy=True, cascade='all, delete-orphan')
    favorites = db.relationship('Favorite', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def set_preferred_courses(self, courses_list):
        self.preferred_courses = json.dumps(courses_list)
    
    def get_preferred_courses(self):
        return json.loads(self.preferred_courses) if self.preferred_courses else []
    
    def set_preferred_locations(self, locations_list):
        self.preferred_locations = json.dumps(locations_list)
    
    def get_preferred_locations(self):
        return json.loads(self.preferred_locations) if self.preferred_locations else []
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'preferred_courses': self.get_preferred_courses(),
            'budget_min': self.budget_min,
            'budget_max': self.budget_max,
            'preferred_locations': self.get_preferred_locations(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class College(db.Model):
    __tablename__ = 'colleges'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    location_city = db.Column(db.String(100), nullable=False)
    location_state = db.Column(db.String(100), nullable=False)
    college_type = db.Column(db.Enum('private', 'government', 'deemed', name='college_types'), nullable=False)
    
    # Basic Information
    established_year = db.Column(db.Integer)
    website = db.Column(db.String(255))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    
    # Fees Information
    tuition_fee = db.Column(db.Integer)  # Annual tuition fee
    hostel_fee = db.Column(db.Integer)   # Annual hostel fee
    other_fees = db.Column(db.Integer)   # Other miscellaneous fees
    
    # Placement Information
    placement_percentage = db.Column(db.Float)  # Placement percentage
    average_salary = db.Column(db.Integer)      # Average salary in LPA
    highest_salary = db.Column(db.Integer)      # Highest salary in LPA
    top_recruiters = db.Column(db.Text)         # JSON string of company names
    
    # Rankings and Accreditation
    nirf_ranking = db.Column(db.Integer)
    accreditations = db.Column(db.Text)  # JSON string of accreditations (AICTE, UGC, etc.)
    
    # Facilities
    facilities = db.Column(db.Text)  # JSON string of facilities
    
    # Media
    image_url = db.Column(db.String(255))
    brochure_url = db.Column(db.String(255))
    
    # Description
    description = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    courses = db.relationship('Course', backref='college', lazy=True, cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='college', lazy=True, cascade='all, delete-orphan')
    favorites = db.relationship('Favorite', backref='college', lazy=True, cascade='all, delete-orphan')
    
    def set_top_recruiters(self, recruiters_list):
        self.top_recruiters = json.dumps(recruiters_list)
    
    def get_top_recruiters(self):
        return json.loads(self.top_recruiters) if self.top_recruiters else []
    
    def set_accreditations(self, accreditations_list):
        self.accreditations = json.dumps(accreditations_list)
    
    def get_accreditations(self):
        return json.loads(self.accreditations) if self.accreditations else []
    
    def set_facilities(self, facilities_list):
        self.facilities = json.dumps(facilities_list)
    
    def get_facilities(self):
        return json.loads(self.facilities) if self.facilities else []
    
    @property
    def total_fee(self):
        return (self.tuition_fee or 0) + (self.hostel_fee or 0) + (self.other_fees or 0)
    
    @property
    def average_rating(self):
        if self.reviews:
            return sum(review.overall_rating for review in self.reviews) / len(self.reviews)
        return 0
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location_city': self.location_city,
            'location_state': self.location_state,
            'college_type': self.college_type,
            'established_year': self.established_year,
            'website': self.website,
            'phone': self.phone,
            'email': self.email,
            'tuition_fee': self.tuition_fee,
            'hostel_fee': self.hostel_fee,
            'other_fees': self.other_fees,
            'total_fee': self.total_fee,
            'placement_percentage': self.placement_percentage,
            'average_salary': self.average_salary,
            'highest_salary': self.highest_salary,
            'top_recruiters': self.get_top_recruiters(),
            'nirf_ranking': self.nirf_ranking,
            'accreditations': self.get_accreditations(),
            'facilities': self.get_facilities(),
            'image_url': self.image_url,
            'brochure_url': self.brochure_url,
            'description': self.description,
            'average_rating': self.average_rating,
            'courses': [course.to_dict() for course in self.courses],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Course(db.Model):
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    
    course_name = db.Column(db.String(200), nullable=False)  # e.g., "B.Tech"
    specialization = db.Column(db.String(200))  # e.g., "Computer Science"
    duration = db.Column(db.String(50))  # e.g., "4 years"
    degree_type = db.Column(db.Enum('undergraduate', 'postgraduate', 'diploma', 'certificate', name='degree_types'))
    
    # Course specific fees (if different from college general fees)
    course_fee = db.Column(db.Integer)
    
    # Eligibility and Requirements
    eligibility = db.Column(db.Text)
    entrance_exams = db.Column(db.Text)  # JSON string of entrance exams
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_entrance_exams(self, exams_list):
        self.entrance_exams = json.dumps(exams_list)
    
    def get_entrance_exams(self):
        return json.loads(self.entrance_exams) if self.entrance_exams else []
    
    def to_dict(self):
        return {
            'id': self.id,
            'course_name': self.course_name,
            'specialization': self.specialization,
            'duration': self.duration,
            'degree_type': self.degree_type,
            'course_fee': self.course_fee,
            'eligibility': self.eligibility,
            'entrance_exams': self.get_entrance_exams()
        }


class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    
    # Ratings (1-5 scale)
    overall_rating = db.Column(db.Float, nullable=False)
    teaching_quality = db.Column(db.Float)
    infrastructure = db.Column(db.Float)
    placements = db.Column(db.Float)
    hostel = db.Column(db.Float)
    student_life = db.Column(db.Float)
    
    # Review Content
    title = db.Column(db.String(200))
    comment = db.Column(db.Text)
    
    # Review Status
    status = db.Column(db.Enum('pending', 'approved', 'rejected', name='review_status'), default='pending')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_name': self.user.name,
            'overall_rating': self.overall_rating,
            'teaching_quality': self.teaching_quality,
            'infrastructure': self.infrastructure,
            'placements': self.placements,
            'hostel': self.hostel,
            'student_life': self.student_life,
            'title': self.title,
            'comment': self.comment,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Comparison(db.Model):
    __tablename__ = 'comparisons'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200))  # User-given name for the comparison
    college_ids = db.Column(db.Text, nullable=False)  # JSON string of college IDs
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_college_ids(self, college_ids_list):
        self.college_ids = json.dumps(college_ids_list)
    
    def get_college_ids(self):
        return json.loads(self.college_ids) if self.college_ids else []
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'college_ids': self.get_college_ids(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Favorite(db.Model):
    __tablename__ = 'favorites'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Ensure unique user-college combination
    __table_args__ = (db.UniqueConstraint('user_id', 'college_id', name='unique_user_college_favorite'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'college': self.college.to_dict(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }