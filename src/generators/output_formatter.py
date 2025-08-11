import os
import json
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
from src.utils.logging import get_logger
from src.utils.config import get_config

logger = get_logger(__name__)

class OutputFormatter:
    def __init__(self):
        logger.info("OutputFormatter initialized.")
        self.config = get_config()
        self.output_format = self.config.get('output', {}).get('format', 'markdown')
        
    def format(self, persona: Dict) -> str:
        """Format the persona into the specified output format."""
        try:
            logger.info(f"Formatting persona output as {self.output_format}.")
            
            if self.output_format.lower() == 'json':
                output = self._format_as_json(persona)
            else:  # Default to markdown
                output = self._format_as_markdown(persona)
                
            logger.info("Persona output formatted successfully.")
            return output
        except Exception as e:
            logger.error(f"Output formatting failed: {e}")
            raise
    
    def _format_as_json(self, persona: Dict) -> str:
        """Format the persona as a JSON string."""
        try:
            # Convert datetime objects to strings
            persona_copy = self._prepare_for_json(persona)
            return json.dumps(persona_copy, indent=2)
        except Exception as e:
            logger.error(f"JSON formatting failed: {e}")
            raise
    
    def _prepare_for_json(self, obj: Any) -> Any:
        """Prepare an object for JSON serialization by converting non-serializable types."""
        if isinstance(obj, dict):
            return {k: self._prepare_for_json(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._prepare_for_json(item) for item in obj]
        elif isinstance(obj, datetime):
            return obj.isoformat()
        else:
            return obj
    
    def _format_as_markdown(self, persona: Dict) -> str:
        """Format the persona as a Markdown document."""
        username = persona.get('username', 'Unknown')
        summary = persona.get('summary', 'No summary available.')
        
        # Format personality section
        personality = persona.get('personality', {})
        personality_summary = personality.get('summary', 'No personality summary available.')
        personality_traits = ", ".join(personality.get('traits', []))
        
        # Format interests section
        interests = persona.get('interests', {})
        interests_summary = interests.get('summary', 'No interests summary available.')
        primary_interests = ", ".join(interests.get('primary', []))
        secondary_interests = ", ".join(interests.get('secondary', []))
        
        # Format communication style
        comm_style = persona.get('communication_style', {})
        comm_summary = comm_style.get('summary', 'No communication style summary available.')
        tone = comm_style.get('tone', 'neutral')
        formality = comm_style.get('formality', 'neutral')
        
        # Format engagement patterns
        engagement = persona.get('engagement_patterns', {})
        engagement_summary = engagement.get('summary', 'No engagement pattern summary available.')
        frequency = engagement.get('frequency', 'unknown')
        interaction = engagement.get('interaction_type', 'unknown')
        
        # Format motivations
        motivations = persona.get('motivations', {})
        motivations_summary = motivations.get('summary', 'No motivations summary available.')
        primary_drivers = ", ".join(motivations.get('primary_drivers', []))
        values = ", ".join(motivations.get('values', []))
        
        # Format frustrations
        frustrations = persona.get('frustrations', {})
        frustrations_summary = frustrations.get('summary', 'No frustrations summary available.')
        pain_points = ", ".join(frustrations.get('pain_points', []))
        challenges = ", ".join(frustrations.get('challenges', []))
        
        # Format goals & needs
        goals_needs = persona.get('goals_needs', {})
        goals_summary = goals_needs.get('summary', 'No goals and needs summary available.')
        short_term = ", ".join(goals_needs.get('short_term', []))
        long_term = ", ".join(goals_needs.get('long_term', []))
        unmet_needs = ", ".join(goals_needs.get('unmet_needs', []))
        
        # Format archetype
        archetype = persona.get('archetype', {})
        archetype_summary = archetype.get('summary', 'No archetype summary available.')
        archetype_type = archetype.get('type', 'Unknown')
        archetype_description = archetype.get('description', 'No description available.')
        
        # Format recommendations
        recommendations = persona.get('recommendations', {})
        recommendations_summary = recommendations.get('summary', 'No recommendations summary available.')
        approach = recommendations.get('approach', 'No specific approach recommended.')
        rec_topics = ", ".join(recommendations.get('topics', []))
        avoid_topics = ", ".join(recommendations.get('avoid', []))
        
        # Format sentiment
        sentiment = persona.get('sentiment', {})
        overall = sentiment.get('overall', 0)
        sentiment_str = f"{overall:.2f}" if isinstance(overall, (int, float)) else str(overall)
        
        # Format topics
        topics = persona.get('topics', [])
        topics_md = "\n".join([f"- **{t.get('name', 'Unknown')}**: {', '.join(t.get('keywords', []))}" for t in topics])
        if not topics_md:
            topics_md = "No topics identified."
        
        # Format citations
        citations = persona.get('citations', [])
        citations_md = "\n".join([f"- \"{c.get('text', 'Unknown')}\" - {c.get('context', '')}" for c in citations])
        if not citations_md:
            citations_md = "No citations available."
        
        # Format metadata
        metadata = persona.get('metadata', {})
        generated_at = metadata.get('generated_at', 'Unknown')
        if isinstance(generated_at, str) and 'T' in generated_at:
            # Format ISO datetime string for readability
            generated_at = generated_at.replace('T', ' ').split('.')[0]
        data_points = metadata.get('data_points', 0)
        confidence = metadata.get('confidence', 0)
        confidence_str = f"{confidence:.2%}" if isinstance(confidence, (int, float)) else str(confidence)
        
        # Assemble the markdown document
        output = f"""# Reddit User Persona: u/{username}

## Executive Summary
{summary}

## Personality Profile
{personality_summary}
**Key Traits:** {personality_traits}

## Interests & Expertise
{interests_summary}
**Primary Interests:** {primary_interests}
**Secondary Interests:** {secondary_interests}

## Communication Style
{comm_summary}
**Tone:** {tone}
**Formality:** {formality}

## Engagement Patterns
{engagement_summary}
**Frequency:** {frequency}
**Interaction Type:** {interaction}

## Motivations
{motivations_summary}
**Primary Drivers:** {primary_drivers}
**Values:** {values}

## Frustrations
{frustrations_summary}
**Pain Points:** {pain_points}
**Challenges:** {challenges}

## Goals & Needs
{goals_summary}
**Short-term Goals:** {short_term}
**Long-term Goals:** {long_term}
**Unmet Needs:** {unmet_needs}

## Archetype
{archetype_summary}
**Type:** {archetype_type}
**Description:** {archetype_description}

## Recommendations
{recommendations_summary}
**Approach:** {approach}
**Recommended Topics:** {rec_topics}
**Topics to Avoid:** {avoid_topics}

## Topics
{topics_md}

## Overall Sentiment
**Score:** {sentiment_str}

## Supporting Evidence
{citations_md}

---
*Generated at {generated_at} | Based on {data_points} data points | Confidence: {confidence_str}*
"""
        
        return output
    
    def save_to_file(self, persona: Dict, file_path: str = None) -> str:
        """Save the formatted persona to a file and return the file path."""
        try:
            # Format the persona
            formatted = self.format(persona)
            
            # Determine file path if not provided
            if not file_path:
                username = persona.get('username', 'unknown')
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                extension = 'json' if self.output_format.lower() == 'json' else 'md'
                save_path = self.config.get('output', {}).get('save_path', './data/personas/')
                
                # Ensure directory exists
                os.makedirs(save_path, exist_ok=True)
                
                file_path = os.path.join(save_path, f"persona_{username}_{timestamp}.{extension}")
            
            # Write to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(formatted)
                
            logger.info(f"Persona saved to {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save persona to file: {e}")
            raise
