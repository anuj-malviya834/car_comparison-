import { useState, useEffect, useCallback } from 'react'
import { toast } from 'sonner'
import { Spinner, SortAscending, GridFour, List } from 'phosphor-react'
import { collegeAPI } from '../services/api'
import CollegeCard from '../components/colleges/CollegeCard'
import SearchFilters from '../components/colleges/SearchFilters'

function CollegeList() {
  const [colleges, setColleges] = useState([])
  const [filterOptions, setFilterOptions] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 12,
    total: 0,
    pages: 0,
    has_next: false,
    has_prev: false
  })
  const [filters, setFilters] = useState({})
  const [sortBy, setSortBy] = useState('')
  const [viewMode, setViewMode] = useState('grid') // 'grid' or 'list'

  // Fetch filter options on component mount
  useEffect(() => {
    const fetchFilterOptions = async () => {
      try {
        const response = await collegeAPI.getFilterOptions()
        if (response.success) {
          setFilterOptions(response.filters)
        }
      } catch (error) {
        console.error('Error fetching filter options:', error)
      }
    }

    fetchFilterOptions()
  }, [])

  // Fetch colleges when filters or pagination changes
  const fetchColleges = useCallback(async () => {
    setIsLoading(true)
    try {
      const params = {
        page: pagination.page,
        per_page: pagination.per_page,
        ...filters
      }

      if (sortBy) {
        params.sort = sortBy
      }

      const response = await collegeAPI.getColleges(params)
      
      if (response.success) {
        setColleges(response.colleges)
        setPagination(response.pagination)
      }
    } catch (error) {
      console.error('Error fetching colleges:', error)
      toast.error('Failed to load colleges')
    } finally {
      setIsLoading(false)
    }
  }, [filters, pagination.page, pagination.per_page, sortBy])

  useEffect(() => {
    fetchColleges()
  }, [fetchColleges])

  const handleFiltersChange = useCallback((newFilters) => {
    setFilters(newFilters)
    setPagination(prev => ({ ...prev, page: 1 })) // Reset to first page
  }, [])

  const handlePageChange = (newPage) => {
    setPagination(prev => ({ ...prev, page: newPage }))
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const handleSortChange = (newSort) => {
    setSortBy(newSort)
    setPagination(prev => ({ ...prev, page: 1 }))
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Browse Colleges
          </h1>
          <p className="text-gray-600">
            Discover and compare colleges to find your perfect match
          </p>
        </div>

        {/* Search and Filters */}
        <SearchFilters
          onFiltersChange={handleFiltersChange}
          filterOptions={filterOptions}
          isLoading={isLoading}
        />

        {/* Results Header */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 space-y-4 sm:space-y-0">
          <div className="text-sm text-gray-600">
            {isLoading ? (
              'Loading colleges...'
            ) : (
              `Showing ${colleges.length} of ${pagination.total} colleges`
            )}
          </div>

          <div className="flex items-center space-x-4">
            {/* Sort Options */}
            <select
              value={sortBy}
              onChange={(e) => handleSortChange(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Default Sort</option>
              <option value="name">Name A-Z</option>
              <option value="-name">Name Z-A</option>
              <option value="total_fee">Fee: Low to High</option>
              <option value="-total_fee">Fee: High to Low</option>
              <option value="-average_rating">Rating: High to Low</option>
              <option value="-placement_percentage">Placement: High to Low</option>
            </select>

            {/* View Mode Toggle */}
            <div className="flex border border-gray-300 rounded-md">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-2 ${
                  viewMode === 'grid'
                    ? 'bg-blue-500 text-white'
                    : 'bg-white text-gray-600 hover:bg-gray-50'
                }`}
              >
                <GridFour className="h-4 w-4" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-2 ${
                  viewMode === 'list'
                    ? 'bg-blue-500 text-white'
                    : 'bg-white text-gray-600 hover:bg-gray-50'
                }`}
              >
                <List className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex justify-center items-center py-12">
            <Spinner className="h-8 w-8 text-blue-500 animate-spin" />
            <span className="ml-2 text-gray-600">Loading colleges...</span>
          </div>
        )}

        {/* No Results */}
        {!isLoading && colleges.length === 0 && (
          <div className="text-center py-12">
            <div className="text-gray-500 mb-4">
              <GridFour className="h-16 w-16 mx-auto mb-4 opacity-50" />
              <h3 className="text-lg font-medium">No colleges found</h3>
              <p className="text-sm">Try adjusting your search filters</p>
            </div>
          </div>
        )}

        {/* College Grid/List */}
        {!isLoading && colleges.length > 0 && (
          <div className={
            viewMode === 'grid'
              ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8'
              : 'space-y-4 mb-8'
          }>
            {colleges.map((college) => (
              <CollegeCard
                key={college.id}
                college={college}
                viewMode={viewMode}
              />
            ))}
          </div>
        )}

        {/* Pagination */}
        {!isLoading && pagination.pages > 1 && (
          <div className="flex justify-center items-center space-x-2">
            <button
              onClick={() => handlePageChange(pagination.page - 1)}
              disabled={!pagination.has_prev}
              className="px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Previous
            </button>

            {/* Page Numbers */}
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
    </div>
  )
}

export default CollegeList