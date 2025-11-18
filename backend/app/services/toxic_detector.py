"""
Toxic and spam content detection service.
"""
from detoxify import Detoxify
from typing import Dict
import re

from app.core.config import settings


class ToxicDetector:
    """Service for detecting toxic and spam content."""

    def __init__(self):
        self._model = None

    def _load_model(self):
        """Lazy load the toxicity model."""
        if self._model is None:
            self._model = Detoxify('original')

    def analyze(self, text: str) -> Dict:
        """
        Analyze text for toxicity.

        Returns:
            dict with toxicity scores for various categories
        """
        self._load_model()

        try:
            results = self._model.predict(text)

            # Get overall toxicity score
            toxicity_score = results.get('toxicity', 0.0)

            return {
                "toxicity_score": round(toxicity_score, 3),
                "is_toxic": toxicity_score >= settings.TOXIC_THRESHOLD,
                "details": {
                    "severe_toxicity": round(results.get('severe_toxicity', 0.0), 3),
                    "obscene": round(results.get('obscene', 0.0), 3),
                    "threat": round(results.get('threat', 0.0), 3),
                    "insult": round(results.get('insult', 0.0), 3),
                    "identity_attack": round(results.get('identity_attack', 0.0), 3),
                }
            }
        except Exception as e:
            return {
                "toxicity_score": 0.0,
                "is_toxic": False,
                "error": str(e)
            }

    def detect_spam(self, text: str) -> Dict:
        """
        Detect if text is spam.

        Returns:
            dict with spam score and indicators
        """
        spam_score = 0.0
        indicators = []

        text_lower = text.lower()

        # Check for spam patterns
        spam_patterns = {
            "excessive_caps": (len(re.findall(r'[A-Z]', text)) / max(len(text), 1) > 0.5, 0.2),
            "repeated_chars": (bool(re.search(r'(.)\1{4,}', text)), 0.15),
            "url_heavy": (len(re.findall(r'http\S+|www\S+', text)) > 2, 0.25),
            "promo_keywords": (any(kw in text_lower for kw in [
                'subscribe', 'check out my', 'visit my', 'free', 'giveaway',
                'click here', 'link in bio', 'sub4sub', 'follow me'
            ]), 0.3),
            "emoji_spam": (len(re.findall(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF]', text)) > 10, 0.1),
            "repeated_words": (self._has_repeated_words(text), 0.15),
            "generic_comment": (text_lower.strip() in [
                'nice', 'cool', 'great', 'awesome', 'first', 'hi', 'hello',
                'good video', 'nice video', 'great video'
            ], 0.1),
        }

        for pattern_name, (is_match, weight) in spam_patterns.items():
            if is_match:
                spam_score += weight
                indicators.append(pattern_name)

        spam_score = min(spam_score, 1.0)

        return {
            "spam_score": round(spam_score, 3),
            "is_spam": spam_score >= settings.SPAM_THRESHOLD,
            "indicators": indicators
        }

    def _has_repeated_words(self, text: str) -> bool:
        """Check for excessive word repetition."""
        words = text.lower().split()
        if len(words) < 3:
            return False

        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1

        # Check if any word appears more than 30% of the time
        for count in word_counts.values():
            if count / len(words) > 0.3 and count > 2:
                return True
        return False


# Singleton instance
toxic_detector = ToxicDetector()
