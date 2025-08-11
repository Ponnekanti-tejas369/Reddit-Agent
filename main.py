#!/usr/bin/env python3

import os
import sys
import argparse
import time
from pathlib import Path
from typing import Dict, List, Any, Optional

# Initialize environment variables before imports
from dotenv import load_dotenv
load_dotenv()

# Set CONFIG_DIR environment variable if not set
if not os.getenv('CONFIG_DIR'):
    os.environ['CONFIG_DIR'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')

# Import project modules
from src.collectors.apify_client import ApifyClientWrapper
from src.collectors.reddit_processor import RedditProcessor
from src.analyzers.llm_analyzer import LLMAnalyzer
from src.analyzers.sentiment_analyzer import SentimentAnalyzer
from src.analyzers.topic_analyzer import TopicAnalyzer
from src.generators.persona_generator import PersonaGenerator
from src.generators.citation_manager import CitationManager
from src.generators.output_formatter import OutputFormatter
from src.storage.pinecone_manager import PineconeManager
from src.utils.logging import get_logger
from src.utils.config import get_config, get_config_value

# Initialize logger
logger = get_logger(__name__)

def is_valid_reddit_url(url: str) -> bool:
    """Check if the provided string is a valid Reddit URL."""
    import re
    reddit_patterns = [
        r'^https?://(?:www\.)?reddit\.com/r/[\w-]+/?.*$',  # Subreddit URL
        r'^https?://(?:www\.)?reddit\.com/user/[\w-]+/?.*$',  # User profile URL
        r'^https?://(?:www\.)?reddit\.com/comments/[\w-]+/?.*$',  # Post URL
    ]
    
    return any(re.match(pattern, url) for pattern in reddit_patterns)

def extract_username_from_url(url: str) -> str:
    """Extract username from a Reddit URL."""
    import re
    # Match user profile URL
    user_match = re.search(r'reddit\.com/user/([\w-]+)', url)
    if user_match:
        return user_match.group(1)
    
    # If it's not a user URL, use a sanitized version of the URL
    return url.replace('https://www.reddit.com/', '').replace('/', '_')

def build_apify_input(reddit_url: str) -> dict:
    """Build the input configuration for the Apify actor."""
    config = get_config()
    apify_config = config.get('apify', {})
    
    return {
        "startUrls": [{"url": reddit_url}],
        "crawlCommentsPerPost": True,
        "searchTerms": [],
        "searchPosts": True,
        "searchComments": True,
        "searchCommunities": False,
        "searchSort": apify_config.get('search_sort', 'new'),
        "withinCommunity": "",
        "searchTime": "all",
        "includeNSFW": apify_config.get('include_nsfw', True),
        "maxPostsCount": apify_config.get('max_posts', 15),
        "maxCommentsCount": apify_config.get('max_comments', 20),
        "maxCommentsPerPost": apify_config.get('max_comments_per_post', 10),
        "maxCommunitiesCount": 2,
        "proxy": {
            "useApifyProxy": True,
            "apifyProxyGroups": [apify_config.get('proxy_group', "RESIDENTIAL")],
        },
    }

def process_reddit_data(reddit_url: str) -> Dict:
    """Process Reddit data from URL and generate a persona."""
    try:
        # Step 1: Collect data from Reddit via Apify
        logger.info(f"Collecting data from Reddit URL: {reddit_url}")
        apify = ApifyClientWrapper()
        username = extract_username_from_url(reddit_url)
        reddit_processor = RedditProcessor()
        
        # Step 1: Collect data from Reddit via Apify and process it
        logger.info(f"Collecting data from Reddit URL: {reddit_url}")
        raw_data = apify.fetch_and_preprocess(reddit_url)
        processed_records = reddit_processor.process(raw_data)

        if not processed_records:
            logger.error("No data returned from Apify actor or processed by RedditProcessor.")
            return {"error": "No data could be collected or processed from the provided URL."}
        
        logger.info(f"Collected and processed {len(processed_records)} records from Reddit.")

        # Step 2: Store data in Pinecone
        pinecone = PineconeManager()
        if processed_records:
            logger.info(f"Storing {len(processed_records)} records in Pinecone...")
            pinecone.upsert_text_records(processed_records)

        # Extract body texts for analysis
        bodies_for_analysis = [rec['chunk_text'] for rec in processed_records if 'chunk_text' in rec]
        
        # Step 3: Analyze the collected data
        logger.info("Analyzing Reddit data...")
        
        # Run analyses in parallel (in a production system)
        llm = LLMAnalyzer()
        llm_analysis = llm.analyze(bodies_for_analysis)
        
        sentiment_analyzer = SentimentAnalyzer()
        sentiment = sentiment_analyzer.analyze(bodies_for_analysis)
        
        topic_analyzer = TopicAnalyzer()
        topics = topic_analyzer.analyze(bodies_for_analysis)
        
        citation_manager = CitationManager()
        citations = citation_manager.generate_citations({"bodies": bodies_for_analysis})
        
        # Step 4: Generate the persona
        logger.info("Generating persona...")
        persona_generator = PersonaGenerator()
        persona = persona_generator.generate(
            llm_analysis=llm_analysis,
            sentiment=sentiment,
            topics=topics,
            citations=citations,
            username=username
        )
        
        # Step 5: Format and save the output
        logger.info("Formatting and saving persona...")
        formatter = OutputFormatter()
        output = formatter.format(persona)
        
        # Save to file
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        save_path = get_config_value('output.save_path', './data/personas/')
        os.makedirs(save_path, exist_ok=True)
        
        output_format = get_config_value('output.format', 'markdown')
        extension = 'json' if output_format.lower() == 'json' else 'md'
        
        out_path = os.path.join(save_path, f"persona_{username}_{timestamp}.{extension}")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output)
        
        # Also save as plain text for easy download
        text_path = os.path.join(save_path, f"persona_{username}_{timestamp}.txt")
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(output)
        
        logger.info(f"Persona profile saved to {out_path} and {text_path}")
        
        return {
            "success": True,
            "persona": persona,
            "output": output,
            "file_path": out_path,
            "text_file_path": text_path
        }
        
    except Exception as e:
        logger.error(f"Reddit data processing failed: {e}", exc_info=True)
        return {"error": str(e)}

def main():
    """Main entry point for the CLI application."""
    parser = argparse.ArgumentParser(description="Reddit User Persona Agent")
    parser.add_argument("reddit_url", help="Reddit URL (user profile, subreddit, or post)")
    parser.add_argument("--output", "-o", help="Output file path (optional)")
    parser.add_argument("--format", "-f", choices=["markdown", "json"], default=None, 
                        help="Output format (markdown or json)")
    parser.add_argument("--config", "-c", help="Path to custom config file")
    parser.add_argument("--no-display", action="store_true", help="Don't display output in terminal")
    
    args = parser.parse_args()
    
    # Set custom config path if provided
    if args.config:
        os.environ['CONFIG_DIR'] = os.path.dirname(os.path.abspath(args.config))
    
    # Override output format if specified
    if args.format:
        # This is a temporary override for this run only
        config = get_config()
        if 'output' not in config:
            config['output'] = {}
        config['output']['format'] = args.format
    
    # Validate Reddit URL
    if not is_valid_reddit_url(args.reddit_url):
        print(f"Error: '{args.reddit_url}' does not appear to be a valid Reddit URL.")
        print("Please provide a URL in the format: https://www.reddit.com/r/subreddit or https://www.reddit.com/user/username")
        sys.exit(1)
    
    # Process the Reddit data
    result = process_reddit_data(args.reddit_url)
    
    if "error" in result:
        print(f"Error: {result['error']}")
        sys.exit(1)
    
    # Print success message and output
    print(f"\nPersona profile generated successfully!")
    print(f"Markdown/JSON file: {result['file_path']}")
    print(f"Text file: {result['text_file_path']}\n")
    
    # Print instructions for downloading
    print("To download the text file, use one of these commands:")
    print(f"  cp {result['text_file_path']} ~/Downloads/")
    print(f"  open {result['text_file_path']}\n")
    
    # Print the formatted output unless --no-display is specified
    if not args.no_display:
        print(result['output'])

if __name__ == "__main__":
    main()
