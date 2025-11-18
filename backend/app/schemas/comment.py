"""
Comment schemas.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CommentStatusEnum(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    HIDDEN = "hidden"
    REPLIED = "replied"
    FLAGGED = "flagged"


class CommentPriorityEnum(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class CommentResponse(BaseModel):
    """Schema for comment response."""
    id: int
    youtube_comment_id: str
    text: str
    author_name: str
    author_channel_id: Optional[str] = None
    author_profile_image: Optional[str] = None
    is_verified: bool
    is_channel_owner: bool
    subscriber_count: Optional[int] = None

    sentiment_score: Optional[float] = None
    sentiment_label: Optional[str] = None
    toxicity_score: Optional[float] = None
    spam_score: Optional[float] = None

    status: str
    priority: str
    is_toxic: bool
    is_spam: bool
    is_question: bool
    is_collaboration_request: bool

    has_reply: bool
    reply_text: Optional[str] = None
    replied_at: Optional[datetime] = None
    auto_replied: bool

    like_count: int
    reply_count: int
    published_at: datetime
    created_at: datetime

    video_id: int

    class Config:
        from_attributes = True


class CommentUpdate(BaseModel):
    """Schema for updating a comment."""
    status: Optional[CommentStatusEnum] = None
    priority: Optional[CommentPriorityEnum] = None
    reply_text: Optional[str] = None


class CommentFilter(BaseModel):
    """Schema for filtering comments."""
    video_id: Optional[int] = None
    status: Optional[CommentStatusEnum] = None
    priority: Optional[CommentPriorityEnum] = None
    sentiment: Optional[str] = None
    is_toxic: Optional[bool] = None
    is_spam: Optional[bool] = None
    is_question: Optional[bool] = None
    is_verified: Optional[bool] = None
    has_reply: Optional[bool] = None
    search: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


class CommentAnalysis(BaseModel):
    """Schema for comment analysis results."""
    sentiment_score: float
    sentiment_label: str
    toxicity_score: float
    is_toxic: bool
    spam_score: float
    is_spam: bool
    is_question: bool
    is_collaboration_request: bool


class BulkActionRequest(BaseModel):
    """Schema for bulk actions on comments."""
    comment_ids: List[int]
    action: str  # 'approve', 'hide', 'delete', 'mark_replied', 'set_priority'
    value: Optional[str] = None  # For actions that need a value


class ReplyRequest(BaseModel):
    """Schema for posting a reply."""
    reply_text: str
    use_template: Optional[int] = None  # Template ID
