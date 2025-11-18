export interface User {
  id: number
  email: string
  username: string
  youtube_channel_id?: string
  created_at: string
}

export interface Video {
  id: number
  youtube_video_id: string
  title: string
  description?: string
  thumbnail_url?: string
  channel_id: string
  is_monitoring: boolean
  view_count: number
  like_count: number
  comment_count: number
  last_comment_fetch?: string
  created_at: string
}

export interface Comment {
  id: number
  youtube_comment_id: string
  text: string
  author_name: string
  author_channel_id?: string
  author_profile_image?: string
  is_verified: boolean
  is_channel_owner: boolean
  subscriber_count?: number
  sentiment_score?: number
  sentiment_label?: string
  toxicity_score?: number
  spam_score?: number
  status: string
  priority: string
  is_toxic: boolean
  is_spam: boolean
  is_question: boolean
  is_collaboration_request: boolean
  has_reply: boolean
  reply_text?: string
  replied_at?: string
  auto_replied: boolean
  like_count: number
  reply_count: number
  published_at: string
  created_at: string
  video_id: number
}

export interface Template {
  id: number
  name: string
  description?: string
  template_text: string
  keywords?: string[]
  sentiment_match?: string
  is_question_only: boolean
  use_ai_personalization: boolean
  times_used: number
  is_active: boolean
  created_at: string
}

export interface DashboardStats {
  total_comments_today: number
  pending_comments: number
  response_rate_today: number
  avg_sentiment_today: number
  comments_trend: Array<{ date: string; count: number }>
  sentiment_trend: Array<{ date: string; value: number }>
  response_rate_trend: Array<{ date: string; value: number }>
  recent_high_priority: Array<{
    id: number
    text: string
    author: string
    priority: string
  }>
  recent_toxic: Array<{
    id: number
    text: string
    author: string
    toxicity_score: number
  }>
}

export interface CommentsSummary {
  total_comments: number
  pending_comments: number
  replied_comments: number
  toxic_comments: number
  avg_sentiment: number
  response_rate: number
}
