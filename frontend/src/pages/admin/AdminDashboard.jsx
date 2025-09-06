import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { 
  Users, GraduationCap, Star, ChartBar, 
  Clock, CheckCircle, XCircle, TrendUp 
} from 'phosphor-react'
import { toast } from 'sonner'
import { collegeAPI } from '../../services/api'
import { reviewAPI } from '../../services/reviewAPI'

function AdminDashboard() {
  const [stats, setStats] = useState({
    totalColleges: 0,
    totalUsers: 0,
    totalReviews: 0,
    pendingReviews: 0,
    approvedReviews: 0,
    rejectedReviews: 0
  })
  const [recentActivity, setRecentActivity] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    setIsLoading(true)
    try {
      // Fetch basic stats (in a real app, you'd have a dedicated dashboard API)
      const [collegesResponse, pendingReviewsResponse] = await Promise.all([
        collegeAPI.getColleges({ per_page: 1 }),
        reviewAPI.getPendingReviews({ per_page: 1 })
      ])

      // Mock additional stats (in real app, these would come from dedicated endpoints)
      setStats({
        totalColleges: collegesResponse.pagination?.total || 0,
        totalUsers: 156, // Mock data
        totalReviews: 89, // Mock data
        pendingReviews: pendingReviewsResponse.pagination?.total || 0,
        approvedReviews: 67, // Mock data
        rejectedReviews: 12  // Mock data
      })

      // Mock recent activity
      setRecentActivity([
        {
          id: 1,
          type: 'review_submitted',
          message: 'New review submitted for IIT Delhi',
          time: '2 hours ago',
          icon: Star,
          color: 'text-yellow-600'
        },
        {
          id: 2,
          type: 'user_registered',
          message: 'New student user registered',
          time: '4 hours ago',
          icon: Users,
          color: 'text-blue-600'
        },
        {
          id: 3,
          type: 'college_updated',
          message: 'BITS Pilani information updated',
          time: '6 hours ago',
          icon: GraduationCap,
          color: 'text-green-600'
        }
      ])

    } catch (error) {
      console.error('Error fetching dashboard data:', error)
      toast.error('Failed to load dashboard data')
    } finally {
      setIsLoading(false)
    }
  }

  const statCards = [
    {
      title: 'Total Colleges',
      value: stats.totalColleges,
      icon: GraduationCap,
      color: 'bg-blue-500',
      link: '/admin/colleges'
    },
    {
      title: 'Total Users',
      value: stats.totalUsers,
      icon: Users,
      color: 'bg-green-500',
      link: '/admin/users'
    },
    {
      title: 'Total Reviews',
      value: stats.totalReviews,
      icon: Star,
      color: 'bg-yellow-500',
      link: '/admin/reviews'
    },
    {
      title: 'Pending Reviews',
      value: stats.pendingReviews,
      icon: Clock,
      color: 'bg-orange-500',
      link: '/admin/reviews?status=pending'
    }
  ]

  const quickActions = [
    {
      title: 'Add New College',
      description: 'Add a new college to the database',
      icon: GraduationCap,
      color: 'bg-blue-50 text-blue-600',
      link: '/admin/colleges/new'
    },
    {
      title: 'Moderate Reviews',
      description: 'Review and approve pending reviews',
      icon: Star,
      color: 'bg-yellow-50 text-yellow-600',
      link: '/admin/reviews?status=pending',
      badge: stats.pendingReviews > 0 ? stats.pendingReviews : null
    },
    {
      title: 'Manage Users',
      description: 'View and manage user accounts',
      icon: Users,
      color: 'bg-green-50 text-green-600',
      link: '/admin/users'
    },
    {
      title: 'View Analytics',
      description: 'Check platform statistics and trends',
      icon: ChartBar,
      color: 'bg-purple-50 text-purple-600',
      link: '/admin/analytics'
    }
  ]

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
          <p className="text-gray-600 mt-2">
            Manage colleges, users, and reviews from your central dashboard
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {statCards.map((card, index) => (
            <Link
              key={index}
              to={card.link}
              className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
            >
              <div className="flex items-center">
                <div className={`${card.color} p-3 rounded-full`}>
                  <card.icon className="h-6 w-6 text-white" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">{card.title}</p>
                  <p className="text-2xl font-bold text-gray-900">{card.value}</p>
                </div>
              </div>
            </Link>
          ))}
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Quick Actions */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-6">Quick Actions</h2>
              <div className="grid md:grid-cols-2 gap-4">
                {quickActions.map((action, index) => (
                  <Link
                    key={index}
                    to={action.link}
                    className="relative p-4 border border-gray-200 rounded-lg hover:border-gray-300 hover:shadow-sm transition-all"
                  >
                    <div className="flex items-start space-x-3">
                      <div className={`p-2 rounded-lg ${action.color}`}>
                        <action.icon className="h-5 w-5" />
                      </div>
                      <div className="flex-1">
                        <h3 className="font-medium text-gray-900">{action.title}</h3>
                        <p className="text-sm text-gray-600 mt-1">{action.description}</p>
                      </div>
                      {action.badge && (
                        <span className="bg-red-100 text-red-800 text-xs font-medium px-2 py-1 rounded-full">
                          {action.badge}
                        </span>
                      )}
                    </div>
                  </Link>
                ))}
              </div>
            </div>

            {/* Review Statistics */}
            <div className="bg-white rounded-lg shadow-md p-6 mt-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-6">Review Statistics</h2>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <CheckCircle className="h-8 w-8 text-green-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-green-600">{stats.approvedReviews}</div>
                  <div className="text-sm text-gray-600">Approved</div>
                </div>
                <div className="text-center p-4 bg-yellow-50 rounded-lg">
                  <Clock className="h-8 w-8 text-yellow-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-yellow-600">{stats.pendingReviews}</div>
                  <div className="text-sm text-gray-600">Pending</div>
                </div>
                <div className="text-center p-4 bg-red-50 rounded-lg">
                  <XCircle className="h-8 w-8 text-red-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-red-600">{stats.rejectedReviews}</div>
                  <div className="text-sm text-gray-600">Rejected</div>
                </div>
              </div>
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-6">Recent Activity</h2>
            <div className="space-y-4">
              {recentActivity.map((activity) => (
                <div key={activity.id} className="flex items-start space-x-3">
                  <div className={`p-2 rounded-full bg-gray-100 ${activity.color}`}>
                    <activity.icon className="h-4 w-4" />
                  </div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-900">{activity.message}</p>
                    <p className="text-xs text-gray-500">{activity.time}</p>
                  </div>
                </div>
              ))}
            </div>
            
            <div className="mt-6 pt-4 border-t border-gray-200">
              <Link
                to="/admin/activity"
                className="text-sm text-blue-600 hover:text-blue-800 font-medium"
              >
                View all activity →
              </Link>
            </div>
          </div>
        </div>

        {/* System Health */}
        <div className="bg-white rounded-lg shadow-md p-6 mt-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">System Health</h2>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-500 rounded-full"></div>
              <div>
                <p className="text-sm font-medium text-gray-900">Database</p>
                <p className="text-xs text-gray-600">Connected</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-500 rounded-full"></div>
              <div>
                <p className="text-sm font-medium text-gray-900">API Services</p>
                <p className="text-xs text-gray-600">Operational</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
              <div>
                <p className="text-sm font-medium text-gray-900">File Storage</p>
                <p className="text-xs text-gray-600">85% Used</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard