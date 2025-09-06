import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { 
  User, Heart, ChartBar, Gear, GraduationCap, 
  Star, Clock, MapPin, TrendUp, Eye 
} from 'phosphor-react'
import { toast } from 'sonner'
import useAuthStore from '../store_context/authStore'
import { getUserStatsAPI, getRecommendationsAPI } from '../services/api'

function Dashboard() {
  const { user, isAdmin } = useAuthStore()
  const [stats, setStats] = useState({
    favoriteColleges: 0,
    comparisons: 0,
    reviews: 0
  })
  const [platformStats, setPlatformStats] = useState({
    totalColleges: 0,
    totalReviews: 0
  })
  const [recentActivities, setRecentActivities] = useState([])
  const [favoriteColleges, setFavoriteColleges] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      
      // Fetch user statistics
      const statsResponse = await getUserStatsAPI()
      if (statsResponse.success) {
        setStats(statsResponse.user_stats)
        setPlatformStats(statsResponse.platform_stats)
        setRecentActivities(statsResponse.recent_activities || [])
        setFavoriteColleges(statsResponse.favorite_colleges || [])
      }
      
      // Fetch recommendations
      try {
        const recommendationsResponse = await getRecommendationsAPI()
        if (recommendationsResponse.success) {
          setRecommendations(recommendationsResponse.recommendations || [])
        }
      } catch (error) {
        console.log('Recommendations not available:', error)
      }
      
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
      toast.error('Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  const getActivityIcon = (type) => {
    switch (type) {
      case 'favorite':
        return <Heart className="h-5 w-5 text-red-500" />
      case 'review':
        return <Star className="h-5 w-5 text-yellow-500" />
      case 'comparison':
        return <ChartBar className="h-5 w-5 text-blue-500" />
      default:
        return <Clock className="h-5 w-5 text-gray-500" />
    }
  }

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
        <div className="grid md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Favorite Colleges</p>
                <p className="text-2xl font-bold text-gray-900">
                  {loading ? '...' : stats.favoriteColleges || 0}
                </p>
              </div>
              <Heart className="h-8 w-8 text-red-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Comparisons Made</p>
                <p className="text-2xl font-bold text-gray-900">
                  {loading ? '...' : stats.comparisons_made || 0}
                </p>
              </div>
              <ChartBar className="h-8 w-8 text-blue-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Reviews Written</p>
                <p className="text-2xl font-bold text-gray-900">
                  {loading ? '...' : stats.reviews_written || 0}
                </p>
              </div>
              <Star className="h-8 w-8 text-yellow-500" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Colleges</p>
                <p className="text-2xl font-bold text-gray-900">
                  {loading ? '...' : platformStats.total_colleges || 0}
                </p>
              </div>
              <GraduationCap className="h-8 w-8 text-green-500" />
            </div>
          </div>
        </div>

        {/* Main Content Grid */}
        <div className="grid lg:grid-cols-3 gap-6 mb-8">
          {/* Quick Actions */}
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
              {loading ? (
                <div className="text-center py-4">
                  <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto"></div>
                </div>
              ) : recentActivities.length > 0 ? (
                recentActivities.slice(0, 5).map((activity, index) => (
                  <div key={index} className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg">
                    {getActivityIcon(activity.type)}
                    <div className="flex-1">
                      <div className="text-sm font-medium text-gray-900">
                        {activity.action}
                      </div>
                      <div className="text-xs text-gray-500">{activity.time_ago}</div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-4 text-gray-500">
                  <Clock className="h-8 w-8 mx-auto mb-2 text-gray-300" />
                  <p className="text-sm">No recent activity</p>
                  <p className="text-xs">Start exploring colleges to see your activity here</p>
                </div>
              )}
            </div>
          </div>

          {/* Recommendations */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Recommended for You</h2>
            <div className="space-y-3">
              {loading ? (
                <div className="text-center py-4">
                  <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto"></div>
                </div>
              ) : recommendations.length > 0 ? (
                recommendations.slice(0, 3).map((college, index) => (
                  <Link
                    key={index}
                    to={`/colleges/${college.id}`}
                    className="block p-3 bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="text-sm font-medium text-gray-900">{college.name}</div>
                        <div className="text-xs text-gray-500 flex items-center mt-1">
                          <MapPin className="h-3 w-3 mr-1" />
                          {college.location}
                        </div>
                        <div className="text-xs text-blue-600 mt-1">{college.reason}</div>
                      </div>
                      <div className="text-right">
                        {college.average_rating > 0 && (
                          <div className="flex items-center text-xs text-yellow-600">
                            <Star className="h-3 w-3 mr-1" />
                            {college.average_rating.toFixed(1)}
                          </div>
                        )}
                      </div>
                    </div>
                  </Link>
                ))
              ) : (
                <div className="text-center py-4 text-gray-500">
                  <GraduationCap className="h-8 w-8 mx-auto mb-2 text-gray-300" />
                  <p className="text-sm">No recommendations yet</p>
                  <p className="text-xs">Update your profile preferences to get personalized recommendations</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Favorite Colleges */}
        {favoriteColleges.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Your Favorite Colleges</h2>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {favoriteColleges.map((college, index) => (
                <Link
                  key={index}
                  to={`/colleges/${college.id}`}
                  className="block p-4 border border-gray-200 hover:border-blue-300 rounded-lg transition-colors"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="font-medium text-gray-900">{college.name}</div>
                      <div className="text-sm text-gray-500 flex items-center mt-1">
                        <MapPin className="h-4 w-4 mr-1" />
                        {college.location}
                      </div>
                      <div className="text-xs text-gray-400 mt-1 capitalize">{college.type}</div>
                    </div>
                    <div className="text-right">
                      <Heart className="h-5 w-5 text-red-500 mb-1" />
                      {college.average_rating > 0 && (
                        <div className="flex items-center text-xs text-yellow-600">
                          <Star className="h-3 w-3 mr-1" />
                          {college.average_rating.toFixed(1)}
                        </div>
                      )}
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}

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