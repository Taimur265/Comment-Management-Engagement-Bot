import { useState, useEffect } from 'react'
import api from '../api/client'
import { Comment } from '../types'
import CommentCard from '../components/CommentCard'
import ReplyModal from '../components/ReplyModal'
import toast from 'react-hot-toast'

export default function Comments() {
  const [comments, setComments] = useState<Comment[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedComment, setSelectedComment] = useState<Comment | null>(null)
  const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set())
  const [filters, setFilters] = useState({
    status: '',
    sentiment: '',
    is_toxic: '',
    is_spam: '',
    search: '',
  })

  useEffect(() => {
    fetchComments()
  }, [filters])

  const fetchComments = async () => {
    try {
      const params = new URLSearchParams()
      if (filters.status) params.append('status', filters.status)
      if (filters.sentiment) params.append('sentiment', filters.sentiment)
      if (filters.is_toxic) params.append('is_toxic', filters.is_toxic)
      if (filters.is_spam) params.append('is_spam', filters.is_spam)
      if (filters.search) params.append('search', filters.search)

      const response = await api.get(`/comments?${params.toString()}`)
      setComments(response.data)
    } catch (error) {
      toast.error('Failed to fetch comments')
    } finally {
      setLoading(false)
    }
  }

  const handleReply = async (commentId: number, replyText: string) => {
    try {
      await api.post(`/comments/${commentId}/reply`, { reply_text: replyText })
      toast.success('Reply sent successfully')
      fetchComments()
    } catch (error) {
      toast.error('Failed to send reply')
    }
  }

  const handleApprove = async (comment: Comment) => {
    try {
      await api.patch(`/comments/${comment.id}`, { status: 'approved' })
      toast.success('Comment approved')
      fetchComments()
    } catch (error) {
      toast.error('Failed to approve comment')
    }
  }

  const handleHide = async (comment: Comment) => {
    try {
      await api.post(`/comments/${comment.id}/hide`)
      toast.success('Comment hidden')
      fetchComments()
    } catch (error) {
      toast.error('Failed to hide comment')
    }
  }

  const handleSelect = (id: number, selected: boolean) => {
    const newSelected = new Set(selectedIds)
    if (selected) {
      newSelected.add(id)
    } else {
      newSelected.delete(id)
    }
    setSelectedIds(newSelected)
  }

  const handleBulkAction = async (action: string) => {
    if (selectedIds.size === 0) {
      toast.error('No comments selected')
      return
    }

    try {
      await api.post('/bulk/action', {
        comment_ids: Array.from(selectedIds),
        action,
      })
      toast.success(`Bulk action completed`)
      setSelectedIds(new Set())
      fetchComments()
    } catch (error) {
      toast.error('Bulk action failed')
    }
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Comments</h1>
        <div className="flex gap-2">
          <button
            onClick={() => handleBulkAction('approve')}
            className="btn-secondary text-sm"
            disabled={selectedIds.size === 0}
          >
            Approve Selected
          </button>
          <button
            onClick={() => handleBulkAction('hide')}
            className="btn-danger text-sm"
            disabled={selectedIds.size === 0}
          >
            Hide Selected
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="card mb-6">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <input
            type="text"
            placeholder="Search comments..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="input"
          />
          <select
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            className="input"
          >
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="hidden">Hidden</option>
            <option value="replied">Replied</option>
          </select>
          <select
            value={filters.sentiment}
            onChange={(e) => setFilters({ ...filters, sentiment: e.target.value })}
            className="input"
          >
            <option value="">All Sentiment</option>
            <option value="positive">Positive</option>
            <option value="negative">Negative</option>
            <option value="neutral">Neutral</option>
          </select>
          <select
            value={filters.is_toxic}
            onChange={(e) => setFilters({ ...filters, is_toxic: e.target.value })}
            className="input"
          >
            <option value="">All Toxicity</option>
            <option value="true">Toxic Only</option>
            <option value="false">Non-toxic</option>
          </select>
          <select
            value={filters.is_spam}
            onChange={(e) => setFilters({ ...filters, is_spam: e.target.value })}
            className="input"
          >
            <option value="">All Spam</option>
            <option value="true">Spam Only</option>
            <option value="false">Non-spam</option>
          </select>
        </div>
      </div>

      {/* Comments List */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      ) : comments.length === 0 ? (
        <div className="text-center text-gray-500 py-12">No comments found</div>
      ) : (
        <div className="space-y-4">
          {comments.map((comment) => (
            <CommentCard
              key={comment.id}
              comment={comment}
              onReply={setSelectedComment}
              onApprove={handleApprove}
              onHide={handleHide}
              selected={selectedIds.has(comment.id)}
              onSelect={handleSelect}
            />
          ))}
        </div>
      )}

      <ReplyModal
        comment={selectedComment}
        onClose={() => setSelectedComment(null)}
        onSubmit={handleReply}
      />
    </div>
  )
}
