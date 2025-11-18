"""
Video management API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.video import Video
from app.models.user import User
from app.schemas.video import VideoCreate, VideoResponse, VideoUpdate
from app.services.youtube import youtube_service

router = APIRouter()


@router.get("/", response_model=List[VideoResponse])
async def get_videos(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all videos for the current user."""
    result = await db.execute(
        select(Video).where(Video.user_id == int(user_id)).order_by(Video.created_at.desc())
    )
    videos = result.scalars().all()
    return videos


@router.post("/", response_model=VideoResponse)
async def add_video(
    video_data: VideoCreate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add a video to monitor."""
    # Check if video already exists
    result = await db.execute(
        select(Video).where(Video.youtube_video_id == video_data.youtube_video_id)
    )
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Video already being monitored"
        )

    # Get video details from YouTube
    video_details = await youtube_service.get_video_details(video_data.youtube_video_id)

    if not video_details:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found on YouTube"
        )

    # Create video record
    video = Video(
        youtube_video_id=video_data.youtube_video_id,
        title=video_details["title"],
        description=video_details["description"],
        thumbnail_url=video_details["thumbnail_url"],
        channel_id=video_details["channel_id"],
        view_count=video_details["view_count"],
        like_count=video_details["like_count"],
        comment_count=video_details["comment_count"],
        user_id=int(user_id)
    )

    db.add(video)
    await db.commit()
    await db.refresh(video)

    return video


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific video."""
    result = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.user_id == int(user_id)
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    return video


@router.patch("/{video_id}", response_model=VideoResponse)
async def update_video(
    video_id: int,
    video_data: VideoUpdate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update video settings."""
    result = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.user_id == int(user_id)
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    if video_data.is_monitoring is not None:
        video.is_monitoring = video_data.is_monitoring

    await db.commit()
    await db.refresh(video)

    return video


@router.delete("/{video_id}")
async def delete_video(
    video_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a video and its comments."""
    result = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.user_id == int(user_id)
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    await db.delete(video)
    await db.commit()

    return {"message": "Video deleted successfully"}


@router.post("/{video_id}/fetch-comments")
async def fetch_video_comments(
    video_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Fetch and process new comments for a video."""
    from app.services.sentiment import sentiment_analyzer
    from app.services.toxic_detector import toxic_detector
    from app.models.comment import Comment, CommentStatus, CommentPriority
    from datetime import datetime

    result = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.user_id == int(user_id)
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    # Fetch comments from YouTube
    comments_data = await youtube_service.get_video_comments(video.youtube_video_id)
    new_comments = 0

    for comment_data in comments_data["comments"]:
        # Check if comment already exists
        result = await db.execute(
            select(Comment).where(
                Comment.youtube_comment_id == comment_data["youtube_comment_id"]
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            continue

        # Analyze comment
        sentiment = sentiment_analyzer.analyze(comment_data["text"])
        toxic = toxic_detector.analyze(comment_data["text"])
        spam = toxic_detector.detect_spam(comment_data["text"])
        is_question = sentiment_analyzer.is_question(comment_data["text"])
        is_collab = sentiment_analyzer.detect_collaboration_request(comment_data["text"])

        # Determine priority
        priority = CommentPriority.NORMAL
        if is_collab:
            priority = CommentPriority.HIGH
        elif toxic["is_toxic"] or spam["is_spam"]:
            priority = CommentPriority.LOW
        elif is_question:
            priority = CommentPriority.HIGH

        # Create comment
        comment = Comment(
            youtube_comment_id=comment_data["youtube_comment_id"],
            text=comment_data["text"],
            author_name=comment_data["author_name"],
            author_channel_id=comment_data.get("author_channel_id"),
            author_profile_image=comment_data.get("author_profile_image"),
            sentiment_score=sentiment["score"],
            sentiment_label=sentiment["label"],
            toxicity_score=toxic["toxicity_score"],
            spam_score=spam["spam_score"],
            is_toxic=toxic["is_toxic"],
            is_spam=spam["is_spam"],
            is_question=is_question,
            is_collaboration_request=is_collab,
            priority=priority,
            like_count=comment_data.get("like_count", 0),
            reply_count=comment_data.get("reply_count", 0),
            published_at=datetime.fromisoformat(comment_data["published_at"].replace("Z", "+00:00")),
            video_id=video.id
        )

        # Auto-hide toxic/spam comments
        if toxic["is_toxic"] or spam["is_spam"]:
            comment.status = CommentStatus.HIDDEN

        db.add(comment)
        new_comments += 1

    video.last_comment_fetch = datetime.utcnow()
    await db.commit()

    return {"message": f"Fetched {new_comments} new comments"}
