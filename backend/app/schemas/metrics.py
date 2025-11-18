"""
Metrics schemas.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class MetricsResponse(BaseModel):
    """Schema for daily metrics response."""
    id: int
    date: date
    video_id: int

    total_comments: int
    new_comments: int
    replied_comments: int
    auto_replied_comments: int

    response_rate: float
    avg_response_time_minutes: Optional[float] = None

    positive_comments: int
    negative_comments: int
    neutral_comments: int
    avg_sentiment_score: float

    toxic_comments: int
    spam_comments: int
    hidden_comments: int

    high_priority_comments: int
    verified_user_comments: int
    collaboration_requests: int

    class Config:
        from_attributes = True


class MetricsSummary(BaseModel):
    """Schema for aggregated metrics summary."""
    period_start: date
    period_end: date

    total_videos: int
    total_comments: int
    total_replies: int
    overall_response_rate: float
    avg_response_time: Optional[float] = None

    sentiment_distribution: dict  # {positive: x, negative: y, neutral: z}
    toxic_comment_rate: float
    spam_comment_rate: float

    top_performing_videos: List[dict]
    priority_breakdown: dict


class TrendData(BaseModel):
    """Schema for trend data over time."""
    dates: List[date]
    values: List[float]
    metric_name: str


class DashboardStats(BaseModel):
    """Schema for dashboard statistics."""
    total_comments_today: int
    pending_comments: int
    response_rate_today: float
    avg_sentiment_today: float

    comments_trend: List[dict]
    sentiment_trend: List[dict]
    response_rate_trend: List[dict]

    recent_high_priority: List[dict]
    recent_toxic: List[dict]
