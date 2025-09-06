# 🔐 Stage 2: Authentication System - Setup Guide

## 📋 Prerequisites
- Stage 1 completed successfully
- Virtual environment activated
- Dependencies installed

## 🚀 Quick Test

### 1. Run Automated Tests
```bash
# Make sure you're in backend directory with venv activated
python tmp_rovodev_test_stage2.py
```

### 2. Start Development Server
```bash
python run_server.py
```

### 3. Test with Postman/Thunder Client
- Import `STAGE2_API_COLLECTION.json` into Postman
- Run the requests in order (Register → Login → Get Profile → etc.)

## 📡 API Endpoints

### Authentication Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register` | Register new user | No |
| POST | `/api/auth/login` | Login user | No |
| POST | `/api/auth/refresh` | Refresh access token | Refresh Token |
| GET | `/api/auth/profile` | Get user profile | Access Token |
| PUT | `/api/auth/profile` | Update user profile | Access Token |
| POST | `/api/auth/change-password` | Change password | Access Token |

## 🧪 Manual Testing Examples

### 1. Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com", 
    "password": "test123",
    "role": "student"
  }'
```

### 2. Login User
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123"
  }'
```

### 3. Get Profile (replace TOKEN with actual token)
```bash
curl -X GET http://localhost:5000/api/auth/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## ✅ Expected Results

After successful testing, you should see:
- ✅ User registration with validation
- ✅ User login with JWT tokens
- ✅ Protected route access with tokens
- ✅ Profile update functionality
- ✅ Password change functionality
- ✅ Token refresh mechanism
- ✅ Role-based access control

## 🔧 Features Implemented

### Security Features
- ✅ Password hashing with bcrypt
- ✅ JWT access and refresh tokens
- ✅ Email validation
- ✅ Password strength validation
- ✅ Duplicate email prevention
- ✅ Role-based access decorators

### User Management
- ✅ User registration (student/admin roles)
- ✅ User login/logout
- ✅ Profile management
- ✅ Password change
- ✅ Preference settings (courses, budget, locations)

### API Security
- ✅ Protected routes with JWT
- ✅ Role-based access control
- ✅ Token refresh mechanism
- ✅ Proper error handling
- ✅ Input validation

## 🎯 Stage 2 Complete!

Once all tests pass, Stage 2 is complete and ready for Stage 3: College Management (Backend).

## 🔑 Test Credentials

From Stage 1 sample data:
- **Admin**: admin@college-compare.com / admin123
- **Student**: john@example.com / student123