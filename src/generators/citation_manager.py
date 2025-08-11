from typing import List, Dict
from src.utils.logging import get_logger

logger = get_logger(__name__)

class CitationManager:
    def __init__(self):
        logger.info("CitationManager initialized.")

    def generate_citations(self, reddit_data: Dict) -> List[Dict]:
        try:
            logger.info("Generating citations from Reddit data.")
            citations = []
            
            # Handle the case where reddit_data contains 'bodies' (list of text content)
            if "bodies" in reddit_data:
                bodies = reddit_data["bodies"]
                for i, body in enumerate(bodies):
                    citations.append({
                        "type": "content",
                        "id": f"content_{i+1}",
                        "url": f"#content_{i+1}",
                        "body": body[:200] + "..." if len(body) > 200 else body,
                        "text": body[:100] + "..." if len(body) > 100 else body
                    })
            
            # Handle the traditional case where reddit_data contains 'posts' and 'comments'
            for post in reddit_data.get("posts", []):
                citations.append({
                    "type": "post",
                    "id": post.get("id"),
                    "url": post.get("url"),
                    "title": post.get("title"),
                    "text": post.get("title", "")
                })
            
            for comment in reddit_data.get("comments", []):
                body = comment.get("body", "")
                citations.append({
                    "type": "comment",
                    "id": comment.get("id"),
                    "url": comment.get("url"),
                    "body": body,
                    "text": body[:100] + "..." if len(body) > 100 else body
                })
            
            logger.info(f"Citations generated successfully. Total: {len(citations)}")
            return citations
        except Exception as e:
            logger.error(f"Citation generation failed: {e}")
            raise
