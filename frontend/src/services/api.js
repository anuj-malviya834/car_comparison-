import axios from 'axios'
import useAuthStore from '../store_context/authStore'
import { toast } from 'sonner'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    const { response } = error
    
    if (response?.status === 401) {
      // Token expired or invalid
      useAuthStore.getState().clearAuth()
      toast.error('Session expired. Please login again.')
      window.location.href = '/login'
    } else if (response?.status === 403) {
      toast.error('Access denied. Insufficient permissions.')
    } else if (response?.status >= 500) {
      toast.error('Server error. Please try again later.')
    } else if (response?.data?.message) {
      toast.error(response.data.message)
    } else {
      toast.error('An unexpected error occurred.')
    }
    
    return Promise.reject(error)
  }
)

// Auth API functions
export const authAPI = {
  login: async (email, password) => {
    const response = await api.post('/auth/login', { email, password })
    return response.data
  },

  register: async (userData) => {
    const response = await api.post('/auth/register', userData)
    return response.data
  },

  getProfile: async () => {
    const response = await api.get('/auth/profile')
    return response.data
  },

  updateProfile: async (userData) => {
    const response = await api.put('/auth/profile', userData)
    return response.data
  },

  changePassword: async (currentPassword, newPassword) => {
    const response = await api.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword
    })
    return response.data
  },

  refreshToken: async () => {
    const response = await api.post('/auth/refresh')
    return response.data
  }
}

// College API functions
export const collegeAPI = {
  getColleges: async (params = {}) => {
    const response = await api.get('/colleges', { params })
    return response.data
  },

  getCollege: async (id) => {
    const response = await api.get(`/colleges/${id}`)
    return response.data
  },

  searchColleges: async (query) => {
    const response = await api.get(`/colleges/search?q=${encodeURIComponent(query)}`)
    return response.data
  },

  getFilterOptions: async () => {
    const response = await api.get('/colleges/filters')
    return response.data
  },

  createCollege: async (collegeData) => {
    const response = await api.post('/colleges', collegeData)
    return response.data
  },

  updateCollege: async (id, collegeData) => {
    const response = await api.put(`/colleges/${id}`, collegeData)
    return response.data
  },

  deleteCollege: async (id) => {
    const response = await api.delete(`/colleges/${id}`)
    return response.data
  },

  getCollegeCourses: async (collegeId) => {
    const response = await api.get(`/colleges/${collegeId}/courses`)
    return response.data
  },

  addCourse: async (collegeId, courseData) => {
    const response = await api.post(`/colleges/${collegeId}/courses`, courseData)
    return response.data
  },

  updateCourse: async (courseId, courseData) => {
    const response = await api.put(`/colleges/courses/${courseId}`, courseData)
    return response.data
  },

  deleteCourse: async (courseId) => {
    const response = await api.delete(`/colleges/courses/${courseId}`)
    return response.data
  }
}

// Compare API functions
export const compareAPI = {
  compareColleges: async (collegeIds) => {
    const response = await api.post('/compare', { college_ids: collegeIds })
    return response.data
  },

  saveComparison: async (collegeIds, name) => {
    const response = await api.post('/compare/save', { 
      college_ids: collegeIds,
      name: name
    })
    return response.data
  },

  getSavedComparisons: async () => {
    const response = await api.get('/compare/saved')
    return response.data
  },

  getSavedComparison: async (comparisonId) => {
    const response = await api.get(`/compare/saved/${comparisonId}`)
    return response.data
  },

  deleteSavedComparison: async (comparisonId) => {
    const response = await api.delete(`/compare/saved/${comparisonId}`)
    return response.data
  }
}

export default api