import { Link } from 'react-router-dom'
import { X, ChartBar, Eye } from 'phosphor-react'
import useCompareStore from '../../store_context/compareStore'

function CompareBar() {
  const { selectedColleges, removeFromCompare, clearComparison, canCompare } = useCompareStore()

  if (selectedColleges.length === 0) {
    return null
  }

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 shadow-lg z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <ChartBar className="h-5 w-5 text-blue-600" />
              <span className="font-medium text-gray-900">
                Compare Colleges ({selectedColleges.length}/4)
              </span>
            </div>
            
            <div className="flex items-center space-x-2">
              {selectedColleges.map((college) => (
                <div
                  key={college.id}
                  className="flex items-center bg-blue-50 text-blue-800 px-3 py-1 rounded-full text-sm"
                >
                  <span className="truncate max-w-32">{college.name}</span>
                  <button
                    onClick={() => removeFromCompare(college.id)}
                    className="ml-2 hover:text-blue-600"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <button
              onClick={clearComparison}
              className="text-gray-500 hover:text-gray-700 text-sm"
            >
              Clear All
            </button>
            
            {canCompare() && (
              <Link
                to="/compare"
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium flex items-center"
              >
                <Eye className="h-4 w-4 mr-2" />
                Compare Now
              </Link>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default CompareBar