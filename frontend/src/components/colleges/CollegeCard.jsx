import { Link } from 'react-router-dom'
import { MapPin, Star, CurrencyDollar, GraduationCap, Heart, ChartBar, Check } from 'phosphor-react'
import { toast } from 'sonner'
import useCompareStore from '../../store_context/compareStore'

function CollegeCard({ college }) {
  const { addToCompare, removeFromCompare, isCollegeSelected } = useCompareStore()
  
  const formatCurrency = (amount) => {
    if (!amount) return 'N/A'
    return `₹${(amount / 100000).toFixed(1)}L`
  }

  const formatRating = (rating) => {
    if (!rating) return 'N/A'
    return rating.toFixed(1)
  }

  const handleCompareClick = () => {
    if (isCollegeSelected(college.id)) {
      removeFromCompare(college.id)
      toast.success('College removed from comparison')
    } else {
      const result = addToCompare(college)
      if (result.success) {
        toast.success(result.message)
      } else {
        toast.error(result.message)
      }
    }
  }

  const isSelected = isCollegeSelected(college.id)

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 overflow-hidden">
      {/* College Image */}
      <div className="relative h-48 bg-gradient-to-r from-blue-500 to-blue-600">
        {college.image_url ? (
          <img
            src={college.image_url}
            alt={college.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center">
            <GraduationCap className="h-16 w-16 text-white opacity-50" />
          </div>
        )}
        
        {/* Favorite Button */}
        <button className="absolute top-3 right-3 p-2 bg-white rounded-full shadow-md hover:bg-gray-50 transition-colors">
          <Heart className="h-5 w-5 text-gray-400 hover:text-red-500" />
        </button>
        
        {/* College Type Badge */}
        <div className="absolute top-3 left-3">
          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
            college.college_type === 'government' 
              ? 'bg-green-100 text-green-800' 
              : college.college_type === 'private'
              ? 'bg-blue-100 text-blue-800'
              : 'bg-purple-100 text-purple-800'
          }`}>
            {college.college_type?.charAt(0).toUpperCase() + college.college_type?.slice(1)}
          </span>
        </div>
      </div>

      {/* College Info */}
      <div className="p-6">
        {/* Header */}
        <div className="mb-3">
          <h3 className="text-lg font-semibold text-gray-900 mb-1 line-clamp-2">
            {college.name}
          </h3>
          <div className="flex items-center text-sm text-gray-600">
            <MapPin className="h-4 w-4 mr-1" />
            <span>{college.location_city}, {college.location_state}</span>
          </div>
        </div>

        {/* Rating */}
        {college.average_rating > 0 && (
          <div className="flex items-center mb-3">
            <Star className="h-4 w-4 text-yellow-400 mr-1" />
            <span className="text-sm font-medium text-gray-900">
              {formatRating(college.average_rating)}
            </span>
            <span className="text-sm text-gray-500 ml-1">
              ({college.reviews?.length || 0} reviews)
            </span>
          </div>
        )}

        {/* Key Stats */}
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div>
            <div className="text-xs text-gray-500 uppercase tracking-wide">Total Fee</div>
            <div className="text-sm font-semibold text-gray-900">
              {formatCurrency(college.total_fee)}
            </div>
          </div>
          <div>
            <div className="text-xs text-gray-500 uppercase tracking-wide">Avg Salary</div>
            <div className="text-sm font-semibold text-gray-900">
              {formatCurrency(college.average_salary)}
            </div>
          </div>
        </div>

        {/* Placement Percentage */}
        {college.placement_percentage && (
          <div className="mb-4">
            <div className="flex justify-between text-xs text-gray-500 mb-1">
              <span>Placement Rate</span>
              <span>{college.placement_percentage}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-green-500 h-2 rounded-full"
                style={{ width: `${college.placement_percentage}%` }}
              ></div>
            </div>
          </div>
        )}

        {/* Courses Preview */}
        {college.courses && college.courses.length > 0 && (
          <div className="mb-4">
            <div className="text-xs text-gray-500 uppercase tracking-wide mb-2">Courses</div>
            <div className="flex flex-wrap gap-1">
              {college.courses.slice(0, 3).map((course, index) => (
                <span
                  key={index}
                  className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded"
                >
                  {course.course_name}
                </span>
              ))}
              {college.courses.length > 3 && (
                <span className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
                  +{college.courses.length - 3} more
                </span>
              )}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex space-x-2">
          <Link
            to={`/colleges/${college.id}`}
            className="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-center py-2 px-4 rounded-md text-sm font-medium transition-colors"
          >
            View Details
          </Link>
          <button 
            onClick={handleCompareClick}
            className={`py-2 px-4 rounded-md text-sm font-medium transition-colors flex items-center ${
              isSelected
                ? 'bg-green-100 hover:bg-green-200 text-green-700'
                : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
            }`}
          >
            {isSelected ? (
              <>
                <Check className="h-4 w-4 mr-1" />
                Added
              </>
            ) : (
              <>
                <ChartBar className="h-4 w-4 mr-1" />
                Compare
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

export default CollegeCard