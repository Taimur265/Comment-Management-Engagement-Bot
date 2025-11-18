"""
Bulk actions API endpoints for comment management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.comment import Comment, CommentStatus, CommentPriority
from app.models.video import Video
from app.models.user import User
from app.schemas.comment import BulkActionRequest
from app.services.youtube import youtube_service

router = APIRouter()


@router.post("/action")
async def bulk_action(
    request: BulkActionRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Perform bulk action on multiple comments."""
    if not request.comment_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No comments specified"
        )

    # Verify all comments belong to user
    result = await db.execute(
        select(Comment).join(Video).where(
            Comment.id.in_(request.comment_ids),
            Video.user_id == int(user_id)
        )
    )
    comments = result.scalars().all()

    if len(comments) != len(request.comment_ids):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Some comments not found or not authorized"
        )

    processed = 0
    errors = []

    for comment in comments:
        try:
            if request.action == "approve":
                comment.status = CommentStatus.APPROVED

            elif request.action == "hide":
                comment.status = CommentStatus.HIDDEN

            elif request.action == "flag":
                comment.status = CommentStatus.FLAGGED

            elif request.action == "set_priority":
                if request.value and request.value in [p.value for p in CommentPriority]:
                    comment.priority = request.value
                else:
                    errors.append(f"Invalid priority value for comment {comment.id}")
                    continue

            elif request.action == "mark_replied":
                comment.has_reply = True
                comment.status = CommentStatus.REPLIED
                comment.replied_at = datetime.utcnow()

            elif request.action == "mark_pending":
                comment.status = CommentStatus.PENDING
                comment.has_reply = False
                comment.reply_text = None

            else:
                errors.append(f"Unknown action: {request.action}")
                continue

            processed += 1

        except Exception as e:
            errors.append(f"Error processing comment {comment.id}: {str(e)}")

    await db.commit()

    return {
        "processed": processed,
        "total": len(request.comment_ids),
        "errors": errors if errors else None
    }


@router.post("/hide-toxic")
async def bulk_hide_toxic(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Hide all toxic comments."""
    result = await db.execute(
        update(Comment).where(
            Comment.video_id.in_(
                select(Video.id).where(Video.user_id == int(user_id))
            ),
            Comment.is_toxic == True,
            Comment.status != CommentStatus.HIDDEN
        ).values(status=CommentStatus.HIDDEN)
    )

    await db.commit()

    return {"hidden": result.rowcount}


@router.post("/hide-spam")
async def bulk_hide_spam(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Hide all spam comments."""
    result = await db.execute(
        update(Comment).where(
            Comment.video_id.in_(
                select(Video.id).where(Video.user_id == int(user_id))
            ),
            Comment.is_spam == True,
            Comment.status != CommentStatus.HIDDEN
        ).values(status=CommentStatus.HIDDEN)
    )

    await db.commit()

    return {"hidden": result.rowcount}


@router.post("/approve-pending")
async def bulk_approve_pending(
    video_id: int = None,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Approve all pending non-toxic, non-spam comments."""
    query = update(Comment).where(
        Comment.video_id.in_(
            select(Video.id).where(Video.user_id == int(user_id))
        ),
        Comment.status == CommentStatus.PENDING,
        Comment.is_toxic == False,
        Comment.is_spam == False
    ).values(status=CommentStatus.APPROVED)

    if video_id:
        query = update(Comment).where(
            Comment.video_id == video_id,
            Comment.status == CommentStatus.PENDING,
            Comment.is_toxic == False,
            Comment.is_spam == False
        ).values(status=CommentStatus.APPROVED)

    result = await db.execute(query)
    await db.commit()

    return {"approved": result.rowcount}


@router.post("/auto-reply")
async def bulk_auto_reply(
    video_id: int = None,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Auto-reply to pending questions using templates."""
    from app.models.template import ReplyTemplate
    from app.services.auto_reply import auto_reply_service

    # Get user
    user_result = await db.execute(select(User).where(User.id == int(user_id)))
    user = user_result.scalar_one_or_none()

    if not user or not user.youtube_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="YouTube account not connected"
        )

    # Get templates
    templates_result = await db.execute(
        select(ReplyTemplate).where(
            ReplyTemplate.user_id == int(user_id),
            ReplyTemplate.is_active == True
        )
    )
    templates = templates_result.scalars().all()

    if not templates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active templates found"
        )

    # Get pending comments
    query = select(Comment).join(Video).where(
        Video.user_id == int(user_id),
        Comment.status == CommentStatus.PENDING,
        Comment.has_reply == False,
        Comment.is_toxic == False,
        Comment.is_spam == False
    )

    if video_id:
        query = query.where(Comment.video_id == video_id)

    result = await db.execute(query.limit(50))  # Limit to avoid rate limits
    comments = result.scalars().all()

    replied = 0
    errors = []

    for comment in comments:
        # Find matching template
        template = auto_reply_service.find_matching_template(comment, templates)

        if not template:
            continue

        # Get video title
        video_result = await db.execute(
            select(Video).where(Video.id == comment.video_id)
        )
        video = video_result.scalar_one_or_none()
        video_title = video.title if video else ""

        # Generate reply
        reply_text = auto_reply_service.generate_reply(
            comment, template, video_title, ""
        )

        try:
            # Post to YouTube
            await youtube_service.post_comment_reply(
                user.youtube_access_token,
                comment.youtube_comment_id,
                reply_text
            )

            # Update comment
            comment.reply_text = reply_text
            comment.has_reply = True
            comment.replied_at = datetime.utcnow()
            comment.status = CommentStatus.REPLIED
            comment.auto_replied = True

            # Update template usage
            template.times_used += 1

            replied += 1

        except Exception as e:
            errors.append(f"Failed to reply to {comment.id}: {str(e)}")

    await db.commit()

    return {
        "replied": replied,
        "total_processed": len(comments),
        "errors": errors if errors else None
    }


@router.post("/prioritize-verified")
async def bulk_prioritize_verified(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Set high priority for all verified user comments."""
    result = await db.execute(
        update(Comment).where(
            Comment.video_id.in_(
                select(Video.id).where(Video.user_id == int(user_id))
            ),
            Comment.is_verified == True,
            Comment.priority != CommentPriority.HIGH,
            Comment.priority != CommentPriority.URGENT
        ).values(priority=CommentPriority.HIGH)
    )

    await db.commit()

    return {"updated": result.rowcount}
