import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Toaster } from 'sonner'
import Navbar from './components/layout/Navbar'
import ProtectedRoute from './components/layout/ProtectedRoute'
import Home from './pages/Home'
import Login from './components/auth/Login'
import Register from './components/auth/Register'
import Dashboard from './pages/Dashboard'
import CollegeList from './pages/CollegeList'
import CollegeDetail from './pages/CollegeDetail'
import ComparePage from './pages/ComparePage'
import CompareBar from './components/compare/CompareBar'
import AdminLayout from './pages/admin/AdminLayout'
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminColleges from './pages/admin/AdminColleges'
import AdminReviews from './pages/admin/AdminReviews'
import AdminUsers from './pages/admin/AdminUsers'
import AdminAnalytics from './pages/admin/AdminAnalytics'
import AdminSettings from './pages/admin/AdminSettings'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <Routes>
          {/* Public Routes */}
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          {/* Protected Routes */}
          <Route 
            path="/dashboard" 
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            } 
          />
          
          {/* Admin Routes */}
          <Route 
            path="/admin/*" 
            element={
              <ProtectedRoute adminOnly>
                <AdminLayout />
              </ProtectedRoute>
            } 
          >
            <Route index element={<AdminDashboard />} />
            <Route path="colleges" element={<AdminColleges />} />
            <Route path="reviews" element={<AdminReviews />} />
            <Route path="users" element={<AdminUsers />} />
            <Route path="analytics" element={<AdminAnalytics />} />
            <Route path="settings" element={<AdminSettings />} />
          </Route>
          
          {/* College Routes */}
          <Route path="/colleges" element={<CollegeList />} />
          <Route path="/colleges/:id" element={<CollegeDetail />} />
          
          {/* Profile Route */}
          <Route 
            path="/profile" 
            element={
              <ProtectedRoute>
                <div className="p-8 text-center">
                  <h1 className="text-2xl font-bold">Profile Management</h1>
                  <p className="text-gray-600 mt-2">Coming soon!</p>
                </div>
              </ProtectedRoute>
            } 
          />
          
          {/* Compare Route */}
          <Route path="/compare" element={<ComparePage />} />
          
          {/* 404 Route */}
          <Route 
            path="*" 
            element={
              <div className="p-8 text-center">
                <h1 className="text-2xl font-bold">Page Not Found</h1>
                <p className="text-gray-600 mt-2">The page you're looking for doesn't exist.</p>
              </div>
            } 
          />
        </Routes>
        
        {/* Toast Notifications */}
        <Toaster 
          position="top-right" 
          richColors 
          closeButton 
        />
        
        {/* Floating Compare Bar */}
        <CompareBar />
      </div>
    </Router>
  )
}

export default App
