# 🎯 Stage 1: Database Foundation & Models - Setup Guide

## 📋 Prerequisites
1. Python 3.8+ installed
2. Virtual environment created

## 🚀 Installation Steps

### 1. Create Virtual Environment
```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings (optional for development)
```

### 4. Test Basic Setup
```bash
python test_stage1_simple.py
```

### 5. Initialize Database
```bash
python init_db.py
```

### 6. Run Full Tests
```bash
python tmp_rovodev_test_stage1.py
```

## ✅ Expected Results

After successful setup, you should see:
- ✅ Flask app created successfully
- ✅ All models imported successfully  
- ✅ Database tables created
- ✅ Sample data added (3 users, 3 colleges, 8 courses, 2 reviews)
- ✅ All model relationships working

## 🔧 Troubleshooting

**Import Errors**: Make sure virtual environment is activated
**Database Errors**: Check if SQLite permissions are correct
**Module Not Found**: Ensure you're in the backend directory

## 📊 Sample Data Included

**Users:**
- Admin: admin@college-compare.com / admin123
- Student: john@example.com / student123  
- Counselor: smith@counselor.com / counselor123

**Colleges:**
- IIT Delhi (Government)
- BITS Pilani (Private)
- NIT Trichy (Government)

## 🎯 Stage 1 Complete!

Once all tests pass, Stage 1 is complete and ready for Stage 2: Authentication System.