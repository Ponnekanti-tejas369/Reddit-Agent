from typing import List, Dict
from src.utils.logging import get_logger
from textblob import TextBlob

logger = get_logger(__name__)

class SentimentAnalyzer:
    def analyze(self, texts: List[str]) -> List[Dict]:
        results = []
        for text in texts:
            try:
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity
                results.append({"text": text, "sentiment": sentiment})
            except Exception as e:
                logger.error(f"Sentiment analysis failed for text: {text} | Error: {e}")
                results.append({"text": text, "sentiment": None, "error": str(e)})
        logger.info("Sentiment analysis complete.")
        return results
