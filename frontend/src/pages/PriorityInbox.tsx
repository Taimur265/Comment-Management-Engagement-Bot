import { useState, useEffect } from 'react'
import api from '../api/client'
import { Comment } from '../types'
import CommentCard from '../components/CommentCard'
import ReplyModal from '../components/ReplyModal'
import toast from 'react-hot-toast'

export default function PriorityInbox() {
  const [comments, setComments] = useState<Comment[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedComment, setSelectedComment] = useState<Comment | null>(null)

  useEffect(() => {
    fetchPriorityComments()
  }, [])

  const fetchPriorityComments = async () => {
    try {
      const response = await api.get('/comments/priority-inbox')
      setComments(response.data)
    } catch (error) {
      toast.error('Failed to fetch priority comments')
    } finally {
      setLoading(false)
    }
  }

  const handleReply = async (commentId: number, replyText: string) => {
    try {
      await api.post(`/comments/${commentId}/reply`, { reply_text: replyText })
      toast.success('Reply sent successfully')
      fetchPriorityComments()
    } catch (error) {
      toast.error('Failed to send reply')
    }
  }

  const handleApprove = async (comment: Comment) => {
    try {
      await api.patch(`/comments/${comment.id}`, { status: 'approved' })
      toast.success('Comment approved')
      fetchPriorityComments()
    } catch (error) {
      toast.error('Failed to approve comment')
    }
  }

  const handleHide = async (comment: Comment) => {
    try {
      await api.post(`/comments/${comment.id}/hide`)
      toast.success('Comment hidden')
      fetchPriorityComments()
    } catch (error) {
      toast.error('Failed to hide comment')
    }
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Priority Inbox</h1>
        <p className="text-gray-600 mt-1">
          High-value comments from verified users, collaboration requests, and important questions
        </p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      ) : comments.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-gray-500">No priority comments in your inbox</p>
          <p className="text-sm text-gray-400 mt-2">
            High priority comments will appear here automatically
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {comments.map((comment) => (
            <CommentCard
              key={comment.id}
              comment={comment}
              onReply={setSelectedComment}
              onApprove={handleApprove}
              onHide={handleHide}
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
