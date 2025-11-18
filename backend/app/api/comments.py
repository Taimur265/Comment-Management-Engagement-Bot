"""
Comment management API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.comment import Comment, CommentStatus, CommentPriority
from app.models.video import Video
from app.models.user import User
from app.schemas.comment import CommentResponse, CommentUpdate, ReplyRequest
from app.services.youtube import youtube_service

router = APIRouter()


@router.get("/", response_model=List[CommentResponse])
async def get_comments(
    video_id: Optional[int] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    sentiment: Optional[str] = None,
    is_toxic: Optional[bool] = None,
    is_spam: Optional[bool] = None,
    is_question: Optional[bool] = None,
    has_reply: Optional[bool] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comments with filtering."""
    # Build query
    query = select(Comment).join(Video).where(Video.user_id == int(user_id))

    # Apply filters
    if video_id:
        query = query.where(Comment.video_id == video_id)
    if status:
        query = query.where(Comment.status == status)
    if priority:
        query = query.where(Comment.priority == priority)
    if sentiment:
        query = query.where(Comment.sentiment_label == sentiment)
    if is_toxic is not None:
        query = query.where(Comment.is_toxic == is_toxic)
    if is_spam is not None:
        query = query.where(Comment.is_spam == is_spam)
    if is_question is not None:
        query = query.where(Comment.is_question == is_question)
    if has_reply is not None:
        query = query.where(Comment.has_reply == has_reply)
    if search:
        query = query.where(
            or_(
                Comment.text.ilike(f"%{search}%"),
                Comment.author_name.ilike(f"%{search}%")
            )
        )

    # Order by priority and date
    query = query.order_by(
        Comment.priority.desc(),
        Comment.published_at.desc()
    ).offset(skip).limit(limit)

    result = await db.execute(query)
    comments = result.scalars().all()

    return comments


@router.get("/priority-inbox", response_model=List[CommentResponse])
async def get_priority_inbox(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get high-priority comments (verified users, collaborations, questions)."""
    query = select(Comment).join(Video).where(
        Video.user_id == int(user_id),
        or_(
            Comment.priority.in_([CommentPriority.HIGH, CommentPriority.URGENT]),
            Comment.is_verified == True,
            Comment.is_collaboration_request == True
        ),
        Comment.status == CommentStatus.PENDING
    ).order_by(
        Comment.priority.desc(),
        Comment.published_at.desc()
    ).offset(skip).limit(limit)

    result = await db.execute(query)
    comments = result.scalars().all()

    return comments


@router.get("/{comment_id}", response_model=CommentResponse)
async def get_comment(
    comment_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific comment."""
    result = await db.execute(
        select(Comment).join(Video).where(
            Comment.id == comment_id,
            Video.user_id == int(user_id)
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    return comment


@router.patch("/{comment_id}", response_model=CommentResponse)
async def update_comment(
    comment_id: int,
    update_data: CommentUpdate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update comment status or priority."""
    result = await db.execute(
        select(Comment).join(Video).where(
            Comment.id == comment_id,
            Video.user_id == int(user_id)
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    if update_data.status:
        comment.status = update_data.status
    if update_data.priority:
        comment.priority = update_data.priority
    if update_data.reply_text:
        comment.reply_text = update_data.reply_text
        comment.has_reply = True
        comment.replied_at = datetime.utcnow()
        comment.status = CommentStatus.REPLIED

    await db.commit()
    await db.refresh(comment)

    return comment


@router.post("/{comment_id}/reply")
async def reply_to_comment(
    comment_id: int,
    reply_data: ReplyRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Post a reply to a comment on YouTube."""
    # Get comment and user
    result = await db.execute(
        select(Comment).join(Video).where(
            Comment.id == comment_id,
            Video.user_id == int(user_id)
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    # Get user's YouTube token
    user_result = await db.execute(select(User).where(User.id == int(user_id)))
    user = user_result.scalar_one_or_none()

    if not user or not user.youtube_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="YouTube account not connected"
        )

    # Post reply to YouTube
    try:
        await youtube_service.post_comment_reply(
            user.youtube_access_token,
            comment.youtube_comment_id,
            reply_data.reply_text
        )

        # Update comment in database
        comment.reply_text = reply_data.reply_text
        comment.has_reply = True
        comment.replied_at = datetime.utcnow()
        comment.status = CommentStatus.REPLIED
        comment.auto_replied = False

        await db.commit()

        return {"message": "Reply posted successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to post reply: {str(e)}"
        )


@router.post("/{comment_id}/hide")
async def hide_comment(
    comment_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Hide a comment on YouTube."""
    result = await db.execute(
        select(Comment).join(Video).where(
            Comment.id == comment_id,
            Video.user_id == int(user_id)
        )
    )
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    # Get user's YouTube token
    user_result = await db.execute(select(User).where(User.id == int(user_id)))
    user = user_result.scalar_one_or_none()

    if user and user.youtube_access_token:
        try:
            await youtube_service.set_moderation_status(
                user.youtube_access_token,
                comment.youtube_comment_id,
                "heldForReview"
            )
        except Exception:
            pass  # Continue even if YouTube moderation fails

    comment.status = CommentStatus.HIDDEN
    await db.commit()

    return {"message": "Comment hidden"}


@router.get("/stats/summary")
async def get_comments_summary(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comment statistics summary."""
    # Total comments
    total_result = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id)
        )
    )
    total = total_result.scalar()

    # Pending comments
    pending_result = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.status == CommentStatus.PENDING
        )
    )
    pending = pending_result.scalar()

    # Replied comments
    replied_result = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.has_reply == True
        )
    )
    replied = replied_result.scalar()

    # Toxic comments
    toxic_result = await db.execute(
        select(func.count(Comment.id)).join(Video).where(
            Video.user_id == int(user_id),
            Comment.is_toxic == True
        )
    )
    toxic = toxic_result.scalar()

    # Average sentiment
    sentiment_result = await db.execute(
        select(func.avg(Comment.sentiment_score)).join(Video).where(
            Video.user_id == int(user_id)
        )
    )
    avg_sentiment = sentiment_result.scalar() or 0

    return {
        "total_comments": total,
        "pending_comments": pending,
        "replied_comments": replied,
        "toxic_comments": toxic,
        "avg_sentiment": round(avg_sentiment, 3),
        "response_rate": round((replied / total * 100) if total > 0 else 0, 1)
    }
