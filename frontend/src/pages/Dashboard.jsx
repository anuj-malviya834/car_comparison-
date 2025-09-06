import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { User, Heart, ChartBar, Settings } from 'phosphor-react'
import useAuthStore from '../store_context/authStore'

function Dashboard() {
  const { user, isAdmin } = useAuthStore()
  const [stats, setStats] = useState({
    favoriteColleges: 0,
    comparisons: 0,
    reviews: 0
  })

  useEffect(() => {
    // TODO: Fetch user stats from API
    // For now, using mock data
    setStats({
      favoriteColleges: 5,
      comparisons: 3,
      reviews: 2
    })
  }, [])

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <div className="flex items-center space-x-4">
            <div className="bg-blue-100 p-3 rounded-full">
              <User className="h-8 w-8 text-blue-600" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Welcome back, {user?.name}!
              </h1>
              <p className="text-gray-600">
                {isAdmin() ? 'Admin Dashboard' : 'Student Dashboard'}
              </p>
            </div>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Favorite Colleges</p>
                <p className="text-2xl font-bold text-gray-900">{stats.favoriteColleges}</p>
              </div>
              <Heart className="h-8 w-8 text-red-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Comparisons</p>
                <p className="text-2xl font-bold text-gray-900">{stats.comparisons}</p>
              </div>
              <ChartBar className="h-8 w-8 text-blue-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Reviews Written</p>
                <p className="text-2xl font-bold text-gray-900">{stats.reviews}</p>
              </div>
              <Settings className="h-8 w-8 text-green-500" />
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
            <div className="space-y-3">
              <Link
                to="/colleges"
                className="block w-full text-left px-4 py-3 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors"
              >
                <div className="font-medium text-blue-900">Browse Colleges</div>
                <div className="text-sm text-blue-600">Explore and discover new colleges</div>
              </Link>
              
              <Link
                to="/compare"
                className="block w-full text-left px-4 py-3 bg-green-50 hover:bg-green-100 rounded-lg transition-colors"
              >
                <div className="font-medium text-green-900">Compare Colleges</div>
                <div className="text-sm text-green-600">Side-by-side college comparison</div>
              </Link>
              
              <Link
                to="/profile"
                className="block w-full text-left px-4 py-3 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors"
              >
                <div className="font-medium text-purple-900">Update Profile</div>
                <div className="text-sm text-purple-600">Manage your preferences</div>
              </Link>
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h2>
            <div className="space-y-3">
              <div className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg">
                <Heart className="h-5 w-5 text-red-500" />
                <div className="flex-1">
                  <div className="text-sm font-medium text-gray-900">
                    Added IIT Delhi to favorites
                  </div>
                  <div className="text-xs text-gray-500">2 hours ago</div>
                </div>
              </div>
              
              <div className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg">
                <ChartBar className="h-5 w-5 text-blue-500" />
                <div className="flex-1">
                  <div className="text-sm font-medium text-gray-900">
                    Compared 3 engineering colleges
                  </div>
                  <div className="text-xs text-gray-500">1 day ago</div>
                </div>
              </div>
              
              <div className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg">
                <Settings className="h-5 w-5 text-green-500" />
                <div className="flex-1">
                  <div className="text-sm font-medium text-gray-900">
                    Updated profile preferences
                  </div>
                  <div className="text-xs text-gray-500">3 days ago</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Admin Section */}
        {isAdmin() && (
          <div className="mt-8 bg-white rounded-lg shadow-md p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Admin Actions</h2>
            <div className="grid md:grid-cols-3 gap-4">
              <Link
                to="/admin/colleges"
                className="block text-center px-4 py-6 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors"
              >
                <div className="font-medium text-blue-900">Manage Colleges</div>
                <div className="text-sm text-blue-600 mt-1">Add, edit, or remove colleges</div>
              </Link>
              
              <Link
                to="/admin/reviews"
                className="block text-center px-4 py-6 bg-yellow-50 hover:bg-yellow-100 rounded-lg transition-colors"
              >
                <div className="font-medium text-yellow-900">Moderate Reviews</div>
                <div className="text-sm text-yellow-600 mt-1">Approve or reject reviews</div>
              </Link>
              
              <Link
                to="/admin/users"
                className="block text-center px-4 py-6 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors"
              >
                <div className="font-medium text-purple-900">Manage Users</div>
                <div className="text-sm text-purple-600 mt-1">View and manage user accounts</div>
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Dashboard