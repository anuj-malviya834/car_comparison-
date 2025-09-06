# 🧪 Stage 5 Testing Checklist - College Display & Search

## Prerequisites
- Backend running on http://localhost:5000
- Frontend running on http://localhost:5173
- Sample data loaded (run backend/init_db.py)
- Stage 1-4 completed successfully

## ✅ College Listing Page Testing

### Basic Page Load
- [ ] Navigate to http://localhost:5173/colleges
- [ ] Verify page loads without errors
- [ ] Check that college cards display
- [ ] Verify search bar is visible
- [ ] Check filter options load

### College Cards Display
- [ ] Verify college cards show:
  - [ ] College name
  - [ ] Location (city, state)
  - [ ] College type badge (Government/Private)
  - [ ] Total fee amount
  - [ ] Average salary
  - [ ] Placement percentage bar
  - [ ] Course tags preview
  - [ ] View Details button
  - [ ] Compare button
  - [ ] Favorite button (heart icon)

### Search Functionality
- [ ] Type "IIT" in search bar
- [ ] Verify IIT Delhi appears in results
- [ ] Clear search and verify all colleges return
- [ ] Search for "Delhi" - should show Delhi colleges
- [ ] Search for "Engineering" - should show relevant colleges
- [ ] Test empty search results with "xyz123"

### Filter Testing
- [ ] **College Type Filter:**
  - [ ] Select "Government" - should show government colleges
  - [ ] Select "Private" - should show private colleges
  - [ ] Reset to "All Types"

- [ ] **State Filter:**
  - [ ] Select "Delhi" - should show Delhi colleges
  - [ ] Select "Tamil Nadu" - should show NIT Trichy
  - [ ] Reset to "All States"

- [ ] **Advanced Filters Toggle:**
  - [ ] Click "Advanced Filters" button
  - [ ] Verify additional filters appear
  - [ ] Click again to hide

- [ ] **City Filter (Advanced):**
  - [ ] Open advanced filters
  - [ ] Select specific city
  - [ ] Verify results update

- [ ] **Fee Range Filter (Advanced):**
  - [ ] Set minimum fee (e.g., 100000)
  - [ ] Set maximum fee (e.g., 300000)
  - [ ] Verify colleges within range show

- [ ] **Course Filter (Advanced):**
  - [ ] Select "B.Tech" course
  - [ ] Verify only colleges with B.Tech show

### Combined Filters
- [ ] Use multiple filters together:
  - [ ] Type + Government + Delhi
  - [ ] Fee range + Course type
  - [ ] Verify results match all criteria

### Active Filters
- [ ] Apply several filters
- [ ] Verify active filters show below search
- [ ] Click X on individual filter to remove
- [ ] Click "Clear All" to remove all filters

### Sorting
- [ ] Test sort options:
  - [ ] "Name A-Z" - verify alphabetical order
  - [ ] "Name Z-A" - verify reverse alphabetical
  - [ ] "Fee: Low to High" - verify fee ascending
  - [ ] "Fee: High to Low" - verify fee descending
  - [ ] "Rating: High to Low" - verify rating order
  - [ ] "Placement: High to Low" - verify placement order

### View Modes
- [ ] Click grid view button (default)
- [ ] Click list view button
- [ ] Verify layout changes appropriately
- [ ] Switch back to grid view

### Pagination
- [ ] If more than 12 colleges, verify pagination appears
- [ ] Click "Next" button
- [ ] Click "Previous" button
- [ ] Click specific page numbers
- [ ] Verify page scrolls to top on page change

## ✅ College Detail Page Testing

### Navigation to Detail
- [ ] Click "View Details" on any college card
- [ ] Verify navigation to `/colleges/:id` URL
- [ ] Verify college detail page loads

### Hero Section
- [ ] Verify college name displays prominently
- [ ] Check location shows correctly
- [ ] Verify "Back to Colleges" link works
- [ ] Check Save and Compare buttons present

### Quick Stats Cards
- [ ] Verify 4 stat cards display:
  - [ ] Total Fee with correct amount
  - [ ] Placement Rate percentage
  - [ ] Average Salary amount
  - [ ] Rating (or N/A if no rating)

### Tab Navigation
- [ ] Verify 5 tabs present: Overview, Courses, Admissions, Placements, Facilities
- [ ] Click each tab and verify content changes
- [ ] Verify active tab highlighting works

### Overview Tab Content
- [ ] Check "About" section shows description
- [ ] Verify college information table:
  - [ ] Type (Government/Private/Deemed)
  - [ ] Established year
  - [ ] NIRF Ranking
- [ ] Check contact information:
  - [ ] Website link (opens in new tab)
  - [ ] Phone number
  - [ ] Email address
- [ ] Verify accreditations badges show

### Courses Tab Content
- [ ] Verify course list displays
- [ ] Check each course shows:
  - [ ] Course name and specialization
  - [ ] Degree type badge
  - [ ] Duration
  - [ ] Course fee
  - [ ] Eligibility criteria
  - [ ] Entrance exams tags

### Admissions Tab Content
- [ ] Verify fee structure table:
  - [ ] Tuition fee
  - [ ] Hostel fee
  - [ ] Other fees
  - [ ] Total fee (highlighted)
- [ ] Check important dates section

### Placements Tab Content
- [ ] Verify placement statistics:
  - [ ] Placement rate percentage
  - [ ] Average package amount
  - [ ] Highest package amount
- [ ] Check top recruiters grid displays company names

### Facilities Tab Content
- [ ] Verify facilities list with checkmarks
- [ ] Check facilities are organized in grid
- [ ] Verify each facility has green checkmark icon

## ✅ Responsive Design Testing

### Mobile Testing (375px width)
- [ ] Test college listing page on mobile
- [ ] Verify cards stack vertically
- [ ] Check search bar is full width
- [ ] Test filter dropdowns work on mobile
- [ ] Verify college detail page is readable
- [ ] Check tabs work on mobile

### Tablet Testing (768px width)
- [ ] Test 2-column grid layout
- [ ] Verify filters layout properly
- [ ] Check detail page tabs work

### Desktop Testing (1024px+ width)
- [ ] Test 3-column grid layout
- [ ] Verify all features work smoothly
- [ ] Check hover effects on cards

## ✅ Error Handling Testing

### Backend Offline
- [ ] Stop backend server
- [ ] Try to load colleges page
- [ ] Verify error toast appears
- [ ] Check graceful error handling

### Invalid College ID
- [ ] Navigate to `/colleges/999999`
- [ ] Verify "College Not Found" message
- [ ] Check "Back to Colleges" button works

### Empty Search Results
- [ ] Search for "nonexistentcollege123"
- [ ] Verify "No colleges found" message
- [ ] Check suggestion to adjust filters

### Network Errors
- [ ] Test with slow network
- [ ] Verify loading states show
- [ ] Check timeout handling

## ✅ Performance Testing

### Loading States
- [ ] Verify loading spinner shows while fetching colleges
- [ ] Check loading state on college detail page
- [ ] Verify smooth transitions

### Search Performance
- [ ] Type quickly in search bar
- [ ] Verify no duplicate API calls
- [ ] Check search feels responsive

### Filter Performance
- [ ] Apply multiple filters quickly
- [ ] Verify results update smoothly
- [ ] Check no lag in UI updates

## 🐛 Common Issues & Solutions

### Colleges not loading
- Check backend is running on port 5000
- Verify sample data is loaded (run init_db.py)
- Check browser console for API errors

### Search not working
- Verify backend search endpoint works
- Check network tab for API calls
- Ensure search parameters are sent correctly

### Filters not applying
- Check filter options API response
- Verify filter parameters in API calls
- Check backend filter logic

### Images not showing
- College images may not be uploaded yet
- Placeholder should show with graduation cap icon
- File upload feature comes in later stages

## 🎯 Success Criteria

Stage 5 is complete when:
- ✅ College listing page loads with all colleges
- ✅ Search functionality works across all fields
- ✅ All filters work individually and combined
- ✅ Sorting options work correctly
- ✅ College detail page shows comprehensive information
- ✅ All tabs in detail page work
- ✅ Responsive design works on all devices
- ✅ Error handling provides good user experience
- ✅ Loading states provide smooth UX

## 📝 Notes

- Some features like favorites and compare are placeholders (coming in later stages)
- College images may show placeholders until upload feature is implemented
- Review system integration comes in Stage 7
- Admin features for college management come in Stage 8