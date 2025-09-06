import { useState, useEffect } from 'react'
import { 
  Gear, Bell, Shield, Database, Envelope, Globe,
  FloppyDisk, ArrowClockwise, Warning
} from 'phosphor-react'
import { toast } from 'sonner'
import { getSettingsAPI, updateSettingsAPI } from '../../services/api'

function AdminSettings() {
  const [settings, setSettings] = useState({
    general: {
      siteName: 'College Compare',
      siteDescription: 'Find and compare the best colleges for your future',
      maintenanceMode: false,
      registrationEnabled: true
    },
    notifications: {
      emailNotifications: true,
      reviewNotifications: true,
      userRegistrationNotifications: true,
      systemAlerts: true
    },
    security: {
      requireEmailVerification: false,
      passwordMinLength: 6,
      sessionTimeout: 24,
      maxLoginAttempts: 5
    },
    content: {
      autoApproveReviews: false,
      moderationRequired: true,
      allowAnonymousReviews: false,
      maxReviewLength: 1000
    }
  })
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [activeTab, setActiveTab] = useState('general')

  useEffect(() => {
    fetchSettings()
  }, [])

  const fetchSettings = async () => {
    try {
      setLoading(true)
      const response = await getSettingsAPI()
      setSettings(response)
    } catch (error) {
      toast.error('Failed to fetch settings')
      console.error('Error fetching settings:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    try {
      setSaving(true)
      await updateSettingsAPI(settings)
      toast.success('Settings saved successfully')
    } catch (error) {
      toast.error('Failed to save settings')
      console.error('Error saving settings:', error)
    } finally {
      setSaving(false)
    }
  }

  const handleInputChange = (section, field, value) => {
    setSettings(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [field]: value
      }
    }))
  }

  const tabs = [
    { id: 'general', name: 'General', icon: Gear },
    { id: 'notifications', name: 'Notifications', icon: Bell },
    { id: 'security', name: 'Security', icon: Shield },
    { id: 'content', name: 'Content', icon: Database }
  ]

  const ToggleSwitch = ({ enabled, onChange, label, description }) => (
    <div className="flex items-center justify-between py-3">
      <div>
        <p className="text-sm font-medium text-gray-900">{label}</p>
        {description && <p className="text-sm text-gray-500">{description}</p>}
      </div>
      <button
        onClick={() => onChange(!enabled)}
        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
          enabled ? 'bg-blue-600' : 'bg-gray-200'
        }`}
      >
        <span
          className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
            enabled ? 'translate-x-6' : 'translate-x-1'
          }`}
        />
      </button>
    </div>
  )

  if (loading) {
    return (
      <div className="p-6 flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-600 mt-1">Manage platform configuration and preferences</p>
      </div>

      <div className="flex flex-col lg:flex-row gap-6">
        {/* Sidebar */}
        <div className="lg:w-64">
          <nav className="space-y-1">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                  activeTab === tab.id
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                <tab.icon className="mr-3 h-5 w-5" />
                {tab.name}
              </button>
            ))}
          </nav>
        </div>

        {/* Content */}
        <div className="flex-1">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200">
            <div className="p-6">
              {/* General Settings */}
              {activeTab === 'general' && (
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">General Settings</h3>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Site Name
                      </label>
                      <input
                        type="text"
                        value={settings.general.siteName}
                        onChange={(e) => handleInputChange('general', 'siteName', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Site Description
                      </label>
                      <textarea
                        value={settings.general.siteDescription}
                        onChange={(e) => handleInputChange('general', 'siteDescription', e.target.value)}
                        rows={3}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    <ToggleSwitch
                      enabled={settings.general.maintenanceMode}
                      onChange={(value) => handleInputChange('general', 'maintenanceMode', value)}
                      label="Maintenance Mode"
                      description="Temporarily disable the site for maintenance"
                    />
                    <ToggleSwitch
                      enabled={settings.general.registrationEnabled}
                      onChange={(value) => handleInputChange('general', 'registrationEnabled', value)}
                      label="User Registration"
                      description="Allow new users to register"
                    />
                  </div>
                </div>
              )}

              {/* Notifications Settings */}
              {activeTab === 'notifications' && (
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Notification Settings</h3>
                  <div className="space-y-2">
                    <ToggleSwitch
                      enabled={settings.notifications.emailNotifications}
                      onChange={(value) => handleInputChange('notifications', 'emailNotifications', value)}
                      label="Email Notifications"
                      description="Send email notifications to users"
                    />
                    <ToggleSwitch
                      enabled={settings.notifications.reviewNotifications}
                      onChange={(value) => handleInputChange('notifications', 'reviewNotifications', value)}
                      label="Review Notifications"
                      description="Notify admins when new reviews are submitted"
                    />
                    <ToggleSwitch
                      enabled={settings.notifications.userRegistrationNotifications}
                      onChange={(value) => handleInputChange('notifications', 'userRegistrationNotifications', value)}
                      label="User Registration Notifications"
                      description="Notify admins when new users register"
                    />
                    <ToggleSwitch
                      enabled={settings.notifications.systemAlerts}
                      onChange={(value) => handleInputChange('notifications', 'systemAlerts', value)}
                      label="System Alerts"
                      description="Receive notifications about system issues"
                    />
                  </div>
                </div>
              )}

              {/* Security Settings */}
              {activeTab === 'security' && (
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Security Settings</h3>
                  <div className="space-y-4">
                    <ToggleSwitch
                      enabled={settings.security.requireEmailVerification}
                      onChange={(value) => handleInputChange('security', 'requireEmailVerification', value)}
                      label="Email Verification"
                      description="Require users to verify their email address"
                    />
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Minimum Password Length
                      </label>
                      <input
                        type="number"
                        min="6"
                        max="20"
                        value={settings.security.passwordMinLength}
                        onChange={(e) => handleInputChange('security', 'passwordMinLength', parseInt(e.target.value))}
                        className="w-32 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Session Timeout (hours)
                      </label>
                      <input
                        type="number"
                        min="1"
                        max="168"
                        value={settings.security.sessionTimeout}
                        onChange={(e) => handleInputChange('security', 'sessionTimeout', parseInt(e.target.value))}
                        className="w-32 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Max Login Attempts
                      </label>
                      <input
                        type="number"
                        min="3"
                        max="10"
                        value={settings.security.maxLoginAttempts}
                        onChange={(e) => handleInputChange('security', 'maxLoginAttempts', parseInt(e.target.value))}
                        className="w-32 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                  </div>
                </div>
              )}

              {/* Content Settings */}
              {activeTab === 'content' && (
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Content Settings</h3>
                  <div className="space-y-4">
                    <ToggleSwitch
                      enabled={settings.content.autoApproveReviews}
                      onChange={(value) => handleInputChange('content', 'autoApproveReviews', value)}
                      label="Auto-approve Reviews"
                      description="Automatically approve new reviews without moderation"
                    />
                    <ToggleSwitch
                      enabled={settings.content.moderationRequired}
                      onChange={(value) => handleInputChange('content', 'moderationRequired', value)}
                      label="Moderation Required"
                      description="Require admin approval for user-generated content"
                    />
                    <ToggleSwitch
                      enabled={settings.content.allowAnonymousReviews}
                      onChange={(value) => handleInputChange('content', 'allowAnonymousReviews', value)}
                      label="Anonymous Reviews"
                      description="Allow users to submit reviews anonymously"
                    />
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Maximum Review Length
                      </label>
                      <input
                        type="number"
                        min="100"
                        max="5000"
                        value={settings.content.maxReviewLength}
                        onChange={(e) => handleInputChange('content', 'maxReviewLength', parseInt(e.target.value))}
                        className="w-32 px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                      <p className="text-sm text-gray-500 mt-1">Characters</p>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Save Button */}
            <div className="px-6 py-4 bg-gray-50 border-t border-gray-200 rounded-b-lg">
              <div className="flex justify-end space-x-3">
                <button
                  onClick={fetchSettings}
                  className="px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors flex items-center space-x-2"
                >
                  <ArrowClockwise className="h-4 w-4" />
                  <span>Reset</span>
                </button>
                <button
                  onClick={handleSave}
                  disabled={saving}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors flex items-center space-x-2 disabled:opacity-50"
                >
                  <FloppyDisk className="h-4 w-4" />
                  <span>{saving ? 'Saving...' : 'Save Changes'}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminSettings