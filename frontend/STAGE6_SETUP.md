# ⚖️ Stage 6: Core Comparison Feature - Setup Guide

## 📋 Prerequisites
- Stage 1-5 completed successfully
- Backend running on http://localhost:5000
- Frontend running on http://localhost:5173
- Sample college data loaded

## 🚀 Quick Start

### 1. Restart Backend (to include new compare routes)
```bash
cd backend
python run_server.py
```

### 2. Test Comparison Feature
- Navigate to http://localhost:5173/colleges
- Click "Compare" button on college cards
- Watch the floating compare bar appear
- Click "Compare Now" when you have 2+ colleges

## 🎯 What's Implemented in Stage 6

### ✅ Backend Comparison API
- **POST /api/compare** - Compare multiple colleges
- **POST /api/compare/save** - Save comparison (authenticated users)
- **GET /api/compare/saved** - Get saved comparisons
- **GET /api/compare/saved/:id** - Get specific saved comparison
- **DELETE /api/compare/saved/:id** - Delete saved comparison

### ✅ Frontend Comparison System
- **Compare Store** - Zustand store for comparison state
- **College Selection** - Add/remove colleges from comparison
- **Floating Compare Bar** - Shows selected colleges
- **Comparison Page** - Side-by-side college comparison
- **Save Functionality** - Save comparisons for later

### ✅ Comparison Features
- **Multi-College Selection** - Select 2-4 colleges to compare
- **Real-time Updates** - Compare bar updates as you select
- **Structured Comparison** - Organized by categories (Basic Info, Fees, Placements, etc.)
- **Tabbed Interface** - Easy navigation between comparison sections
- **Save & Export** - Save comparisons and export to PDF

## 🔧 Key Components

### CompareStore (Zustand)
- Manages selected colleges state
- Handles add/remove operations
- Validates selection limits (2-4 colleges)
- Persists selection across sessions

### CompareBar Component
- Floating bar at bottom of screen
- Shows selected colleges with remove option
- "Compare Now" button when ready
- Clear all functionality

### ComparePage Component
- Side-by-side college comparison
- Tabbed interface for different categories
- Save comparison functionality
- Export to PDF option
- Clear all and navigation

### Updated CollegeCard
- Compare button with selection state
- Visual feedback (green when selected)
- Integration with compare store

## 📊 Comparison Categories

### 1. Basic Information
- College name and location
- College type (Government/Private/Deemed)
- Established year
- NIRF ranking

### 2. Fee Structure
- Tuition fee
- Hostel fee
- Other fees
- **Total fee (highlighted)**

### 3. Placement Statistics
- Placement rate percentage
- Average salary package
- Highest salary package
- Top recruiters

### 4. Academic Information
- Total courses offered
- Popular courses
- Accreditations

### 5. Facilities
- Total facilities count
- Key facilities list

## 🧪 Testing Checklist

### College Selection
- [ ] Navigate to `/colleges`
- [ ] Click "Compare" on first college
- [ ] Verify compare bar appears at bottom
- [ ] Click "Compare" on second college
- [ ] Verify "Compare Now" button appears
- [ ] Try adding 3rd and 4th college
- [ ] Try adding 5th college (should show error)

### Compare Bar Functionality
- [ ] Verify selected colleges show in bar
- [ ] Click X on college to remove
- [ ] Verify college removed from selection
- [ ] Click "Clear All" to remove all
- [ ] Verify bar disappears when empty

### Comparison Page
- [ ] Select 2+ colleges and click "Compare Now"
- [ ] Verify navigation to `/compare`
- [ ] Check all college headers display
- [ ] Test all 5 tabs (Basic Info, Fees, Placements, Academics, Facilities)
- [ ] Verify comparison table shows correct data
- [ ] Test "Back to Colleges" navigation

### Save Functionality (Authenticated Users)
- [ ] Login to test save feature
- [ ] Click "Save Comparison" button
- [ ] Enter comparison name and save
- [ ] Verify success message
- [ ] Test without login (should show error)

### Export & Clear
- [ ] Click "Export PDF" (opens print dialog)
- [ ] Click "Clear All" and verify redirect
- [ ] Test navigation back to colleges

## 🔗 API Integration

### Compare Endpoints
```bash
# Compare colleges
POST /api/compare
{
  "college_ids": [1, 2, 3]
}

# Save comparison (requires auth)
POST /api/compare/save
{
  "college_ids": [1, 2, 3],
  "name": "My Comparison"
}

# Get saved comparisons (requires auth)
GET /api/compare/saved

# Get specific comparison (requires auth)
GET /api/compare/saved/1

# Delete comparison (requires auth)
DELETE /api/compare/saved/1
```

### Response Format
```json
{
  "success": true,
  "comparison": {
    "colleges": [...],
    "comparison_table": {
      "basic_info": [...],
      "fees": [...],
      "placements": [...],
      "academics": [...],
      "facilities": [...]
    }
  }
}
```

## 🎨 UI/UX Features

### Visual Feedback
- **Selected State** - Green button when college added
- **Progress Indicator** - Shows X/4 colleges selected
- **Floating Bar** - Always visible when colleges selected
- **Loading States** - Smooth loading indicators

### Responsive Design
- **Mobile Optimized** - Works on all screen sizes
- **Touch Friendly** - Easy touch interactions
- **Scrollable Tables** - Horizontal scroll on mobile

### User Experience
- **Persistent Selection** - Maintains selection across pages
- **Quick Actions** - Easy add/remove operations
- **Clear Feedback** - Toast notifications for actions
- **Intuitive Navigation** - Clear paths between features

## 🚀 Advanced Features

### State Management
- **Persistent Storage** - Selection survives page refresh
- **Cross-page State** - Works across different pages
- **Validation** - Prevents invalid selections

### Comparison Logic
- **Structured Data** - Organized comparison categories
- **Flexible Display** - Handles missing data gracefully
- **Highlighting** - Important metrics highlighted

### Save System
- **User-specific** - Each user's saved comparisons
- **Named Comparisons** - Custom names for easy identification
- **CRUD Operations** - Full create, read, update, delete

## 🎯 Stage 6 Complete!

Once you can successfully:
- ✅ Select colleges for comparison
- ✅ See floating compare bar
- ✅ View side-by-side comparison
- ✅ Navigate between comparison sections
- ✅ Save comparisons (when logged in)
- ✅ Clear and manage selections

Stage 6 is complete and ready for Stage 7: Reviews & Ratings System!

## 📝 Notes

- Compare feature works for both authenticated and guest users
- Save functionality requires authentication
- PDF export uses browser's print functionality
- Maximum 4 colleges can be compared at once
- Minimum 2 colleges required for comparison