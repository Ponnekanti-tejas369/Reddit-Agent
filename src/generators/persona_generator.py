import os
import json
import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from src.utils.logging import get_logger
from src.utils.config import get_config

logger = get_logger(__name__)

class PersonaGenerator:
    def __init__(self):
        logger.info("PersonaGenerator initialized.")
        self.config = get_config()
        self.schema_path = self._get_schema_path()
        self.schema = self._load_schema()
        
    def _get_schema_path(self) -> Path:
        """Get the path to the persona output schema."""
        schema_file = self.config.get('output', {}).get('schema_file', 'schemas/persona_output.json')
        config_dir = Path(os.getenv('CONFIG_DIR', 'config'))
        return config_dir / schema_file
    
    def _load_schema(self) -> Dict:
        """Load the persona output schema."""
        try:
            if not self.schema_path.exists():
                logger.warning(f"Schema file not found at {self.schema_path}. Using default schema.")
                return {}
                
            with open(self.schema_path, 'r') as f:
                schema = json.load(f)
                
            logger.info(f"Loaded schema from {self.schema_path}")
            return schema
        except Exception as e:
            logger.error(f"Failed to load schema: {e}")
            return {}

    def generate(self, llm_analysis: Dict, sentiment: List[Dict], topics: List[str], citations: List[Dict], username: str = "unknown") -> Dict:
        """Generate a comprehensive persona profile."""
        try:
            logger.info("Generating persona profile.")
            
            # Extract data directly from LLM analysis (which is now a dictionary)
            executive_summary = llm_analysis.get("executive_summary", "")
            personality_profile = llm_analysis.get("personality_profile", {})
            interests_expertise = llm_analysis.get("interests_expertise", {})
            communication_style = llm_analysis.get("communication_style", {})
            engagement_patterns = llm_analysis.get("engagement_patterns", {})
            motivations = llm_analysis.get("motivations", {})
            frustrations = llm_analysis.get("frustrations", {})
            goals_needs = llm_analysis.get("goals_needs", {})
            archetype = llm_analysis.get("archetype", {})
            recommendations = llm_analysis.get("recommendations", {})
            
            # Calculate overall sentiment
            overall_sentiment = self._calculate_overall_sentiment(sentiment)
            
            # Format topics
            formatted_topics = self._format_topics(topics)
            
            # Format citations
            formatted_citations = self._format_citations(citations)
            
            # Extract analysis metadata if available
            analysis_metadata = llm_analysis.get('_analysis_metadata', {})
            
            # Create enhanced metadata
            metadata = {
                "generated_at": datetime.datetime.now().isoformat(),
                "data_points": analysis_metadata.get('data_points', len(sentiment) + len(topics) + len(citations)),
                "data_quality_score": analysis_metadata.get('data_quality_score', 0.5),
                "confidence_level": analysis_metadata.get('confidence_level', 'medium'),
                "analysis_limitations": analysis_metadata.get('limitations'),
                "evidence_sources": {
                    "sentiment_data_points": len(sentiment),
                    "topic_categories": len(topics),
                    "citation_references": len(citations)
                },
                "quality_indicators": {
                    "has_sufficient_data": analysis_metadata.get('data_points', 10) >= 10,
                    "analysis_completed": not analysis_metadata.get('error'),
                    "confidence_score": self._calculate_confidence_score(analysis_metadata, sentiment, topics, citations)
                }
            }
            
            # Assemble the persona
            persona = {
                "username": username,
                "summary": executive_summary,
                "personality": personality_profile,
                "interests": interests_expertise,
                "communication_style": communication_style,
                "engagement_patterns": engagement_patterns,
                "motivations": motivations,
                "frustrations": frustrations,
                "goals_needs": goals_needs,
                "archetype": archetype,
                "recommendations": recommendations,
                "sentiment": overall_sentiment,
                "topics": formatted_topics,
                "citations": formatted_citations,
                "metadata": metadata
            }
            
            logger.info("Persona profile generated successfully.")
            return persona
        except Exception as e:
            logger.error(f"Persona generation failed: {e}")
            raise
    
    def _calculate_overall_sentiment(self, sentiment: List[Dict]) -> Dict:
        """Calculate overall sentiment from sentiment analysis."""
        if not sentiment:
            return {"overall": 0, "breakdown": {}}
            
        # Calculate overall sentiment
        overall = sum(s.get("sentiment", 0) or 0 for s in sentiment) / len(sentiment)
        
        # Create a breakdown by categorizing sentiments
        positive = sum(1 for s in sentiment if s.get("sentiment", 0) > 0.3)
        negative = sum(1 for s in sentiment if s.get("sentiment", 0) < -0.3)
        neutral = len(sentiment) - positive - negative
        
        breakdown = {
            "positive": positive / len(sentiment),
            "negative": negative / len(sentiment),
            "neutral": neutral / len(sentiment)
        }
        
        return {"overall": overall, "breakdown": breakdown}
    
    def _format_topics(self, topics: List[str]) -> List[Dict]:
        """Format topics into the required schema with improved filtering."""
        formatted = []
        
        # Define inappropriate words to filter out
        inappropriate_words = {'bro', 'shit', 'fuck', 'damn', 'ass', 'hell', 'crap', 'wtf', 'lol', 'lmao', 'omg'}
        
        for i, topic in enumerate(topics):
            # Parse topic string (e.g., "Topic 1: word1, word2, word3")
            parts = topic.split(":", 1)
            name = parts[0].strip()
            keywords = parts[1].split(",") if len(parts) > 1 else []
            
            # Clean and filter keywords
            cleaned_keywords = []
            for keyword in keywords:
                cleaned = keyword.strip().lower()
                # Filter out inappropriate words, very short words, and misspellings
                if (len(cleaned) > 2 and 
                    cleaned not in inappropriate_words and 
                    cleaned.isalpha() and
                    not any(char in cleaned for char in ['_', '-', '.'])):
                    cleaned_keywords.append(cleaned.title())
            
            # Only include topics with meaningful keywords
            if cleaned_keywords:
                # Generate a more meaningful topic name based on keywords
                topic_name = f"Interest in {', '.join(cleaned_keywords[:3])}"
                
                formatted.append({
                    "name": topic_name,
                    "keywords": cleaned_keywords[:5],  # Limit to 5 most relevant keywords
                    "relevance": 1.0 - (i * 0.2)  # Simple relevance score based on position
                })
            
        return formatted
    
    def _calculate_confidence_score(self, analysis_metadata: Dict, sentiment: List[Dict], topics: List[str], citations: List[Dict]) -> float:
        """Calculate overall confidence score based on multiple factors."""
        # Base score from data quality
        base_score = analysis_metadata.get('data_quality_score', 0.5)
        
        # Adjust based on evidence diversity
        evidence_factors = {
            'sentiment_richness': min(1.0, len(sentiment) / 20) * 0.3,
            'topic_diversity': min(1.0, len(topics) / 10) * 0.3,
            'citation_support': min(1.0, len(citations) / 15) * 0.2,
            'analysis_completeness': 0.2 if not analysis_metadata.get('error') else 0.0
        }
        
        # Calculate weighted confidence
        evidence_score = sum(evidence_factors.values())
        final_score = (base_score * 0.6) + (evidence_score * 0.4)
        
        return round(min(1.0, max(0.0, final_score)), 3)
    
    def _format_citations(self, citations: List[Dict]) -> List[Dict]:
        """Format citations into the required schema."""
        formatted = []
        
        for citation in citations:
            if "body" in citation:
                text = citation.get("body", "")[:100] + "..." if len(citation.get("body", "")) > 100 else citation.get("body", "")
            elif "title" in citation:
                text = citation.get("title", "")
            else:
                text = "Unknown content"
                
            formatted.append({
                "text": text,
                "source": citation.get("url", citation.get("id", "unknown")),
                "context": f"From {citation.get('type', 'content')}"
            })
            
        return formatted