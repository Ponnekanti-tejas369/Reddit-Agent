import os
from apify_client import ApifyClient
from src.utils.logging import get_logger

logger = get_logger(__name__)

class ApifyClientWrapper:
    def __init__(self):
        self.api_token = os.getenv('APIFY_TOKEN')
        self.actor_id = os.getenv('APIFY_ACTOR_ID', '3XedXIRBcjfKrnsDJ')  # Default to new actor
        if not self.api_token:
            raise ValueError("APIFY_TOKEN environment variable is required.")
        self.client = ApifyClient(self.api_token)

    def fetch_and_preprocess(self, reddit_url: str) -> dict:
        # Prepare input for the new actor
        run_input = {
            "startUrls": [{"url": reddit_url}],
            "crawlCommentsPerPost": True,
            "searchTerms": [],
            "searchPosts": True,
            "searchComments": False,
            "searchCommunities": False,
            "searchSort": "new",
            "withinCommunity": "",
            "searchTime": "all",
            "includeNSFW": False,
            "maxPostsCount": 50,
            "maxCommentsCount": 100,
            "maxCommentsPerPost": 25,
            "maxCommunitiesCount": 2,
            "proxy": {
                "useApifyProxy": True,
                "apifyProxyGroups": ["RESIDENTIAL"],
            },
        }
        try:
            logger.info(f"Triggering Apify actor {self.actor_id} with input: {run_input}")
            run = self.client.actor(self.actor_id).call(run_input=run_input)
            dataset_id = run.get("defaultDatasetId")
            if not dataset_id:
                logger.error("No dataset ID returned from Apify actor run.")
                return {"bodies": []}
            items = list(self.client.dataset(dataset_id).iterate_items())
            logger.info(f"Fetched {len(items)} items from Apify dataset.")
            # Preprocess: extract only the body text from posts/comments
            bodies = []
            for item in items:
                if 'body' in item and item['body']:
                    bodies.append(item['body'])
                # If nested posts/comments, extract their bodies too
                if 'posts' in item and isinstance(item['posts'], list):
                    for post in item['posts']:
                        if 'body' in post and post['body']:
                            bodies.append(post['body'])
                if 'comments' in item and isinstance(item['comments'], list):
                    for comment in item['comments']:
                        if 'body' in comment and comment['body']:
                            bodies.append(comment['body'])
            return {"bodies": bodies}
        except Exception as e:
            logger.error(f"Apify API call failed: {e}")
            return {"bodies": []}
