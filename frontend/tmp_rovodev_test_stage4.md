# 🧪 Stage 4 Testing Checklist

## Prerequisites
- Backend running on http://localhost:5000
- Frontend running on http://localhost:5173
- Sample data loaded (run backend/init_db.py)

## ✅ Manual Testing Checklist

### 1. Home Page Testing
- [ ] Navigate to http://localhost:5173
- [ ] Verify hero section displays correctly
- [ ] Check "Browse Colleges" and "Get Started" buttons work
- [ ] Verify features section shows 3 feature cards
- [ ] Check stats section displays numbers
- [ ] Verify CTA section at bottom
- [ ] Test responsive design on mobile

### 2. Registration Testing
- [ ] Click "Sign Up" or navigate to `/register`
- [ ] Test form validation:
  - [ ] Empty fields show errors
  - [ ] Invalid email format shows error
  - [ ] Password less than 6 chars shows error
  - [ ] Password mismatch shows error
- [ ] Test successful registration:
  - [ ] Fill valid data
  - [ ] Select role (student/admin)
  - [ ] Submit and verify redirect to login
  - [ ] Check toast notification

### 3. Login Testing
- [ ] Navigate to `/login`
- [ ] Test form validation:
  - [ ] Empty fields show errors
  - [ ] Invalid credentials show error
- [ ] Test successful login:
  - [ ] Use: admin@college-compare.com / admin123
  - [ ] Verify redirect to dashboard
  - [ ] Check navbar shows user info
  - [ ] Verify admin role badge shows

### 4. Navigation Testing
- [ ] Test navbar on desktop:
  - [ ] Logo links to home
  - [ ] Browse Colleges link works
  - [ ] Dashboard link works (when logged in)
  - [ ] Admin Panel link shows for admin
  - [ ] User info displays correctly
  - [ ] Logout button works
- [ ] Test mobile navigation:
  - [ ] Hamburger menu toggles
  - [ ] All links work in mobile menu
  - [ ] User info shows in mobile menu

### 5. Dashboard Testing
- [ ] Access `/dashboard` (must be logged in)
- [ ] Verify welcome message shows user name
- [ ] Check stats cards display numbers
- [ ] Test quick action links:
  - [ ] Browse Colleges
  - [ ] Compare Colleges (placeholder)
  - [ ] Update Profile (placeholder)
- [ ] Verify recent activity section
- [ ] For admin users, check admin actions section

### 6. Protected Routes Testing
- [ ] Logout and try accessing `/dashboard`
- [ ] Verify redirect to login page
- [ ] Login and verify access granted
- [ ] Test admin-only routes:
  - [ ] Login as student
  - [ ] Try accessing `/admin`
  - [ ] Verify redirect to dashboard
  - [ ] Login as admin and verify access

### 7. Authentication State Testing
- [ ] Login and refresh page
- [ ] Verify user stays logged in
- [ ] Check localStorage for auth data
- [ ] Test logout clears state
- [ ] Test token expiration handling

### 8. Error Handling Testing
- [ ] Test with backend offline
- [ ] Verify error toasts appear
- [ ] Test invalid API responses
- [ ] Check form error handling

### 9. Responsive Design Testing
- [ ] Test on mobile (375px width)
- [ ] Test on tablet (768px width)
- [ ] Test on desktop (1024px+ width)
- [ ] Verify all components are responsive
- [ ] Check mobile navigation works

### 10. Toast Notifications Testing
- [ ] Successful login shows success toast
- [ ] Successful registration shows success toast
- [ ] Logout shows success toast
- [ ] API errors show error toasts
- [ ] Form validation shows inline errors

## 🐛 Common Issues & Solutions

### Frontend won't start
```bash
# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### API connection issues
- Check backend is running on port 5000
- Verify .env file has correct API URL
- Check browser console for CORS errors

### Authentication not working
- Verify backend auth endpoints work (use Postman)
- Check browser localStorage for auth data
- Verify JWT tokens are being sent in requests

### Styling issues
- Ensure TailwindCSS is properly configured
- Check for conflicting CSS
- Verify all Tailwind classes are valid

## 🎯 Success Criteria

Stage 4 is complete when:
- ✅ All authentication flows work
- ✅ Protected routes function correctly
- ✅ Role-based access control works
- ✅ Responsive design works on all devices
- ✅ Error handling provides good UX
- ✅ State management persists across sessions
- ✅ Integration with backend APIs works

## 📝 Notes

- Some links lead to placeholder pages (coming in later stages)
- Dashboard stats are currently mock data
- College listing and comparison features come in Stage 5-6
- Admin panel functionality comes in Stage 8