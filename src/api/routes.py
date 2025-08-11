import argparse
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from src.collectors.apify_client import ApifyClient
from src.collectors.reddit_processor import RedditProcessor
from src.analyzers.llm_analyzer import LLMAnalyzer
from src.analyzers.sentiment_analyzer import SentimentAnalyzer
from src.analyzers.topic_analyzer import TopicAnalyzer
from src.generators.persona_generator import PersonaGenerator
from src.generators.citation_manager import CitationManager
from src.generators.output_formatter import OutputFormatter
from src.storage.pinecone_manager import PineconeManager
from src.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()

class PersonaRequest(BaseModel):
    reddit_url: str

@router.post("/generate-persona", tags=["Persona"])
def generate_persona(request: PersonaRequest):
    try:
        # 1. Scrape Reddit user data
        apify = ApifyClient()
        raw_data = apify.fetch_reddit_user_data(request.reddit_url)
        # 2. Process and validate data
        processor = RedditProcessor()
        reddit_data = processor.process(raw_data)
        # 3. (Optional) Generate embeddings and upsert/query Pinecone
        # (Placeholder: embeddings step not shown)
        pinecone = PineconeManager()
        # pinecone.upsert(...)
        # 4. Analyze with LLM
        llm = LLMAnalyzer()
        llm_analysis = llm.analyze(reddit_data)
        # 5. Sentiment analysis
        sentiment = SentimentAnalyzer().analyze([p.get('body', '') for p in reddit_data.get('posts', [])])
        # 6. Topic analysis
        topic = TopicAnalyzer().analyze([p.get('body', '') for p in reddit_data.get('posts', [])])
        # 7. Generate citations
        citations = CitationManager().generate_citations(reddit_data)
        # 8. Generate persona
        persona = PersonaGenerator().generate(llm_analysis, sentiment, topic, citations)
        # 9. Format output
        output = OutputFormatter().format(persona)
        return {"persona": output}
    except Exception as e:
        logger.error(f"Persona generation failed: {e}")
        raise HTTPException(status_code=500, detail="Persona generation failed.")

def main():
    parser = argparse.ArgumentParser(description="Reddit User Persona Agent CLI")
    parser.add_argument("reddit_url", help="Reddit user profile URL")
    args = parser.parse_args()

    try:
        apify = ApifyClient()
        raw_data = apify.fetch_reddit_user_data(args.reddit_url)
        processor = RedditProcessor()
        reddit_data = processor.process(raw_data)
        llm = LLMAnalyzer()
        llm_analysis = llm.analyze(reddit_data)
        sentiment = SentimentAnalyzer().analyze([p.get('body', '') for p in reddit_data.get('posts', [])])
        topic = TopicAnalyzer().analyze([p.get('body', '') for p in reddit_data.get('posts', [])])
        citations = CitationManager().generate_citations(reddit_data)
        persona = PersonaGenerator().generate(llm_analysis, sentiment, topic, citations)
        output = OutputFormatter().format(persona)
        print(output)
    except Exception as e:
        logger.error(f"CLI persona generation failed: {e}")
        print("Error:", e)

if __name__ == "__main__":
    main()
