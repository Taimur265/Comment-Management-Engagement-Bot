"""
Engagement metrics API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import List, Optional
from datetime import date, datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.metrics import EngagementMetric
from app.models.comment import Comment, CommentStatus
from app.models.video import Video
from app.schemas.metrics import MetricsResponse, MetricsSummary, DashboardStats

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard statistics."""
    today = date.today()
    week_ago = today - timedelta(days=7)

    # Today's comments
    today_comments = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            func.date(Comment.created_at) == today
        )
    )
    total_today = today_comments.scalar() or 0

    # Pending comments
    pending = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.status == CommentStatus.PENDING
        )
    )
    pending_count = pending.scalar() or 0

    # Today's response rate
    replied_today = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            func.date(Comment.created_at) == today,
            Comment.has_reply == True
        )
    )
    replied_count = replied_today.scalar() or 0
    response_rate = (replied_count / total_today * 100) if total_today > 0 else 0

    # Today's sentiment
    sentiment_today = await db.execute(
        select(func.avg(Comment.sentiment_score)).join(Video).where(
            Video.user_id == int(user_id),
            func.date(Comment.created_at) == today
        )
    )
    avg_sentiment = sentiment_today.scalar() or 0

    # Comments trend (last 7 days)
    comments_trend = []
    for i in range(7):
        day = today - timedelta(days=6-i)
        count = await db.execute(
            select(func.count(Comment.id)).join(Video).where(
                Video.user_id == int(user_id),
                func.date(Comment.created_at) == day
            )
        )
        comments_trend.append({
            "date": day.isoformat(),
            "count": count.scalar() or 0
        })

    # Sentiment trend (last 7 days)
    sentiment_trend = []
    for i in range(7):
        day = today - timedelta(days=6-i)
        avg = await db.execute(
            select(func.avg(Comment.sentiment_score)).join(Video).where(
                Video.user_id == int(user_id),
                func.date(Comment.created_at) == day
            )
        )
        sentiment_trend.append({
            "date": day.isoformat(),
            "value": round(avg.scalar() or 0, 3)
        })

    # Response rate trend
    response_trend = []
    for i in range(7):
        day = today - timedelta(days=6-i)
        total = await db.execute(
            select(func.count(Comment.id)).join(Video).where(
                Video.user_id == int(user_id),
                func.date(Comment.created_at) == day
            )
        )
        replied = await db.execute(
            select(func.count(Comment.id)).join(Video).where(
                Video.user_id == int(user_id),
                func.date(Comment.created_at) == day,
                Comment.has_reply == True
            )
        )
        total_count = total.scalar() or 0
        replied_count = replied.scalar() or 0
        rate = (replied_count / total_count * 100) if total_count > 0 else 0
        response_trend.append({
            "date": day.isoformat(),
            "value": round(rate, 1)
        })

    # Recent high priority
    high_priority = await db.execute(
        select(Comment).join(Video).where(
            Video.user_id == int(user_id),
            Comment.priority.in_(["high", "urgent"]),
            Comment.status == CommentStatus.PENDING
        ).order_by(Comment.published_at.desc()).limit(5)
    )
    recent_priority = [
        {
            "id": c.id,
            "text": c.text[:100],
            "author": c.author_name,
            "priority": c.priority.value if hasattr(c.priority, 'value') else c.priority
        }
        for c in high_priority.scalars().all()
    ]

    # Recent toxic
    toxic = await db.execute(
        select(Comment).join(Video).where(
            Video.user_id == int(user_id),
            Comment.is_toxic == True
        ).order_by(Comment.published_at.desc()).limit(5)
    )
    recent_toxic = [
        {
            "id": c.id,
            "text": c.text[:100],
            "author": c.author_name,
            "toxicity_score": c.toxicity_score
        }
        for c in toxic.scalars().all()
    ]

    return DashboardStats(
        total_comments_today=total_today,
        pending_comments=pending_count,
        response_rate_today=round(response_rate, 1),
        avg_sentiment_today=round(avg_sentiment, 3),
        comments_trend=comments_trend,
        sentiment_trend=sentiment_trend,
        response_rate_trend=response_trend,
        recent_high_priority=recent_priority,
        recent_toxic=recent_toxic
    )


@router.get("/video/{video_id}")
async def get_video_metrics(
    video_id: int,
    days: int = Query(30, ge=1, le=365),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get metrics for a specific video."""
    # Verify video ownership
    video = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.user_id == int(user_id)
        )
    )
    if not video.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Video not found")

    start_date = date.today() - timedelta(days=days)

    # Get metrics over time
    result = await db.execute(
        select(EngagementMetric).where(
            EngagementMetric.video_id == video_id,
            EngagementMetric.date >= start_date
        ).order_by(EngagementMetric.date)
    )
    metrics = result.scalars().all()

    # Calculate aggregates
    total_comments = await db.execute(
        select(func.count(Comment.id)).where(Comment.video_id == video_id)
    )

    sentiment_dist = await db.execute(
        select(
            Comment.sentiment_label,
            func.count(Comment.id)
        ).where(Comment.video_id == video_id).group_by(Comment.sentiment_label)
    )

    return {
        "video_id": video_id,
        "period_days": days,
        "total_comments": total_comments.scalar() or 0,
        "daily_metrics": [MetricsResponse.model_validate(m) for m in metrics],
        "sentiment_distribution": dict(sentiment_dist.all())
    }


@router.get("/summary")
async def get_metrics_summary(
    days: int = Query(30, ge=1, le=365),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get overall metrics summary."""
    start_date = date.today() - timedelta(days=days)
    today = date.today()

    # Total videos
    videos = await db.execute(
        select(func.count(Video.id)).where(Video.user_id == int(user_id))
    )
    total_videos = videos.scalar() or 0

    # Total comments in period
    comments = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.created_at >= datetime.combine(start_date, datetime.min.time())
        )
    )
    total_comments = comments.scalar() or 0

    # Total replies
    replies = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.has_reply == True,
            Comment.created_at >= datetime.combine(start_date, datetime.min.time())
        )
    )
    total_replies = replies.scalar() or 0

    # Response rate
    response_rate = (total_replies / total_comments * 100) if total_comments > 0 else 0

    # Sentiment distribution
    sentiment = await db.execute(
        select(
            Comment.sentiment_label,
            func.count(Comment.id)
        ).join(Video).where(
            Video.user_id == int(user_id),
            Comment.created_at >= datetime.combine(start_date, datetime.min.time())
        ).group_by(Comment.sentiment_label)
    )
    sentiment_dist = dict(sentiment.all())

    # Toxic rate
    toxic = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.is_toxic == True,
            Comment.created_at >= datetime.combine(start_date, datetime.min.time())
        )
    )
    toxic_count = toxic.scalar() or 0
    toxic_rate = (toxic_count / total_comments * 100) if total_comments > 0 else 0

    # Spam rate
    spam = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.is_spam == True,
            Comment.created_at >= datetime.combine(start_date, datetime.min.time())
        )
    )
    spam_count = spam.scalar() or 0
    spam_rate = (spam_count / total_comments * 100) if total_comments > 0 else 0

    return MetricsSummary(
        period_start=start_date,
        period_end=today,
        total_videos=total_videos,
        total_comments=total_comments,
        total_replies=total_replies,
        overall_response_rate=round(response_rate, 1),
        avg_response_time=None,
        sentiment_distribution=sentiment_dist,
        toxic_comment_rate=round(toxic_rate, 2),
        spam_comment_rate=round(spam_rate, 2),
        top_performing_videos=[],
        priority_breakdown={}
    )
