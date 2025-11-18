"""
Auto-reply service for generating personalized responses.
"""
from typing import Optional, Dict, List
import re
import random

from app.models.template import ReplyTemplate
from app.models.comment import Comment


class AutoReplyService:
    """Service for generating auto-replies to comments."""

    def __init__(self):
        self.greeting_variations = [
            "Hey {author_name}! ",
            "Hi {author_name}! ",
            "Hello {author_name}! ",
            "Thanks for your comment, {author_name}! ",
            "{author_name}, ",
        ]

        self.closing_variations = [
            " Thanks for watching!",
            " Hope this helps!",
            " Let me know if you have more questions!",
            " Really appreciate your support!",
            "",
        ]

    def find_matching_template(
        self,
        comment: Comment,
        templates: List[ReplyTemplate]
    ) -> Optional[ReplyTemplate]:
        """Find the best matching template for a comment."""
        best_match = None
        best_score = 0

        for template in templates:
            if not template.is_active:
                continue

            score = self._calculate_match_score(comment, template)
            if score > best_score:
                best_score = score
                best_match = template

        # Only return if score is above threshold
        if best_score >= 0.3:
            return best_match
        return None

    def _calculate_match_score(self, comment: Comment, template: ReplyTemplate) -> float:
        """Calculate how well a template matches a comment."""
        score = 0.0
        text_lower = comment.text.lower()

        # Check keyword matches
        if template.keywords:
            keyword_matches = sum(1 for kw in template.keywords if kw.lower() in text_lower)
            if keyword_matches > 0:
                score += 0.4 * (keyword_matches / len(template.keywords))

        # Check sentiment match
        if template.sentiment_match:
            if comment.sentiment_label == template.sentiment_match:
                score += 0.2

        # Check question requirement
        if template.is_question_only:
            if comment.is_question:
                score += 0.3
            else:
                score -= 0.5  # Penalize non-questions when template requires question

        # Boost for exact keyword matches
        if template.keywords:
            for keyword in template.keywords:
                if keyword.lower() == text_lower.strip():
                    score += 0.5
                    break

        return score

    def generate_reply(
        self,
        comment: Comment,
        template: ReplyTemplate,
        video_title: str = "",
        channel_name: str = ""
    ) -> str:
        """Generate a personalized reply from template."""
        reply_text = template.template_text

        # Replace placeholders
        replacements = {
            "{author_name}": comment.author_name,
            "{video_title}": video_title,
            "{channel_name}": channel_name,
        }

        for placeholder, value in replacements.items():
            reply_text = reply_text.replace(placeholder, value)

        # Add personalization if enabled
        if template.use_ai_personalization:
            reply_text = self._personalize_reply(reply_text, comment)

        return reply_text.strip()

    def _personalize_reply(self, reply_text: str, comment: Comment) -> str:
        """Add AI personalization to reply."""
        # Add greeting if not present
        if not any(greeting.split()[0] in reply_text for greeting in ["Hey", "Hi", "Hello", "Thanks"]):
            greeting = random.choice(self.greeting_variations)
            reply_text = greeting.format(author_name=comment.author_name) + reply_text

        # Add closing if not present
        if not any(closing.strip() in reply_text for closing in self.closing_variations if closing):
            closing = random.choice(self.closing_variations)
            reply_text = reply_text + closing

        return reply_text

    def generate_default_reply(self, comment: Comment) -> str:
        """Generate a default reply when no template matches."""
        if comment.is_question:
            responses = [
                f"Great question, {comment.author_name}! I'll try to address this in a future video.",
                f"Thanks for asking, {comment.author_name}! Let me look into that.",
                f"Hi {comment.author_name}! That's a good point. I appreciate you bringing it up!",
            ]
        elif comment.sentiment_label == "positive":
            responses = [
                f"Thanks so much, {comment.author_name}! Really appreciate the support!",
                f"Thank you {comment.author_name}! Comments like yours keep me motivated!",
                f"Glad you enjoyed it, {comment.author_name}! More content coming soon!",
            ]
        elif comment.sentiment_label == "negative":
            responses = [
                f"Thanks for the feedback, {comment.author_name}. I'll take this into consideration.",
                f"I appreciate your honest thoughts, {comment.author_name}. Always looking to improve!",
            ]
        else:
            responses = [
                f"Thanks for watching and commenting, {comment.author_name}!",
                f"Appreciate you taking the time to comment, {comment.author_name}!",
            ]

        return random.choice(responses)


# Singleton instance
auto_reply_service = AutoReplyService()
