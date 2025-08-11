from typing import Any, Dict, List
from src.utils.logging import get_logger
from .data_validator import RedditDataValidator
from src.analyzers.llm_analyzer import LLMAnalyzer

logger = get_logger(__name__)

class RedditProcessor:
    def __init__(self):
        self.validator = RedditDataValidator()
        self.llm_preprocessor = LLMAnalyzer(prompt_name="reddit_preprocessing_prompt")

    def process(self, raw_data: Dict) -> List[Dict]:
        try:
            logger.info("Processing raw Reddit data.")
            bodies = raw_data.get("bodies", [])
            if not bodies:
                logger.warning("No 'bodies' found in raw data.")
                return []

            processed_records = []
            for i, body_text in enumerate(bodies):
                # Preprocess body text using LLM
                logger.info(f"Preprocessing body text {i+1}/{len(bodies)} with LLM...")
                preprocessed_result = self.llm_preprocessor.analyze([body_text])
                
                # The preprocessing LLM should return cleaned text directly
                # Since we're not expecting JSON for preprocessing, handle accordingly
                if isinstance(preprocessed_result, dict):
                    # If it returns a dict (shouldn't happen for preprocessing), use original text
                    logger.warning(f"LLM preprocessing returned dict instead of text for body {i}. Using original text.")
                    final_text = body_text
                elif isinstance(preprocessed_result, str):
                    final_text = preprocessed_result.strip()
                    # If preprocessing returned empty or very short text, use original
                    if len(final_text) < 10:
                        logger.warning(f"LLM preprocessing returned very short text for body {i}. Using original text.")
                        final_text = body_text
                else:
                    logger.warning(f"LLM preprocessing returned unexpected format for body {i}. Using original text.")
                    final_text = body_text

                # Create a record suitable for Pinecone
                record = {
                    "id": f"doc-{i}",  # Unique ID for each chunk
                    "chunk_text": final_text,
                    "metadata": {
                        "source": "reddit",
                        "type": "post_or_comment_body",
                        "original_index": i
                    }
                }
                processed_records.append(record)

            logger.info(f"Processed {len(processed_records)} body records successfully.")
            return processed_records
        except Exception as e:
            logger.error(f"Reddit data processing failed: {e}")
            raise
