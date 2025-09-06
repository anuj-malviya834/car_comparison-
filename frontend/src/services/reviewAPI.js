import api from './api'

// Review API functions
export const reviewAPI = {
  // Create a new review
  createReview: async (reviewData) => {
    const response = await api.post('/reviews', reviewData)
    return response.data
  },

  // Get reviews for a college
  getCollegeReviews: async (collegeId, params = {}) => {
    const response = await api.get(`/reviews/college/${collegeId}`, { params })
    return response.data
  },

  // Get a specific review
  getReview: async (reviewId) => {
    const response = await api.get(`/reviews/${reviewId}`)
    return response.data
  },

  // Update a review
  updateReview: async (reviewId, reviewData) => {
    const response = await api.put(`/reviews/${reviewId}`, reviewData)
    return response.data
  },

  // Delete a review
  deleteReview: async (reviewId) => {
    const response = await api.delete(`/reviews/${reviewId}`)
    return response.data
  },

  // Get user's reviews
  getUserReviews: async (params = {}) => {
    const response = await api.get('/reviews/user', { params })
    return response.data
  },

  // Admin: Get pending reviews
  getPendingReviews: async (params = {}) => {
    const response = await api.get('/reviews/pending', { params })
    return response.data
  },

  // Admin: Moderate a review
  moderateReview: async (reviewId, action) => {
    const response = await api.post(`/reviews/${reviewId}/moderate`, { action })
    return response.data
  }
}

export default reviewAPI