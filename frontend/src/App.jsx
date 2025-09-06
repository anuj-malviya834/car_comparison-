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
                <div className="p-8 text-center">
                  <h1 className="text-2xl font-bold">Admin Panel</h1>
                  <p className="text-gray-600 mt-2">Coming in Stage 8!</p>
                </div>
              </ProtectedRoute>
            } 
          />
          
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
