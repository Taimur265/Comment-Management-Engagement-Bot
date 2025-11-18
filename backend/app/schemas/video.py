"""
Video schemas.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class VideoCreate(BaseModel):
    """Schema for adding a video to monitor."""
    youtube_video_id: str


class VideoUpdate(BaseModel):
    """Schema for updating video settings."""
    is_monitoring: Optional[bool] = None


class VideoResponse(BaseModel):
    """Schema for video response."""
    id: int
    youtube_video_id: str
    title: str
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    channel_id: str
    is_monitoring: bool
    view_count: int
    like_count: int
    comment_count: int
    last_comment_fetch: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class VideoStats(BaseModel):
    """Schema for video statistics."""
    total_comments: int
    pending_comments: int
    replied_comments: int
    hidden_comments: int
    avg_sentiment: float
    response_rate: float
