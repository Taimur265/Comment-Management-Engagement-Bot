import { Comment } from '../types'
import {
  CheckCircleIcon,
  EyeSlashIcon,
  FlagIcon,
  ChatBubbleLeftIcon,
} from '@heroicons/react/24/outline'

interface CommentCardProps {
  comment: Comment
  onReply?: (comment: Comment) => void
  onHide?: (comment: Comment) => void
  onApprove?: (comment: Comment) => void
  selected?: boolean
  onSelect?: (id: number, selected: boolean) => void
}

export default function CommentCard({
  comment,
  onReply,
  onHide,
  onApprove,
  selected,
  onSelect,
}: CommentCardProps) {
  const getSentimentBadge = () => {
    switch (comment.sentiment_label) {
      case 'positive':
        return <span className="badge badge-positive">Positive</span>
      case 'negative':
        return <span className="badge badge-negative">Negative</span>
      default:
        return <span className="badge badge-neutral">Neutral</span>
    }
  }

  const getPriorityBadge = () => {
    switch (comment.priority) {
      case 'urgent':
        return <span className="badge badge-priority-urgent">Urgent</span>
      case 'high':
        return <span className="badge badge-priority-high">High</span>
      default:
        return null
    }
  }

  return (
    <div className={`card ${selected ? 'ring-2 ring-blue-500' : ''}`}>
      <div className="flex items-start gap-4">
        {onSelect && (
          <input
            type="checkbox"
            checked={selected}
            onChange={(e) => onSelect(comment.id, e.target.checked)}
            className="mt-1"
          />
        )}

        <img
          src={comment.author_profile_image || '/default-avatar.png'}
          alt={comment.author_name}
          className="w-10 h-10 rounded-full"
        />

        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className="font-medium">{comment.author_name}</span>
            {comment.is_verified && (
              <CheckCircleIcon className="h-4 w-4 text-blue-500" />
            )}
            {getSentimentBadge()}
            {getPriorityBadge()}
            {comment.is_toxic && (
              <span className="badge bg-red-100 text-red-800">Toxic</span>
            )}
            {comment.is_spam && (
              <span className="badge bg-yellow-100 text-yellow-800">Spam</span>
            )}
            {comment.is_question && (
              <span className="badge bg-purple-100 text-purple-800">Question</span>
            )}
            {comment.is_collaboration_request && (
              <span className="badge bg-blue-100 text-blue-800">Collab</span>
            )}
          </div>

          <p className="text-gray-700 mb-2">{comment.text}</p>

          {comment.has_reply && comment.reply_text && (
            <div className="bg-gray-50 p-3 rounded-lg mt-2 border-l-4 border-blue-500">
              <p className="text-sm text-gray-600">
                <span className="font-medium">Your reply:</span> {comment.reply_text}
              </p>
              {comment.auto_replied && (
                <span className="text-xs text-gray-400">Auto-replied</span>
              )}
            </div>
          )}

          <div className="flex items-center gap-4 mt-3 text-sm text-gray-500">
            <span>{new Date(comment.published_at).toLocaleDateString()}</span>
            <span>{comment.like_count} likes</span>
            <span>{comment.reply_count} replies</span>
          </div>

          <div className="flex gap-2 mt-3">
            {!comment.has_reply && onReply && (
              <button
                onClick={() => onReply(comment)}
                className="flex items-center gap-1 text-sm text-blue-600 hover:text-blue-800"
              >
                <ChatBubbleLeftIcon className="h-4 w-4" />
                Reply
              </button>
            )}
            {comment.status !== 'approved' && onApprove && (
              <button
                onClick={() => onApprove(comment)}
                className="flex items-center gap-1 text-sm text-green-600 hover:text-green-800"
              >
                <CheckCircleIcon className="h-4 w-4" />
                Approve
              </button>
            )}
            {comment.status !== 'hidden' && onHide && (
              <button
                onClick={() => onHide(comment)}
                className="flex items-center gap-1 text-sm text-red-600 hover:text-red-800"
              >
                <EyeSlashIcon className="h-4 w-4" />
                Hide
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
