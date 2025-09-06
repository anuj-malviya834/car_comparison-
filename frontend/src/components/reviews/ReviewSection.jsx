import { useState, useEffect } from 'react'
import { Star, Plus, ChartBar } from 'phosphor-react'
import { toast } from 'sonner'
import { reviewAPI } from '../../services/reviewAPI'
import useAuthStore from '../../store_context/authStore'
import ReviewCard from './ReviewCard'
import ReviewForm from './ReviewForm'

function ReviewSection({ college }) {
  const { isAuthenticated, user } = useAuthStore()
  const [reviews, setReviews] = useState([])
  const [ratingStats, setRatingStats] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [showReviewForm, setShowReviewForm] = useState(false)
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 5,
    total: 0,
    pages: 0,
    has_next: false,
    has_prev: false
  })

  useEffect(() => {
    fetchReviews()
  }, [college.id, pagination.page])

  const fetchReviews = async () => {
    setIsLoading(true)
    try {
      const response = await reviewAPI.getCollegeReviews(college.id, {
        page: pagination.page,
        per_page: pagination.per_page
      })
      
      if (response.success) {
        setReviews(response.reviews)
        setRatingStats(response.rating_stats)
        setPagination(response.pagination)
      }
    } catch (error) {
      console.error('Error fetching reviews:', error)
      toast.error('Failed to load reviews')
    } finally {
      setIsLoading(false)
    }
  }

  const handleReviewSubmitted = () => {
    fetchReviews() // Refresh reviews after submission
  }

  const handlePageChange = (newPage) => {
    setPagination(prev => ({ ...prev, page: newPage }))
  }

  const renderStars = (rating) => {
    return (
      <div className="flex items-center">
        {[1, 2, 3, 4, 5].map((star) => (
          <Star
            key={star}
            className={`h-5 w-5 ${
              star <= rating ? 'text-yellow-400 fill-current' : 'text-gray-300'
            }`}
          />
        ))}
        <span className="ml-2 text-lg font-semibold text-gray-900">
          {rating.toFixed(1)}
        </span>
      </div>
    )
  }

  const renderRatingBar = (rating, count, total) => {
    const percentage = total > 0 ? (count / total) * 100 : 0
    
    return (
      <div className="flex items-center space-x-2">
        <span className="text-sm text-gray-600 w-8">{rating}★</span>
        <div className="flex-1 bg-gray-200 rounded-full h-2">
          <div
            className="bg-yellow-400 h-2 rounded-full"
            style={{ width: `${percentage}%` }}
          ></div>
        </div>
        <span className="text-sm text-gray-600 w-8">{count}</span>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="animate-pulse">
          <div className="h-6 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="space-y-3">
            <div className="h-4 bg-gray-200 rounded"></div>
            <div className="h-4 bg-gray-200 rounded w-5/6"></div>
            <div className="h-4 bg-gray-200 rounded w-4/6"></div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-md">
      {/* Header */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">
            Student Reviews ({ratingStats?.total_reviews || 0})
          </h3>
          
          {isAuthenticated && (
            <button
              onClick={() => setShowReviewForm(true)}
              className="flex items-center px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-sm font-medium"
            >
              <Plus className="h-4 w-4 mr-2" />
              Write Review
            </button>
          )}
        </div>
      </div>

      {/* Rating Overview */}
      {ratingStats && ratingStats.total_reviews > 0 && (
        <div className="p-6 border-b border-gray-200">
          <div className="grid md:grid-cols-2 gap-8">
            {/* Overall Rating */}
            <div className="text-center">
              <div className="text-4xl font-bold text-gray-900 mb-2">
                {ratingStats.average_overall.toFixed(1)}
              </div>
              {renderStars(ratingStats.average_overall)}
              <div className="text-sm text-gray-600 mt-2">
                Based on {ratingStats.total_reviews} reviews
              </div>
            </div>

            {/* Rating Distribution */}
            <div className="space-y-2">
              {[5, 4, 3, 2, 1].map((rating) => (
                <div key={rating}>
                  {renderRatingBar(
                    rating,
                    ratingStats.rating_distribution[rating] || 0,
                    ratingStats.total_reviews
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Category Ratings */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mt-6 pt-6 border-t border-gray-200">
            {[
              { key: 'average_teaching', label: 'Teaching', icon: '👨‍🏫' },
              { key: 'average_infrastructure', label: 'Infrastructure', icon: '🏢' },
              { key: 'average_placements', label: 'Placements', icon: '📊' },
              { key: 'average_hostel', label: 'Hostel', icon: '🏠' },
              { key: 'average_student_life', label: 'Student Life', icon: '🎉' }
            ].map((category) => (
              <div key={category.key} className="text-center">
                <div className="text-2xl mb-1">{category.icon}</div>
                <div className="text-sm font-medium text-gray-900">
                  {ratingStats[category.key] > 0 ? ratingStats[category.key].toFixed(1) : 'N/A'}
                </div>
                <div className="text-xs text-gray-600">{category.label}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Reviews List */}
      <div className="p-6">
        {reviews.length === 0 ? (
          <div className="text-center py-8">
            <ChartBar className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h4 className="text-lg font-medium text-gray-900 mb-2">No Reviews Yet</h4>
            <p className="text-gray-600 mb-4">
              Be the first to share your experience about this college.
            </p>
            {isAuthenticated && (
              <button
                onClick={() => setShowReviewForm(true)}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md"
              >
                Write First Review
              </button>
            )}
          </div>
        ) : (
          <div className="space-y-6">
            {reviews.map((review) => (
              <ReviewCard key={review.id} review={review} />
            ))}

            {/* Pagination */}
            {pagination.pages > 1 && (
              <div className="flex justify-center items-center space-x-2 pt-6">
                <button
                  onClick={() => handlePageChange(pagination.page - 1)}
                  disabled={!pagination.has_prev}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Previous
                </button>

                {Array.from({ length: Math.min(5, pagination.pages) }, (_, i) => {
                  const pageNum = Math.max(1, pagination.page - 2) + i
                  if (pageNum > pagination.pages) return null
                  
                  return (
                    <button
                      key={pageNum}
                      onClick={() => handlePageChange(pageNum)}
                      className={`px-3 py-2 border rounded-md text-sm font-medium ${
                        pageNum === pagination.page
                          ? 'border-blue-500 bg-blue-500 text-white'
                          : 'border-gray-300 text-gray-700 bg-white hover:bg-gray-50'
                      }`}
                    >
                      {pageNum}
                    </button>
                  )
                })}

                <button
                  onClick={() => handlePageChange(pagination.page + 1)}
                  disabled={!pagination.has_next}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Next
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Review Form Modal */}
      {showReviewForm && (
        <ReviewForm
          collegeId={college.id}
          collegeName={college.name}
          onClose={() => setShowReviewForm(false)}
          onReviewSubmitted={handleReviewSubmitted}
        />
      )}
    </div>
  )
}

export default ReviewSection