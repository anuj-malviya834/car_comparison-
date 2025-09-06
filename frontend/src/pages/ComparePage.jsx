import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, Download, BookmarkSimple, Trash } from 'phosphor-react'
import { toast } from 'sonner'
import { compareAPI } from '../services/api'
import useCompareStore from '../store_context/compareStore'
import useAuthStore from '../store_context/authStore'

function ComparePage() {
  const navigate = useNavigate()
  const { selectedColleges, setComparisonData, comparisonData, clearComparison } = useCompareStore()
  const { isAuthenticated } = useAuthStore()
  const [isLoading, setIsLoading] = useState(false)
  const [activeSection, setActiveSection] = useState('basic_info')
  const [showSaveModal, setShowSaveModal] = useState(false)
  const [comparisonName, setComparisonName] = useState('')

  useEffect(() => {
    if (selectedColleges.length < 2) {
      navigate('/colleges')
      toast.error('Please select at least 2 colleges to compare')
      return
    }

    fetchComparisonData()
  }, [selectedColleges, navigate])

  const fetchComparisonData = async () => {
    setIsLoading(true)
    try {
      const collegeIds = selectedColleges.map(c => c.id)
      const response = await compareAPI.compareColleges(collegeIds)
      
      if (response.success) {
        setComparisonData(response.comparison)
      }
    } catch (error) {
      console.error('Error fetching comparison data:', error)
      toast.error('Failed to load comparison data')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSaveComparison = async () => {
    if (!isAuthenticated) {
      toast.error('Please login to save comparisons')
      return
    }

    if (!comparisonName.trim()) {
      toast.error('Please enter a name for the comparison')
      return
    }

    try {
      const collegeIds = selectedColleges.map(c => c.id)
      const response = await compareAPI.saveComparison(collegeIds, comparisonName.trim())
      
      if (response.success) {
        toast.success('Comparison saved successfully!')
        setShowSaveModal(false)
        setComparisonName('')
      }
    } catch (error) {
      console.error('Error saving comparison:', error)
    }
  }

  const formatCurrency = (amount) => {
    if (!amount || amount === 'N/A') return 'N/A'
    return amount
  }

  const sections = [
    { id: 'basic_info', label: 'Basic Info', icon: '🏫' },
    { id: 'fees', label: 'Fees', icon: '💰' },
    { id: 'placements', label: 'Placements', icon: '📊' },
    { id: 'academics', label: 'Academics', icon: '📚' },
    { id: 'facilities', label: 'Facilities', icon: '🏢' }
  ]

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading comparison data...</p>
        </div>
      </div>
    )
  }

  if (!comparisonData) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">No Comparison Data</h1>
          <p className="text-gray-600 mb-4">Unable to load comparison data.</p>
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

  const currentSection = comparisonData.comparison_table[activeSection] || []

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Link
                to="/colleges"
                className="flex items-center text-gray-600 hover:text-gray-900"
              >
                <ArrowLeft className="h-5 w-5 mr-2" />
                Back to Colleges
              </Link>
              <h1 className="text-2xl font-bold text-gray-900">
                College Comparison ({selectedColleges.length} colleges)
              </h1>
            </div>

            <div className="flex items-center space-x-3">
              {isAuthenticated && (
                <button
                  onClick={() => setShowSaveModal(true)}
                  className="flex items-center px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-md text-sm font-medium"
                >
                  <BookmarkSimple className="h-4 w-4 mr-2" />
                  Save Comparison
                </button>
              )}
              
              <button
                onClick={() => window.print()}
                className="flex items-center px-4 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-md text-sm font-medium"
              >
                <Download className="h-4 w-4 mr-2" />
                Export PDF
              </button>
              
              <button
                onClick={() => {
                  clearComparison()
                  navigate('/colleges')
                }}
                className="flex items-center px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-md text-sm font-medium"
              >
                <Trash className="h-4 w-4 mr-2" />
                Clear All
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* College Headers */}
        <div className="bg-white rounded-lg shadow-md mb-6 overflow-hidden">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 p-6">
            {comparisonData.colleges.map((college, index) => (
              <div key={college.id} className="text-center">
                <div className="h-32 bg-gradient-to-r from-blue-500 to-blue-600 rounded-lg mb-3 flex items-center justify-center">
                  {college.image_url ? (
                    <img
                      src={college.image_url}
                      alt={college.name}
                      className="w-full h-full object-cover rounded-lg"
                    />
                  ) : (
                    <span className="text-white text-4xl">🏫</span>
                  )}
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">{college.name}</h3>
                <p className="text-sm text-gray-600">{college.location_city}, {college.location_state}</p>
                <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium mt-2 ${
                  college.college_type === 'government' 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-blue-100 text-blue-800'
                }`}>
                  {college.college_type?.charAt(0).toUpperCase() + college.college_type?.slice(1)}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Section Navigation */}
        <div className="bg-white rounded-lg shadow-md mb-6">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6">
              {sections.map((section) => (
                <button
                  key={section.id}
                  onClick={() => setActiveSection(section.id)}
                  className={`py-4 px-1 border-b-2 font-medium text-sm flex items-center ${
                    activeSection === section.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <span className="mr-2">{section.icon}</span>
                  {section.label}
                </button>
              ))}
            </nav>
          </div>

          {/* Comparison Table */}
          <div className="p-6">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr>
                    <th className="text-left py-3 px-4 font-medium text-gray-900 bg-gray-50 rounded-l-lg">
                      Parameter
                    </th>
                    {comparisonData.colleges.map((college, index) => (
                      <th
                        key={college.id}
                        className={`text-center py-3 px-4 font-medium text-gray-900 bg-gray-50 ${
                          index === comparisonData.colleges.length - 1 ? 'rounded-r-lg' : ''
                        }`}
                      >
                        {college.name}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {currentSection.map((row, rowIndex) => (
                    <tr
                      key={rowIndex}
                      className={`border-b border-gray-200 ${
                        row.highlight ? 'bg-blue-50' : 'hover:bg-gray-50'
                      }`}
                    >
                      <td className="py-3 px-4 font-medium text-gray-900">
                        {row.parameter}
                      </td>
                      {row.values.map((value, valueIndex) => (
                        <td
                          key={valueIndex}
                          className={`py-3 px-4 text-center ${
                            row.highlight ? 'font-semibold text-blue-900' : 'text-gray-700'
                          }`}
                        >
                          {value}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      {/* Save Comparison Modal */}
      {showSaveModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Save Comparison</h3>
            <input
              type="text"
              placeholder="Enter comparison name..."
              value={comparisonName}
              onChange={(e) => setComparisonName(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 mb-4"
            />
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => setShowSaveModal(false)}
                className="px-4 py-2 text-gray-700 border border-gray-300 rounded-md hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={handleSaveComparison}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md"
              >
                Save
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default ComparePage