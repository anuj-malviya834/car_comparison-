# 🏫 Stage 3: College Management (Backend) - Setup Guide

## 📋 Prerequisites
- Stage 1 & 2 completed successfully
- Virtual environment activated
- Admin user available for testing

## 🚀 Quick Test

### 1. Run Automated Tests
```bash
# Make sure you're in backend directory with venv activated
python tmp_rovodev_test_stage3.py
```

### 2. Start Development Server
```bash
python run_server.py
```

### 3. Test with Postman/Thunder Client
- Import `STAGE3_API_COLLECTION.json` into Postman
- Login as admin first to get access token
- Test college and course management endpoints

## 📡 API Endpoints

### College Management Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/colleges` | Get all colleges with pagination & filters | No |
| GET | `/api/colleges/{id}` | Get specific college details | No |
| POST | `/api/colleges` | Create new college | Admin Only |
| PUT | `/api/colleges/{id}` | Update college | Admin Only |
| DELETE | `/api/colleges/{id}` | Delete college | Admin Only |
| GET | `/api/colleges/search?q={query}` | Search colleges | No |
| GET | `/api/colleges/filters` | Get filter options | No |

### Course Management Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/colleges/{id}/courses` | Get courses for a college | No |
| POST | `/api/colleges/{id}/courses` | Add course to college | Admin Only |
| PUT | `/api/colleges/courses/{course_id}` | Update course | Admin Only |
| DELETE | `/api/colleges/courses/{course_id}` | Delete course | Admin Only |

### File Upload Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/uploads/college/{id}/image` | Upload college image | Admin Only |
| POST | `/api/uploads/college/{id}/brochure` | Upload college brochure | Admin Only |
| GET | `/api/uploads/images/{filename}` | Get uploaded image | No |
| GET | `/api/uploads/brochures/{filename}` | Get uploaded brochure | No |

## 🔍 Search & Filter Features

### Search Parameters
- `q` - Search query (searches in college name, city, state, courses)
- `page` - Page number (default: 1)
- `per_page` - Results per page (default: 10, max: 50)

### Filter Parameters
- `search` - College name search
- `city` - Filter by city
- `state` - Filter by state
- `type` - Filter by college type (private/government/deemed)
- `min_fee` - Minimum total fee
- `max_fee` - Maximum total fee
- `course` - Filter by course name/specialization

### Example Requests
```bash
# Get all colleges
GET /api/colleges

# Search for IIT colleges
GET /api/colleges/search?q=IIT

# Filter by city and type
GET /api/colleges?city=Delhi&type=government

# Filter by fee range
GET /api/colleges?min_fee=100000&max_fee=500000

# Pagination
GET /api/colleges?page=2&per_page=20
```

## 🧪 Manual Testing Examples

### 1. Get All Colleges
```bash
curl -X GET http://localhost:5000/api/colleges
```

### 2. Search Colleges
```bash
curl -X GET "http://localhost:5000/api/colleges/search?q=engineering"
```

### 3. Create College (Admin Only)
```bash
curl -X POST http://localhost:5000/api/colleges \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "name": "New Engineering College",
    "location_city": "Mumbai",
    "location_state": "Maharashtra",
    "college_type": "private",
    "tuition_fee": 300000,
    "hostel_fee": 80000,
    "other_fees": 30000
  }'
```

### 4. Add Course to College
```bash
curl -X POST http://localhost:5000/api/colleges/1/courses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "course_name": "B.Tech",
    "specialization": "Computer Science",
    "duration": "4 years",
    "degree_type": "undergraduate"
  }'
```

## ✅ Expected Results

After successful testing, you should see:
- ✅ College listing with pagination
- ✅ Advanced search and filtering
- ✅ College CRUD operations (admin only)
- ✅ Course management for colleges
- ✅ File upload functionality
- ✅ Proper access control (admin vs student)
- ✅ Comprehensive data validation

## 🔧 Features Implemented

### College Management
- ✅ Complete CRUD operations
- ✅ Advanced search functionality
- ✅ Multi-parameter filtering
- ✅ Pagination support
- ✅ Data validation and error handling
- ✅ Admin-only write operations

### Course Management
- ✅ Add/update/delete courses for colleges
- ✅ Course specialization support
- ✅ Entrance exam information
- ✅ Eligibility criteria
- ✅ Course fee management

### Search & Filter System
- ✅ Full-text search across multiple fields
- ✅ Location-based filtering
- ✅ Fee range filtering
- ✅ College type filtering
- ✅ Course-based filtering
- ✅ Dynamic filter options API

### File Management
- ✅ College image uploads
- ✅ Brochure/document uploads
- ✅ Secure file handling
- ✅ File type validation
- ✅ Unique filename generation

### Security & Access Control
- ✅ Role-based access control
- ✅ Admin-only write operations
- ✅ Public read access for browsing
- ✅ JWT token validation
- ✅ Input validation and sanitization

## 📊 Sample Data

The system includes sample colleges from Stage 1:
- **IIT Delhi** (Government)
- **BITS Pilani** (Private)
- **NIT Trichy** (Government)

Each with multiple courses and complete details.

## 🎯 Stage 3 Complete!

Once all tests pass, Stage 3 is complete and ready for Stage 4: Frontend Foundation & Auth UI.

## 🔑 Admin Access Required

For testing admin features, use:
- **Email**: admin@college-compare.com
- **Password**: admin123