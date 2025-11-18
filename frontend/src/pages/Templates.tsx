import { useState, useEffect } from 'react'
import { Dialog } from '@headlessui/react'
import api from '../api/client'
import { Template } from '../types'
import toast from 'react-hot-toast'
import { PencilIcon, TrashIcon, PlusIcon } from '@heroicons/react/24/outline'

export default function Templates() {
  const [templates, setTemplates] = useState<Template[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [editingTemplate, setEditingTemplate] = useState<Template | null>(null)
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    template_text: '',
    keywords: '',
    sentiment_match: '',
    is_question_only: false,
    use_ai_personalization: true,
  })

  useEffect(() => {
    fetchTemplates()
  }, [])

  const fetchTemplates = async () => {
    try {
      const response = await api.get('/templates')
      setTemplates(response.data)
    } catch (error) {
      toast.error('Failed to fetch templates')
    } finally {
      setLoading(false)
    }
  }

  const openModal = (template?: Template) => {
    if (template) {
      setEditingTemplate(template)
      setFormData({
        name: template.name,
        description: template.description || '',
        template_text: template.template_text,
        keywords: template.keywords?.join(', ') || '',
        sentiment_match: template.sentiment_match || '',
        is_question_only: template.is_question_only,
        use_ai_personalization: template.use_ai_personalization,
      })
    } else {
      setEditingTemplate(null)
      setFormData({
        name: '',
        description: '',
        template_text: '',
        keywords: '',
        sentiment_match: '',
        is_question_only: false,
        use_ai_personalization: true,
      })
    }
    setShowModal(true)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    const data = {
      name: formData.name,
      description: formData.description || null,
      template_text: formData.template_text,
      keywords: formData.keywords
        ? formData.keywords.split(',').map((k) => k.trim())
        : null,
      sentiment_match: formData.sentiment_match || null,
      is_question_only: formData.is_question_only,
      use_ai_personalization: formData.use_ai_personalization,
    }

    try {
      if (editingTemplate) {
        await api.patch(`/templates/${editingTemplate.id}`, data)
        toast.success('Template updated')
      } else {
        await api.post('/templates', data)
        toast.success('Template created')
      }
      setShowModal(false)
      fetchTemplates()
    } catch (error) {
      toast.error('Failed to save template')
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this template?')) return

    try {
      await api.delete(`/templates/${id}`)
      toast.success('Template deleted')
      fetchTemplates()
    } catch (error) {
      toast.error('Failed to delete template')
    }
  }

  const handleCreateDefaults = async () => {
    try {
      await api.post('/templates/defaults')
      toast.success('Default templates created')
      fetchTemplates()
    } catch (error) {
      toast.error('Failed to create default templates')
    }
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Reply Templates</h1>
        <div className="flex gap-2">
          <button onClick={handleCreateDefaults} className="btn-secondary">
            Create Defaults
          </button>
          <button onClick={() => openModal()} className="btn-primary">
            <PlusIcon className="h-4 w-4 mr-2 inline" />
            New Template
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      ) : templates.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-gray-500">No templates created yet</p>
          <p className="text-sm text-gray-400 mt-2">
            Create templates for quick auto-replies to common comments
          </p>
          <button onClick={handleCreateDefaults} className="btn-primary mt-4">
            Create Default Templates
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {templates.map((template) => (
            <div key={template.id} className="card">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-medium">{template.name}</h3>
                <div className="flex gap-1">
                  <button
                    onClick={() => openModal(template)}
                    className="p-1 hover:bg-gray-100 rounded"
                  >
                    <PencilIcon className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(template.id)}
                    className="p-1 hover:bg-gray-100 rounded text-red-600"
                  >
                    <TrashIcon className="h-4 w-4" />
                  </button>
                </div>
              </div>

              {template.description && (
                <p className="text-sm text-gray-500 mb-2">{template.description}</p>
              )}

              <p className="text-sm text-gray-700 line-clamp-3">
                {template.template_text}
              </p>

              <div className="flex flex-wrap gap-1 mt-3">
                {template.keywords?.slice(0, 3).map((keyword) => (
                  <span
                    key={keyword}
                    className="px-2 py-0.5 bg-gray-100 text-xs rounded"
                  >
                    {keyword}
                  </span>
                ))}
                {template.is_question_only && (
                  <span className="px-2 py-0.5 bg-purple-100 text-purple-800 text-xs rounded">
                    Questions only
                  </span>
                )}
              </div>

              <p className="text-xs text-gray-400 mt-3">
                Used {template.times_used} times
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Template Modal */}
      <Dialog open={showModal} onClose={() => setShowModal(false)} className="relative z-50">
        <div className="fixed inset-0 bg-black/30" aria-hidden="true" />

        <div className="fixed inset-0 flex items-center justify-center p-4">
          <Dialog.Panel className="mx-auto max-w-xl w-full bg-white rounded-xl shadow-xl">
            <form onSubmit={handleSubmit} className="p-6">
              <Dialog.Title className="text-lg font-bold mb-4">
                {editingTemplate ? 'Edit Template' : 'New Template'}
              </Dialog.Title>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Name
                  </label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) =>
                      setFormData({ ...formData, name: e.target.value })
                    }
                    className="input"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Description
                  </label>
                  <input
                    type="text"
                    value={formData.description}
                    onChange={(e) =>
                      setFormData({ ...formData, description: e.target.value })
                    }
                    className="input"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Template Text
                  </label>
                  <textarea
                    value={formData.template_text}
                    onChange={(e) =>
                      setFormData({ ...formData, template_text: e.target.value })
                    }
                    rows={4}
                    className="input"
                    placeholder="Use {author_name} for personalization"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Keywords (comma-separated)
                  </label>
                  <input
                    type="text"
                    value={formData.keywords}
                    onChange={(e) =>
                      setFormData({ ...formData, keywords: e.target.value })
                    }
                    className="input"
                    placeholder="great, awesome, love"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Sentiment Match
                  </label>
                  <select
                    value={formData.sentiment_match}
                    onChange={(e) =>
                      setFormData({ ...formData, sentiment_match: e.target.value })
                    }
                    className="input"
                  >
                    <option value="">Any sentiment</option>
                    <option value="positive">Positive</option>
                    <option value="negative">Negative</option>
                    <option value="neutral">Neutral</option>
                  </select>
                </div>

                <div className="flex gap-4">
                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={formData.is_question_only}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          is_question_only: e.target.checked,
                        })
                      }
                      className="mr-2"
                    />
                    <span className="text-sm">Questions only</span>
                  </label>

                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={formData.use_ai_personalization}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          use_ai_personalization: e.target.checked,
                        })
                      }
                      className="mr-2"
                    />
                    <span className="text-sm">AI personalization</span>
                  </label>
                </div>
              </div>

              <div className="flex justify-end gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  {editingTemplate ? 'Update' : 'Create'}
                </button>
              </div>
            </form>
          </Dialog.Panel>
        </div>
      </Dialog>
    </div>
  )
}
