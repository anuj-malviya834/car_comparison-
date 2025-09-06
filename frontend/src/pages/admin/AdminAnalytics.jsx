import { useState, useEffect } from 'react'
import { 
  ChartBar, Users, GraduationCap, Star, TrendUp, 
  Calendar, Eye, Heart, ChatCircle
} from 'phosphor-react'
import { toast } from 'sonner'
import { getAnalyticsAPI } from '../../services/api'

function AdminAnalytics() {
  const [analytics, setAnalytics] = useState({
    overview: {
      totalUsers: 0,
      totalColleges: 0,
      totalReviews: 0,
      totalComparisons: 0
    },
    userGrowth: [],
    popularColleges: [],
    recentActivity: []
  })
  const [loading, setLoading] = useState(true)
  const [timeRange, setTimeRange] = useState('7d')

  useEffect(() => {
    fetchAnalytics()
  }, [timeRange])

  const fetchAnalytics = async () => {
    try {
      setLoading(true)
      const response = await getAnalyticsAPI(timeRange)
      setAnalytics(response)
    } catch (error) {
      toast.error('Failed to fetch analytics data')
      console.error('Error fetching analytics:', error)
      // Mock data for demo
      setAnalytics({
        overview: {
          totalUsers: 156,
          totalColleges: 45,
          totalReviews: 234,
          totalComparisons: 89
        },
        userGrowth: [
          { date: '2024-01-01', users: 10 },
          { date: '2024-01-02', users: 15 },
          { date: '2024-01-03', users: 22 },
          { date: '2024-01-04', users: 28 },
          { date: '2024-01-05', users: 35 },
          { date: '2024-01-06', users: 42 },
          { date: '2024-01-07', users: 50 }
        ],
        popularColleges: [
          { name: 'IIT Delhi', views: 1234, comparisons: 89 },
          { name: 'BITS Pilani', views: 987, comparisons: 67 },
          { name: 'NIT Trichy', views: 756, comparisons: 45 }
        ],
        recentActivity: [
          { type: 'user_registered', user: 'John Doe', time: '2 hours ago' },
          { type: 'review_submitted', user: 'Jane Smith', college: 'IIT Delhi', time: '3 hours ago' },
          { type: 'college_compared', user: 'Mike Johnson', time: '5 hours ago' }
        ]
      })
    } finally {
      setLoading(false)
    }
  }

  const StatCard = ({ title, value, icon: Icon, color, change }) => (
    <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
          {change && (
            <div className="flex items-center mt-2">
              <TrendUp className="h-4 w-4 text-green-500 mr-1" />
              <span className="text-sm text-green-600">+{change}% from last week</span>
            </div>
          )}
        </div>
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="h-8 w-8 text-white" />
        </div>
      </div>
    </div>
  )

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Analytics Dashboard</h1>
            <p className="text-gray-600 mt-1">Monitor platform performance and user engagement</p>
          </div>
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="7d">Last 7 days</option>
            <option value="30d">Last 30 days</option>
            <option value="90d">Last 90 days</option>
            <option value="1y">Last year</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      ) : (
        <>
          {/* Overview Stats */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <StatCard
              title="Total Users"
              value={analytics.overview.totalUsers}
              icon={Users}
              color="bg-blue-500"
              change={12}
            />
            <StatCard
              title="Total Colleges"
              value={analytics.overview.totalColleges}
              icon={GraduationCap}
              color="bg-green-500"
              change={8}
            />
            <StatCard
              title="Total Reviews"
              value={analytics.overview.totalReviews}
              icon={Star}
              color="bg-yellow-500"
              change={15}
            />
            <StatCard
              title="Comparisons Made"
              value={analytics.overview.totalComparisons}
              icon={ChartBar}
              color="bg-purple-500"
              change={23}
            />
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            {/* User Growth Chart */}
            <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">User Growth</h3>
              <div className="h-64 flex items-end justify-between space-x-2">
                {analytics.userGrowth.map((data, index) => (
                  <div key={index} className="flex flex-col items-center">
                    <div
                      className="bg-blue-500 rounded-t"
                      style={{
                        height: `${(data.users / Math.max(...analytics.userGrowth.map(d => d.users))) * 200}px`,
                        width: '30px'
                      }}
                    ></div>
                    <span className="text-xs text-gray-500 mt-2">
                      {new Date(data.date).getDate()}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Popular Colleges */}
            <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Popular Colleges</h3>
              <div className="space-y-4">
                {analytics.popularColleges.map((college, index) => (
                  <div key={index} className="flex items-center justify-between">
                    <div>
                      <p className="font-medium text-gray-900">{college.name}</p>
                      <div className="flex items-center space-x-4 text-sm text-gray-500">
                        <span className="flex items-center">
                          <Eye className="h-4 w-4 mr-1" />
                          {college.views} views
                        </span>
                        <span className="flex items-center">
                          <ChartBar className="h-4 w-4 mr-1" />
                          {college.comparisons} comparisons
                        </span>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="text-lg font-bold text-gray-900">#{index + 1}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200">
            <div className="p-6 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">Recent Activity</h3>
            </div>
            <div className="divide-y divide-gray-200">
              {analytics.recentActivity.map((activity, index) => (
                <div key={index} className="p-6 flex items-center space-x-4">
                  <div className="bg-blue-100 p-2 rounded-full">
                    {activity.type === 'user_registered' && <Users className="h-5 w-5 text-blue-600" />}
                    {activity.type === 'review_submitted' && <Star className="h-5 w-5 text-yellow-600" />}
                    {activity.type === 'college_compared' && <ChartBar className="h-5 w-5 text-purple-600" />}
                  </div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-900">
                      <span className="font-medium">{activity.user}</span>
                      {activity.type === 'user_registered' && ' registered as a new user'}
                      {activity.type === 'review_submitted' && ` submitted a review for ${activity.college}`}
                      {activity.type === 'college_compared' && ' compared colleges'}
                    </p>
                    <p className="text-xs text-gray-500">{activity.time}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  )
}

export default AdminAnalytics