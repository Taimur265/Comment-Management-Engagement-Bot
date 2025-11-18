"""
Template schemas.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TemplateCreate(BaseModel):
    """Schema for creating a reply template."""
    name: str
    description: Optional[str] = None
    template_text: str
    keywords: Optional[List[str]] = None
    sentiment_match: Optional[str] = None
    is_question_only: bool = False
    use_ai_personalization: bool = True


class TemplateUpdate(BaseModel):
    """Schema for updating a template."""
    name: Optional[str] = None
    description: Optional[str] = None
    template_text: Optional[str] = None
    keywords: Optional[List[str]] = None
    sentiment_match: Optional[str] = None
    is_question_only: Optional[bool] = None
    use_ai_personalization: Optional[bool] = None
    is_active: Optional[bool] = None


class TemplateResponse(BaseModel):
    """Schema for template response."""
    id: int
    name: str
    description: Optional[str] = None
    template_text: str
    keywords: Optional[List[str]] = None
    sentiment_match: Optional[str] = None
    is_question_only: bool
    use_ai_personalization: bool
    times_used: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
