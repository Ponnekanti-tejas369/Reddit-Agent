from pydantic import BaseModel, ValidationError
from typing import Any, Dict, Optional, List
from src.utils.logging import get_logger

logger = get_logger(__name__)

class RedditUserDataSchema(BaseModel):
    username: Optional[str]
    karma: Optional[int]
    created_utc: Optional[float]
    posts: List[dict]
    comments: List[dict]
    profile: dict
    # Add more fields as needed

class RedditDataValidator:
    def validate(self, data: Any) -> Dict:
        try:
            validated = RedditUserDataSchema(**data)
            logger.info("Reddit data validated successfully.")
            return validated.dict()
        except ValidationError as e:
            logger.error(f"Reddit data validation failed: {e}")
            raise
