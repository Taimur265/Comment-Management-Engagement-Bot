import { useState } from 'react'
import { useAuthStore } from '../store/authStore'
import api from '../api/client'
import toast from 'react-hot-toast'

export default function Settings() {
  const { user } = useAuthStore()
  const [connecting, setConnecting] = useState(false)

  const handleConnectYouTube = async () => {
    setConnecting(true)
    try {
      const response = await api.get('/auth/youtube/authorize')
      window.location.href = response.data.authorization_url
    } catch (error) {
      toast.error('Failed to start YouTube authorization')
      setConnecting(false)
    }
  }

  const handleBulkHideToxic = async () => {
    if (!confirm('Hide all toxic comments?')) return
    try {
      const response = await api.post('/bulk/hide-toxic')
      toast.success(`Hidden ${response.data.hidden} toxic comments`)
    } catch (error) {
      toast.error('Failed to hide toxic comments')
    }
  }

  const handleBulkHideSpam = async () => {
    if (!confirm('Hide all spam comments?')) return
    try {
      const response = await api.post('/bulk/hide-spam')
      toast.success(`Hidden ${response.data.hidden} spam comments`)
    } catch (error) {
      toast.error('Failed to hide spam comments')
    }
  }

  const handleBulkAutoReply = async () => {
    if (!confirm('Auto-reply to all pending comments using templates?')) return
    try {
      const response = await api.post('/bulk/auto-reply')
      toast.success(`Sent ${response.data.replied} auto-replies`)
    } catch (error) {
      toast.error('Failed to process auto-replies')
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      {/* Account Info */}
      <div className="card mb-6">
        <h3 className="text-lg font-medium mb-4">Account Information</h3>
        <div className="space-y-2">
          <p>
            <span className="text-gray-500">Username:</span> {user?.username}
          </p>
          <p>
            <span className="text-gray-500">Email:</span> {user?.email}
          </p>
          <p>
            <span className="text-gray-500">YouTube Channel:</span>{' '}
            {user?.youtube_channel_id || 'Not connected'}
          </p>
        </div>
      </div>

      {/* YouTube Connection */}
      <div className="card mb-6">
        <h3 className="text-lg font-medium mb-4">YouTube Connection</h3>
        <p className="text-sm text-gray-600 mb-4">
          Connect your YouTube account to enable posting replies and comment moderation.
        </p>
        {user?.youtube_channel_id ? (
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 bg-green-500 rounded-full"></span>
            <span className="text-green-600">Connected</span>
          </div>
        ) : (
          <button
            onClick={handleConnectYouTube}
            disabled={connecting}
            className="btn-primary"
          >
            {connecting ? 'Connecting...' : 'Connect YouTube Account'}
          </button>
        )}
      </div>

      {/* Bulk Actions */}
      <div className="card mb-6">
        <h3 className="text-lg font-medium mb-4">Bulk Actions</h3>
        <p className="text-sm text-gray-600 mb-4">
          Perform bulk operations on all your comments.
        </p>
        <div className="flex flex-wrap gap-3">
          <button onClick={handleBulkHideToxic} className="btn-danger">
            Hide All Toxic Comments
          </button>
          <button onClick={handleBulkHideSpam} className="btn-secondary">
            Hide All Spam Comments
          </button>
          <button onClick={handleBulkAutoReply} className="btn-primary">
            Process Auto-Replies
          </button>
        </div>
      </div>

      {/* API Configuration */}
      <div className="card">
        <h3 className="text-lg font-medium mb-4">API Configuration</h3>
        <p className="text-sm text-gray-600 mb-4">
          Configure your API settings in the backend .env file:
        </p>
        <div className="bg-gray-50 p-4 rounded-lg font-mono text-sm">
          <p>YOUTUBE_API_KEY=your_api_key</p>
          <p>YOUTUBE_CLIENT_ID=your_client_id</p>
          <p>YOUTUBE_CLIENT_SECRET=your_client_secret</p>
          <p>SECRET_KEY=your_jwt_secret</p>
        </div>
      </div>
    </div>
  )
}
