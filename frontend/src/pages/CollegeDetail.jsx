import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { 
  MapPin, Star, CurrencyDollar, GraduationCap, Users, 
  Trophy, CheckCircle, Globe, Phone, Envelope, Calendar,
  Heart, ChartBar, ArrowLeft
} from 'phosphor-react'
import { toast } from 'sonner'
import { collegeAPI } from '../services/api'
import ReviewSection from '../components/reviews/ReviewSection'

function CollegeDetail() {
  const { id } = useParams()
  const [college, setCollege] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    const fetchCollege = async () => {
      try {
        const response = await collegeAPI.getCollege(id)
        if (response.success) {
          setCollege(response.college)
        }
      } catch (error) {
        console.error('Error fetching college:', error)
        toast.error('Failed to load college details')
      } finally {
        setIsLoading(false)
      }
    }

    if (id) {
      fetchCollege()
    }
  }, [id])

  const formatCurrency = (amount) => {
    if (!amount) return 'N/A'
    return `₹${(amount / 100000).toFixed(1)}L`
  }

  const formatRating = (rating) => {
    if (!rating) return 'N/A'
    return rating.toFixed(1)
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading college details...</p>
        </div>
      </div>
    )
  }

  if (!college) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">College Not Found</h1>
          <p className="text-gray-600 mb-4">The college you're looking for doesn't exist.</p>
          <Link
            to="/colleges"
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md"
          >
            Back to Colleges
          </Link>
        </div>
      </div>
    )
  }

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'courses', label: 'Courses' },
    { id: 'admissions', label: 'Admissions' },
    { id: 'placements', label: 'Placements' },
    { id: 'facilities', label: 'Facilities' },
    { id: 'reviews', label: 'Reviews' }
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hero Section */}
      <div className="relative h-64 md:h-80 bg-gradient-to-r from-blue-600 to-blue-800">
        {college.image_url && (
          <img
            src={college.image_url}
            alt={college.name}
            className="w-full h-full object-cover"
          />
        )}
        <div className="absolute inset-0 bg-black bg-opacity-40"></div>
        
        <div className="absolute inset-0 flex items-end">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-8 w-full">
            <Link
              to="/colleges"
              className="inline-flex items-center text-white hover:text-gray-200 mb-4"
            >
              <ArrowLeft className="h-4 w-4 mr-1" />
              Back to Colleges
            </Link>
            
            <div className="flex flex-col md:flex-row md:items-end md:justify-between">
              <div className="text-white">
                <h1 className="text-3xl md:text-4xl font-bold mb-2">{college.name}</h1>
                <div className="flex items-center text-lg">
                  <MapPin className="h-5 w-5 mr-2" />
                  <span>{college.location_city}, {college.location_state}</span>
                </div>
              </div>
              
              <div className="flex items-center space-x-4 mt-4 md:mt-0">
                <button className="bg-white bg-opacity-20 hover:bg-opacity-30 text-white px-4 py-2 rounded-md flex items-center">
                  <Heart className="h-4 w-4 mr-2" />
                  Save
                </button>
                <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md flex items-center">
                  <ChartBar className="h-4 w-4 mr-2" />
                  Compare
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Quick Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow-md p-4 text-center">
            <div className="text-2xl font-bold text-blue-600">{formatCurrency(college.total_fee)}</div>
            <div className="text-sm text-gray-600">Total Fee</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-4 text-center">
            <div className="text-2xl font-bold text-green-600">{college.placement_percentage}%</div>
            <div className="text-sm text-gray-600">Placement Rate</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-4 text-center">
            <div className="text-2xl font-bold text-purple-600">{formatCurrency(college.average_salary)}</div>
            <div className="text-sm text-gray-600">Avg Salary</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-4 text-center">
            <div className="text-2xl font-bold text-yellow-600">
              {college.average_rating ? formatRating(college.average_rating) : 'N/A'}
            </div>
            <div className="text-sm text-gray-600">Rating</div>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`py-4 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </nav>
          </div>

          <div className="p-6">
            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="space-y-6">
                {/* Basic Info */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">About</h3>
                  <p className="text-gray-600 leading-relaxed">
                    {college.description || 'No description available.'}
                  </p>
                </div>

                {/* College Details */}
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">College Information</h4>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Type:</span>
                        <span className="font-medium capitalize">{college.college_type}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Established:</span>
                        <span className="font-medium">{college.established_year || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">NIRF Ranking:</span>
                        <span className="font-medium">{college.nirf_ranking || 'Not Ranked'}</span>
                      </div>
                    </div>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Contact Information</h4>
                    <div className="space-y-2 text-sm">
                      {college.website && (
                        <div className="flex items-center">
                          <Globe className="h-4 w-4 text-gray-400 mr-2" />
                          <a
                            href={college.website}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-blue-600 hover:text-blue-800"
                          >
                            Visit Website
                          </a>
                        </div>
                      )}
                      {college.phone && (
                        <div className="flex items-center">
                          <Phone className="h-4 w-4 text-gray-400 mr-2" />
                          <span>{college.phone}</span>
                        </div>
                      )}
                      {college.email && (
                        <div className="flex items-center">
                          <Envelope className="h-4 w-4 text-gray-400 mr-2" />
                          <span>{college.email}</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                {/* Accreditations */}
                {college.accreditations && college.accreditations.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Accreditations</h4>
                    <div className="flex flex-wrap gap-2">
                      {college.accreditations.map((accreditation, index) => (
                        <span
                          key={index}
                          className="inline-flex items-center px-3 py-1 bg-green-100 text-green-800 text-sm rounded-full"
                        >
                          <CheckCircle className="h-4 w-4 mr-1" />
                          {accreditation}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Courses Tab */}
            {activeTab === 'courses' && (
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Available Courses</h3>
                {college.courses && college.courses.length > 0 ? (
                  <div className="grid gap-4">
                    {college.courses.map((course, index) => (
                      <div key={index} className="border border-gray-200 rounded-lg p-4">
                        <div className="flex justify-between items-start mb-2">
                          <h4 className="font-medium text-gray-900">
                            {course.course_name}
                            {course.specialization && ` - ${course.specialization}`}
                          </h4>
                          <span className="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded">
                            {course.degree_type}
                          </span>
                        </div>
                        <div className="grid md:grid-cols-3 gap-4 text-sm text-gray-600">
                          <div>
                            <span className="font-medium">Duration:</span> {course.duration || 'N/A'}
                          </div>
                          <div>
                            <span className="font-medium">Fee:</span> {formatCurrency(course.course_fee)}
                          </div>
                          <div>
                            <span className="font-medium">Eligibility:</span> {course.eligibility || 'N/A'}
                          </div>
                        </div>
                        {course.entrance_exams && course.entrance_exams.length > 0 && (
                          <div className="mt-2">
                            <span className="text-sm font-medium text-gray-700">Entrance Exams:</span>
                            <div className="flex flex-wrap gap-1 mt-1">
                              {course.entrance_exams.map((exam, examIndex) => (
                                <span
                                  key={examIndex}
                                  className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded"
                                >
                                  {exam}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-600">No course information available.</p>
                )}
              </div>
            )}

            {/* Placements Tab */}
            {activeTab === 'placements' && (
              <div className="space-y-6">
                <h3 className="text-lg font-semibold text-gray-900">Placement Statistics</h3>
                
                <div className="grid md:grid-cols-3 gap-6">
                  <div className="bg-gray-50 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-green-600 mb-1">
                      {college.placement_percentage}%
                    </div>
                    <div className="text-sm text-gray-600">Placement Rate</div>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-blue-600 mb-1">
                      {formatCurrency(college.average_salary)}
                    </div>
                    <div className="text-sm text-gray-600">Average Package</div>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-purple-600 mb-1">
                      {formatCurrency(college.highest_salary)}
                    </div>
                    <div className="text-sm text-gray-600">Highest Package</div>
                  </div>
                </div>

                {college.top_recruiters && college.top_recruiters.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Top Recruiters</h4>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                      {college.top_recruiters.map((recruiter, index) => (
                        <div
                          key={index}
                          className="bg-white border border-gray-200 rounded-lg p-3 text-center text-sm font-medium text-gray-700"
                        >
                          {recruiter}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Facilities Tab */}
            {activeTab === 'facilities' && (
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Campus Facilities</h3>
                {college.facilities && college.facilities.length > 0 ? (
                  <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                    {college.facilities.map((facility, index) => (
                      <div
                        key={index}
                        className="flex items-center p-3 bg-gray-50 rounded-lg"
                      >
                        <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                        <span className="text-sm font-medium text-gray-700">{facility}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-600">No facility information available.</p>
                )}
              </div>
            )}

            {/* Admissions Tab */}
            {activeTab === 'admissions' && (
              <div className="space-y-6">
                <h3 className="text-lg font-semibold text-gray-900">Admission Information</h3>
                
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Fee Structure</h4>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Tuition Fee:</span>
                        <span className="font-medium">{formatCurrency(college.tuition_fee)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Hostel Fee:</span>
                        <span className="font-medium">{formatCurrency(college.hostel_fee)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Other Fees:</span>
                        <span className="font-medium">{formatCurrency(college.other_fees)}</span>
                      </div>
                      <div className="flex justify-between border-t pt-2">
                        <span className="text-gray-900 font-medium">Total Fee:</span>
                        <span className="font-bold text-blue-600">{formatCurrency(college.total_fee)}</span>
                      </div>
                    </div>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Important Dates</h4>
                    <div className="space-y-2 text-sm text-gray-600">
                      <p>Application deadlines and important dates will be updated soon.</p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Reviews Tab */}
            {activeTab === 'reviews' && (
              <ReviewSection college={college} />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default CollegeDetail