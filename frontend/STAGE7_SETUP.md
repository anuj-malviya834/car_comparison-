# ⭐ Stage 7: Reviews & Ratings System - Setup Guide

## 📋 Prerequisites
- Stage 1-6 completed successfully
- Backend running on http://localhost:5000
- Frontend running on http://localhost:5173
- User accounts available for testing

## 🚀 Quick Start

### 1. Restart Backend (to include new review routes)
```bash
cd backend
python run_server.py
```

### 2. Test Review System
- Navigate to any college detail page
- Click on "Reviews" tab
- Login and try writing a review
- Test admin review moderation

## 🎯 What's Implemented in Stage 7

### ✅ Backend Review API
- **POST /api/reviews** - Submit new review (authenticated users)
- **GET /api/reviews/college/:id** - Get college reviews with stats
- **PUT /api/reviews/:id** - Update own review
- **DELETE /api/reviews/:id** - Delete own review
- **GET /api/reviews/user** - Get user's reviews
- **GET /api/reviews/pending** - Get pending reviews (admin)
- **POST /api/reviews/:id/moderate** - Approve/reject reviews (admin)

### ✅ Frontend Review System
- **Review Section** - Complete review display with ratings
- **Review Form** - Multi-category rating submission
- **Review Cards** - Individual review display
- **Rating Statistics** - Overall ratings and distribution
- **Review Moderation** - Admin approval workflow

### ✅ Review Features
- **Multi-Category Ratings** - Overall, Teaching, Infrastructure, Placements, Hostel, Student Life
- **Review Submission** - Title and detailed comments
- **Rating Statistics** - Average ratings and distribution charts
- **Review Moderation** - Admin approval before publishing
- **User Management** - Users can edit/delete their own reviews

## 🔧 Key Components

### ReviewSection Component
- Displays college reviews with pagination
- Shows rating statistics and distribution
- Handles review form modal
- Integrates with authentication

### ReviewForm Component
- Multi-category star rating system
- Title and comment fields
- Form validation and submission
- Modal interface with responsive design

### ReviewCard Component
- Individual review display
- Star ratings for all categories
- User information and timestamps
- Status badges (pending/approved/rejected)

### Backend Review System
- Review CRUD operations
- Rating statistics calculation
- Admin moderation workflow
- User ownership validation

## 📊 Review Categories

### 1. Overall Rating (Required)
- Main rating that affects college average
- Required for all reviews
- 1-5 star scale

### 2. Category Ratings (Optional)
- **Teaching Quality** - Faculty and instruction quality
- **Infrastructure** - Buildings, labs, equipment
- **Placements** - Job placement support and success
- **Hostel** - Accommodation facilities
- **Student Life** - Campus culture and activities

### 3. Text Reviews
- **Title** - Short summary (optional, 200 chars)
- **Comment** - Detailed review (optional, 1000 chars)

## 🧪 Testing Checklist

### Review Submission (Authenticated Users)
- [ ] Navigate to any college detail page
- [ ] Click "Reviews" tab
- [ ] Click "Write Review" button (requires login)
- [ ] Fill out review form with ratings
- [ ] Submit review and verify success message
- [ ] Check review shows as "Pending Review"

### Review Display
- [ ] View reviews section on college page
- [ ] Check rating statistics display
- [ ] Verify rating distribution chart
- [ ] Test pagination if multiple reviews
- [ ] Check category ratings display

### Review Management (User)
- [ ] Login and submit a review
- [ ] Try submitting another review for same college (should fail)
- [ ] Edit your own review
- [ ] Delete your own review
- [ ] Try editing someone else's review (should fail)

### Admin Moderation
- [ ] Login as admin (admin@college-compare.com / admin123)
- [ ] Navigate to admin panel (coming in Stage 8)
- [ ] View pending reviews
- [ ] Approve a review and verify it appears
- [ ] Reject a review and verify it's hidden

### Rating Statistics
- [ ] Submit reviews and check average calculations
- [ ] Verify rating distribution updates
- [ ] Check category averages display correctly
- [ ] Test with no reviews (should show "No Reviews Yet")

## 🔗 API Integration

### Review Endpoints
```bash
# Submit review (requires auth)
POST /api/reviews
{
  "college_id": 1,
  "overall_rating": 4.5,
  "teaching_quality": 4,
  "infrastructure": 5,
  "placements": 4,
  "hostel": 3,
  "student_life": 4,
  "title": "Great college experience",
  "comment": "Detailed review text..."
}

# Get college reviews
GET /api/reviews/college/1?page=1&per_page=5

# Moderate review (admin only)
POST /api/reviews/1/moderate
{
  "action": "approve"  // or "reject"
}
```

### Response Format
```json
{
  "success": true,
  "reviews": [...],
  "rating_stats": {
    "total_reviews": 10,
    "average_overall": 4.2,
    "average_teaching": 4.1,
    "average_infrastructure": 4.3,
    "average_placements": 4.0,
    "average_hostel": 3.8,
    "average_student_life": 4.2,
    "rating_distribution": {
      "1": 0, "2": 1, "3": 2, "4": 4, "5": 3
    }
  }
}
```

## 🎨 UI/UX Features

### Visual Design
- **Star Ratings** - Interactive 5-star rating system
- **Rating Distribution** - Visual bar charts
- **Category Icons** - Emojis for different categories
- **Status Badges** - Color-coded review status
- **Responsive Layout** - Works on all devices

### User Experience
- **Modal Form** - Clean review submission interface
- **Real-time Feedback** - Immediate visual feedback
- **Pagination** - Smooth review browsing
- **Authentication Flow** - Clear login prompts
- **Validation** - Helpful error messages

### Review Workflow
1. **Submit** - User writes and submits review
2. **Pending** - Review awaits admin approval
3. **Approved** - Review becomes visible to all
4. **Rejected** - Review is hidden (admin decision)

## 🔒 Security & Validation

### Backend Validation
- **Rating Range** - All ratings must be 1-5
- **User Ownership** - Users can only edit their own reviews
- **Duplicate Prevention** - One review per user per college
- **Admin Authorization** - Only admins can moderate
- **Input Sanitization** - Text fields are validated

### Frontend Validation
- **Required Fields** - Overall rating is mandatory
- **Character Limits** - Title (200) and comment (1000) limits
- **Star Rating UI** - Visual feedback for selections
- **Form Validation** - Real-time validation messages

## 🎯 Stage 7 Complete!

Once you can successfully:
- ✅ Submit reviews with ratings
- ✅ View reviews on college pages
- ✅ See rating statistics and distribution
- ✅ Edit and delete own reviews
- ✅ Admin can moderate reviews
- ✅ Rating calculations work correctly

Stage 7 is complete and ready for Stage 8: Admin Panel!

## 📝 Notes

- Reviews require admin approval before being visible
- Users can only review each college once
- Rating statistics update automatically
- Admin moderation features will be enhanced in Stage 8
- Review system integrates with existing college data