"""
Sentiment analysis service using transformers.
"""
from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
from typing import Dict, Tuple
import re

from app.core.config import settings


class SentimentAnalyzer:
    """Sentiment analysis service."""

    def __init__(self):
        self._model = None
        self._tokenizer = None
        self._pipeline = None

    def _load_model(self):
        """Lazy load the sentiment model."""
        if self._pipeline is None:
            try:
                self._pipeline = pipeline(
                    "sentiment-analysis",
                    model=settings.SENTIMENT_MODEL,
                    tokenizer=settings.SENTIMENT_MODEL,
                    max_length=512,
                    truncation=True
                )
            except Exception as e:
                # Fallback to a simpler model if the main one fails
                self._pipeline = pipeline(
                    "sentiment-analysis",
                    model="distilbert-base-uncased-finetuned-sst-2-english",
                    max_length=512,
                    truncation=True
                )

    def analyze(self, text: str) -> Dict:
        """
        Analyze sentiment of text.

        Returns:
            dict with score (-1 to 1) and label (positive, negative, neutral)
        """
        self._load_model()

        # Clean text
        cleaned_text = self._clean_text(text)

        if not cleaned_text:
            return {"score": 0.0, "label": "neutral"}

        try:
            result = self._pipeline(cleaned_text[:512])[0]

            # Convert to standardized format
            label = result["label"].lower()
            score = result["score"]

            # Map to -1 to 1 scale
            if "negative" in label or "neg" in label:
                sentiment_score = -score
                sentiment_label = "negative"
            elif "positive" in label or "pos" in label:
                sentiment_score = score
                sentiment_label = "positive"
            else:
                sentiment_score = 0.0
                sentiment_label = "neutral"

            return {
                "score": round(sentiment_score, 3),
                "label": sentiment_label
            }
        except Exception as e:
            return {"score": 0.0, "label": "neutral", "error": str(e)}

    def _clean_text(self, text: str) -> str:
        """Clean text for analysis."""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        # Remove excessive whitespace
        text = ' '.join(text.split())
        return text.strip()

    def is_question(self, text: str) -> bool:
        """Check if text is a question."""
        question_patterns = [
            r'\?',
            r'^(what|how|why|when|where|who|which|can|could|would|should|is|are|do|does|did)\b',
            r'\b(help|explain|tell me|wondering|curious)\b'
        ]

        text_lower = text.lower().strip()
        for pattern in question_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False

    def detect_collaboration_request(self, text: str) -> bool:
        """Detect if comment is a collaboration request."""
        collab_keywords = [
            'collab', 'collaboration', 'partner', 'sponsorship',
            'business inquiry', 'work together', 'feature',
            'promotion', 'sponsor', 'affiliate', 'brand deal',
            'let\'s connect', 'dm me', 'email me', 'contact'
        ]

        text_lower = text.lower()
        return any(keyword in text_lower for keyword in collab_keywords)


# Singleton instance
sentiment_analyzer = SentimentAnalyzer()
