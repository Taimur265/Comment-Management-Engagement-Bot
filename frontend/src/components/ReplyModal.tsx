import { useState, useEffect } from 'react'
import { Dialog } from '@headlessui/react'
import { Comment, Template } from '../types'
import api from '../api/client'

interface ReplyModalProps {
  comment: Comment | null
  onClose: () => void
  onSubmit: (commentId: number, replyText: string) => void
}

export default function ReplyModal({ comment, onClose, onSubmit }: ReplyModalProps) {
  const [replyText, setReplyText] = useState('')
  const [templates, setTemplates] = useState<Template[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (comment) {
      fetchTemplates()
    }
  }, [comment])

  const fetchTemplates = async () => {
    try {
      const response = await api.get('/templates')
      setTemplates(response.data)
    } catch (error) {
      console.error('Failed to fetch templates:', error)
    }
  }

  const applyTemplate = (template: Template) => {
    let text = template.template_text
    if (comment) {
      text = text.replace('{author_name}', comment.author_name)
    }
    setReplyText(text)
  }

  const handleSubmit = async () => {
    if (!comment || !replyText.trim()) return
    setLoading(true)
    try {
      await onSubmit(comment.id, replyText)
      setReplyText('')
      onClose()
    } finally {
      setLoading(false)
    }
  }

  if (!comment) return null

  return (
    <Dialog open={!!comment} onClose={onClose} className="relative z-50">
      <div className="fixed inset-0 bg-black/30" aria-hidden="true" />

      <div className="fixed inset-0 flex items-center justify-center p-4">
        <Dialog.Panel className="mx-auto max-w-2xl w-full bg-white rounded-xl shadow-xl">
          <div className="p-6">
            <Dialog.Title className="text-lg font-bold mb-4">
              Reply to {comment.author_name}
            </Dialog.Title>

            <div className="bg-gray-50 p-3 rounded-lg mb-4">
              <p className="text-sm text-gray-600">{comment.text}</p>
            </div>

            {templates.length > 0 && (
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Use Template
                </label>
                <div className="flex flex-wrap gap-2">
                  {templates.slice(0, 5).map((template) => (
                    <button
                      key={template.id}
                      onClick={() => applyTemplate(template)}
                      className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded-full"
                    >
                      {template.name}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Your Reply
              </label>
              <textarea
                value={replyText}
                onChange={(e) => setReplyText(e.target.value)}
                rows={4}
                className="input"
                placeholder="Type your reply..."
              />
            </div>

            <div className="flex justify-end gap-3">
              <button onClick={onClose} className="btn-secondary">
                Cancel
              </button>
              <button
                onClick={handleSubmit}
                disabled={!replyText.trim() || loading}
                className="btn-primary"
              >
                {loading ? 'Sending...' : 'Send Reply'}
              </button>
            </div>
          </div>
        </Dialog.Panel>
      </div>
    </Dialog>
  )
}
