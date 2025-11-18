import { useState, useEffect } from 'react'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { Line } from 'react-chartjs-2'
import {
  ChatBubbleLeftRightIcon,
  ClockIcon,
  FaceSmileIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline'
import api from '../api/client'
import StatsCard from '../components/StatsCard'
import { DashboardStats } from '../types'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardStats()
  }, [])

  const fetchDashboardStats = async () => {
    try {
      const response = await api.get('/metrics/dashboard')
      setStats(response.data)
    } catch (error) {
      console.error('Failed to fetch dashboard stats:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (!stats) {
    return (
      <div className="text-center text-gray-500">
        Failed to load dashboard data
      </div>
    )
  }

  const commentsChartData = {
    labels: stats.comments_trend.map((d) => new Date(d.date).toLocaleDateString()),
    datasets: [
      {
        label: 'Comments',
        data: stats.comments_trend.map((d) => d.count),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.5)',
      },
    ],
  }

  const sentimentChartData = {
    labels: stats.sentiment_trend.map((d) => new Date(d.date).toLocaleDateString()),
    datasets: [
      {
        label: 'Avg Sentiment',
        data: stats.sentiment_trend.map((d) => d.value),
        borderColor: 'rgb(34, 197, 94)',
        backgroundColor: 'rgba(34, 197, 94, 0.5)',
      },
    ],
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatsCard
          title="Comments Today"
          value={stats.total_comments_today}
          icon={<ChatBubbleLeftRightIcon className="h-6 w-6" />}
          color="blue"
        />
        <StatsCard
          title="Pending"
          value={stats.pending_comments}
          icon={<ClockIcon className="h-6 w-6" />}
          color="yellow"
        />
        <StatsCard
          title="Response Rate"
          value={`${stats.response_rate_today}%`}
          icon={<FaceSmileIcon className="h-6 w-6" />}
          color="green"
        />
        <StatsCard
          title="Avg Sentiment"
          value={stats.avg_sentiment_today.toFixed(2)}
          icon={<ExclamationTriangleIcon className="h-6 w-6" />}
          color={stats.avg_sentiment_today >= 0 ? 'green' : 'red'}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="card">
          <h3 className="text-lg font-medium mb-4">Comments Trend (7 days)</h3>
          <Line data={commentsChartData} options={{ responsive: true }} />
        </div>
        <div className="card">
          <h3 className="text-lg font-medium mb-4">Sentiment Trend (7 days)</h3>
          <Line data={sentimentChartData} options={{ responsive: true }} />
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* High Priority */}
        <div className="card">
          <h3 className="text-lg font-medium mb-4">High Priority Comments</h3>
          {stats.recent_high_priority.length === 0 ? (
            <p className="text-gray-500">No high priority comments</p>
          ) : (
            <div className="space-y-3">
              {stats.recent_high_priority.map((comment) => (
                <div
                  key={comment.id}
                  className="p-3 bg-gray-50 rounded-lg border-l-4 border-orange-500"
                >
                  <p className="font-medium text-sm">{comment.author}</p>
                  <p className="text-sm text-gray-600 truncate">{comment.text}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Toxic Comments */}
        <div className="card">
          <h3 className="text-lg font-medium mb-4">Recent Toxic Comments</h3>
          {stats.recent_toxic.length === 0 ? (
            <p className="text-gray-500">No toxic comments detected</p>
          ) : (
            <div className="space-y-3">
              {stats.recent_toxic.map((comment) => (
                <div
                  key={comment.id}
                  className="p-3 bg-gray-50 rounded-lg border-l-4 border-red-500"
                >
                  <p className="font-medium text-sm">{comment.author}</p>
                  <p className="text-sm text-gray-600 truncate">{comment.text}</p>
                  <p className="text-xs text-red-600 mt-1">
                    Toxicity: {(comment.toxicity_score * 100).toFixed(0)}%
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
