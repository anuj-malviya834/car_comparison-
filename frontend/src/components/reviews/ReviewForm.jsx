import { useState } from 'react'
import { Star, X } from 'phosphor-react'
import { toast } from 'sonner'
import { reviewAPI } from '../../services/reviewAPI'

function ReviewForm({ collegeId, collegeName, onClose, onReviewSubmitted }) {
  const [formData, setFormData] = useState({
    overall_rating: 0,
    teaching_quality: 0,
    infrastructure: 0,
    placements: 0,
    hostel: 0,
    student_life: 0,
    title: '',
    comment: ''
  })
  const [isSubmitting, setIsSubmitting] = useState(false)

  const ratingCategories = [
    { key: 'overall_rating', label: 'Overall Rating', required: true },
    { key: 'teaching_quality', label: 'Teaching Quality' },
    { key: 'infrastructure', label: 'Infrastructure' },
    { key: 'placements', label: 'Placements' },
    { key: 'hostel', label: 'Hostel' },
    { key: 'student_life', label: 'Student Life' }
  ]

  const handleRatingChange = (category, rating) => {
    setFormData(prev => ({
      ...prev,
      [category]: rating
    }))
  }

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (formData.overall_rating === 0) {
      toast.error('Please provide an overall rating')
      return
    }

    setIsSubmitting(true)
    
    try {
      // Transform frontend data to backend expected structure
      const reviewData = {
        college_id: collegeId,
        title: formData.title,
        comment: formData.comment,
        ratings: {
          overall: formData.overall_rating || null,
          teaching_quality: formData.teaching_quality || null,
          infrastructure: formData.infrastructure || null,
          placements: formData.placements || null,
          hostel: formData.hostel || null,
          student_life: formData.student_life || null
        }
      }

      const response = await reviewAPI.createReview(reviewData)
      
      if (response.success) {
        toast.success(response.message)
        onReviewSubmitted()
        onClose()
      }
    } catch (error) {
      console.error('Error submitting review:', error)
    } finally {
      setIsSubmitting(false)
    }
  }

  const renderStarRating = (category, currentRating, required = false) => {
    return (
      <div className="flex items-center space-x-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            type="button"
            onClick={() => handleRatingChange(category, star)}
            className="focus:outline-none"
          >
            <Star
              className={`h-6 w-6 transition-colors ${
                star <= currentRating
                  ? 'text-yellow-400 fill-current'
                  : 'text-gray-300 hover:text-yellow-300'
              }`}
            />
          </button>
        ))}
        <span className="ml-2 text-sm text-gray-600">
          {currentRating > 0 ? `${currentRating}/5` : 'Not rated'}
        </span>
        {required && <span className="text-red-500 ml-1">*</span>}
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div>
            <h2 className="text-xl font-semibold text-gray-900">Write a Review</h2>
            <p className="text-sm text-gray-600">{collegeName}</p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6">
          {/* Rating Categories */}
          <div className="space-y-6 mb-6">
            {ratingCategories.map((category) => (
              <div key={category.key}>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  {category.label}
                  {category.required && <span className="text-red-500 ml-1">*</span>}
                </label>
                {renderStarRating(category.key, formData[category.key], category.required)}
              </div>
            ))}
          </div>

          {/* Title */}
          <div className="mb-4">
            <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
              Review Title (Optional)
            </label>
            <input
              type="text"
              id="title"
              name="title"
              value={formData.title}
              onChange={handleInputChange}
              placeholder="Summarize your experience..."
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
              maxLength={200}
            />
          </div>

          {/* Comment */}
          <div className="mb-6">
            <label htmlFor="comment" className="block text-sm font-medium text-gray-700 mb-2">
              Detailed Review (Optional)
            </label>
            <textarea
              id="comment"
              name="comment"
              value={formData.comment}
              onChange={handleInputChange}
              placeholder="Share your detailed experience about the college..."
              rows={4}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
              maxLength={1000}
            />
            <div className="text-xs text-gray-500 mt-1">
              {formData.comment.length}/1000 characters
            </div>
          </div>

          {/* Disclaimer */}
          <div className="bg-blue-50 border border-blue-200 rounded-md p-4 mb-6">
            <p className="text-sm text-blue-800">
              <strong>Note:</strong> Your review will be submitted for admin approval before being published. 
              Please ensure your review is honest, constructive, and follows community guidelines.
            </p>
          </div>

          {/* Actions */}
          <div className="flex justify-end space-x-3">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-700 border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-1 focus:ring-blue-500"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting || formData.overall_rating === 0}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSubmitting ? 'Submitting...' : 'Submit Review'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default ReviewForm