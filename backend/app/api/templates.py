"""
Reply template management API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.template import ReplyTemplate
from app.schemas.template import TemplateCreate, TemplateResponse, TemplateUpdate

router = APIRouter()


@router.get("/", response_model=List[TemplateResponse])
async def get_templates(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all reply templates."""
    result = await db.execute(
        select(ReplyTemplate).where(
            ReplyTemplate.user_id == int(user_id)
        ).order_by(ReplyTemplate.times_used.desc())
    )
    templates = result.scalars().all()
    return templates


@router.post("/", response_model=TemplateResponse)
async def create_template(
    template_data: TemplateCreate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new reply template."""
    template = ReplyTemplate(
        name=template_data.name,
        description=template_data.description,
        template_text=template_data.template_text,
        keywords=template_data.keywords,
        sentiment_match=template_data.sentiment_match,
        is_question_only=template_data.is_question_only,
        use_ai_personalization=template_data.use_ai_personalization,
        user_id=int(user_id)
    )

    db.add(template)
    await db.commit()
    await db.refresh(template)

    return template


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific template."""
    result = await db.execute(
        select(ReplyTemplate).where(
            ReplyTemplate.id == template_id,
            ReplyTemplate.user_id == int(user_id)
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    return template


@router.patch("/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: int,
    template_data: TemplateUpdate,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a template."""
    result = await db.execute(
        select(ReplyTemplate).where(
            ReplyTemplate.id == template_id,
            ReplyTemplate.user_id == int(user_id)
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    # Update fields
    update_fields = template_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(template, field, value)

    await db.commit()
    await db.refresh(template)

    return template


@router.delete("/{template_id}")
async def delete_template(
    template_id: int,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a template."""
    result = await db.execute(
        select(ReplyTemplate).where(
            ReplyTemplate.id == template_id,
            ReplyTemplate.user_id == int(user_id)
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    await db.delete(template)
    await db.commit()

    return {"message": "Template deleted successfully"}


@router.post("/defaults")
async def create_default_templates(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create default reply templates for a new user."""
    default_templates = [
        {
            "name": "Thank You - Positive",
            "description": "Thank viewers for positive comments",
            "template_text": "Thank you so much for your kind words! It really means a lot to hear this. {author_name}, your support keeps me motivated to create more content!",
            "keywords": ["great", "awesome", "love", "amazing", "best", "fantastic", "excellent"],
            "sentiment_match": "positive",
            "is_question_only": False
        },
        {
            "name": "Answer Questions",
            "description": "Generic response to questions",
            "template_text": "Great question, {author_name}! I'll definitely consider covering this topic in more detail in a future video. Stay tuned!",
            "keywords": ["how", "what", "why", "when", "where", "explain", "tutorial"],
            "sentiment_match": None,
            "is_question_only": True
        },
        {
            "name": "Collaboration Interest",
            "description": "Response to collaboration requests",
            "template_text": "Hi {author_name}! Thanks for reaching out about collaboration. Please send me an email with more details about your proposal, and I'll get back to you as soon as possible!",
            "keywords": ["collab", "collaboration", "partner", "work together", "business"],
            "sentiment_match": None,
            "is_question_only": False
        },
        {
            "name": "Subscribe Reminder",
            "description": "Encourage subscription",
            "template_text": "Thanks for watching, {author_name}! If you enjoyed this video, don't forget to subscribe and hit the bell icon to stay updated on new content!",
            "keywords": ["first", "new here", "found you", "discovered"],
            "sentiment_match": None,
            "is_question_only": False
        },
        {
            "name": "Constructive Feedback",
            "description": "Response to constructive criticism",
            "template_text": "Thanks for the feedback, {author_name}! I really appreciate you taking the time to share your thoughts. I'll definitely take this into consideration for future videos.",
            "keywords": ["suggest", "could be better", "improve", "feedback", "criticism"],
            "sentiment_match": "negative",
            "is_question_only": False
        }
    ]

    created = 0
    for template_data in default_templates:
        template = ReplyTemplate(
            user_id=int(user_id),
            **template_data
        )
        db.add(template)
        created += 1

    await db.commit()

    return {"message": f"Created {created} default templates"}
