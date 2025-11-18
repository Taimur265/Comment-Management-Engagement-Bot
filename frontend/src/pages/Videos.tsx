import { useState, useEffect } from 'react'
import api from '../api/client'
import { Video } from '../types'
import toast from 'react-hot-toast'
import {
  PlayIcon,
  ArrowPathIcon,
  TrashIcon,
  EyeIcon,
  EyeSlashIcon,
} from '@heroicons/react/24/outline'

export default function Videos() {
  const [videos, setVideos] = useState<Video[]>([])
  const [loading, setLoading] = useState(true)
  const [videoUrl, setVideoUrl] = useState('')
  const [adding, setAdding] = useState(false)

  useEffect(() => {
    fetchVideos()
  }, [])

  const fetchVideos = async () => {
    try {
      const response = await api.get('/videos')
      setVideos(response.data)
    } catch (error) {
      toast.error('Failed to fetch videos')
    } finally {
      setLoading(false)
    }
  }

  const extractVideoId = (url: string): string | null => {
    const patterns = [
      /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)/,
      /^[a-zA-Z0-9_-]{11}$/,
    ]

    for (const pattern of patterns) {
      const match = url.match(pattern)
      if (match) return match[1] || match[0]
    }
    return null
  }

  const handleAddVideo = async (e: React.FormEvent) => {
    e.preventDefault()

    const videoId = extractVideoId(videoUrl)
    if (!videoId) {
      toast.error('Invalid YouTube URL or video ID')
      return
    }

    setAdding(true)
    try {
      await api.post('/videos', { youtube_video_id: videoId })
      toast.success('Video added successfully')
      setVideoUrl('')
      fetchVideos()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to add video')
    } finally {
      setAdding(false)
    }
  }

  const handleFetchComments = async (videoId: number) => {
    try {
      const response = await api.post(`/videos/${videoId}/fetch-comments`)
      toast.success(response.data.message)
    } catch (error) {
      toast.error('Failed to fetch comments')
    }
  }

  const handleToggleMonitoring = async (video: Video) => {
    try {
      await api.patch(`/videos/${video.id}`, {
        is_monitoring: !video.is_monitoring,
      })
      toast.success(
        video.is_monitoring ? 'Monitoring paused' : 'Monitoring resumed'
      )
      fetchVideos()
    } catch (error) {
      toast.error('Failed to update video')
    }
  }

  const handleDelete = async (videoId: number) => {
    if (!confirm('Delete this video and all its comments?')) return

    try {
      await api.delete(`/videos/${videoId}`)
      toast.success('Video deleted')
      fetchVideos()
    } catch (error) {
      toast.error('Failed to delete video')
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Videos</h1>

      {/* Add Video Form */}
      <div className="card mb-6">
        <h3 className="text-lg font-medium mb-4">Add Video to Monitor</h3>
        <form onSubmit={handleAddVideo} className="flex gap-4">
          <input
            type="text"
            value={videoUrl}
            onChange={(e) => setVideoUrl(e.target.value)}
            placeholder="Paste YouTube URL or video ID..."
            className="input flex-1"
          />
          <button type="submit" disabled={adding} className="btn-primary">
            {adding ? 'Adding...' : 'Add Video'}
          </button>
        </form>
      </div>

      {/* Videos List */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      ) : videos.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-gray-500">No videos being monitored</p>
          <p className="text-sm text-gray-400 mt-2">
            Add a YouTube video URL above to start monitoring comments
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {videos.map((video) => (
            <div key={video.id} className="card">
              {video.thumbnail_url && (
                <img
                  src={video.thumbnail_url}
                  alt={video.title}
                  className="w-full rounded-lg mb-4"
                />
              )}
              <h3 className="font-medium text-sm line-clamp-2">{video.title}</h3>

              <div className="flex items-center gap-4 mt-3 text-xs text-gray-500">
                <span>{video.view_count.toLocaleString()} views</span>
                <span>{video.comment_count.toLocaleString()} comments</span>
              </div>

              <div className="flex items-center gap-2 mt-4">
                <button
                  onClick={() => handleFetchComments(video.id)}
                  className="p-2 hover:bg-gray-100 rounded"
                  title="Fetch new comments"
                >
                  <ArrowPathIcon className="h-4 w-4" />
                </button>
                <button
                  onClick={() => handleToggleMonitoring(video)}
                  className="p-2 hover:bg-gray-100 rounded"
                  title={video.is_monitoring ? 'Pause monitoring' : 'Resume monitoring'}
                >
                  {video.is_monitoring ? (
                    <EyeIcon className="h-4 w-4 text-green-600" />
                  ) : (
                    <EyeSlashIcon className="h-4 w-4 text-gray-400" />
                  )}
                </button>
                <a
                  href={`https://youtube.com/watch?v=${video.youtube_video_id}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="p-2 hover:bg-gray-100 rounded"
                  title="Watch on YouTube"
                >
                  <PlayIcon className="h-4 w-4" />
                </a>
                <button
                  onClick={() => handleDelete(video.id)}
                  className="p-2 hover:bg-gray-100 rounded text-red-600"
                  title="Delete video"
                >
                  <TrashIcon className="h-4 w-4" />
                </button>
              </div>

              {video.last_comment_fetch && (
                <p className="text-xs text-gray-400 mt-2">
                  Last fetched: {new Date(video.last_comment_fetch).toLocaleString()}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
