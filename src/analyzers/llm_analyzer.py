import os
import json
import yaml
from pathlib import Path
from typing import Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from src.utils.logging import get_logger
from src.utils.config import get_config

logger = get_logger(__name__)

class LLMAnalyzer:
    def __init__(self, prompt_name=None):
        config = get_config()
        self.model_name = config.get('llm', {}).get('model', "gpt-4o-mini")
        self.temperature = config.get('llm', {}).get('temperature', 0.2)
        self.max_tokens = config.get('llm', {}).get('max_tokens', 4000)
        
        # Use the provided prompt_name or default from config
        if prompt_name:
            self.prompt_template_path = f"prompts/{prompt_name}.txt"
        else:
            self.prompt_template_path = config.get('llm', {}).get('system_prompt_file', "prompts/persona_generation.txt")
        
        # Initialize the LLM
        self.llm = ChatOpenAI(
            api_key=os.getenv('OPENAI_API_KEY'),
            model=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        # Load the prompt template
        self.prompt_template = self._load_prompt_template()
        
    def _load_prompt_template(self) -> PromptTemplate:
        """Load the prompt template from the config file."""
        try:
            config_dir = Path(os.getenv('CONFIG_DIR', 'config'))
            prompt_path = config_dir / self.prompt_template_path
            
            if not prompt_path.exists():
                logger.warning(f"Prompt template file not found at {prompt_path}. Using default prompt.")
                return PromptTemplate(
                    template="Analyze the following Reddit user data and generate a comprehensive persona summary with key traits, interests, and behavioral patterns.\n\n{reddit_data}",
                    input_variables=["reddit_data"]
                )
                
            with open(prompt_path, 'r') as f:
                template = f.read()
                
            return PromptTemplate(
                template=template,
                input_variables=["reddit_data"]
            )
        except Exception as e:
            logger.error(f"Failed to load prompt template: {e}")
            # Fallback to a default prompt
            return PromptTemplate(
                template="Analyze the following Reddit user data and generate a comprehensive persona summary with key traits, interests, and behavioral patterns.\n\n{reddit_data}",
                input_variables=["reddit_data"]
            )

    def analyze(self, reddit_data) -> str:
        """Analyze Reddit data and generate a persona with enhanced robustness."""
        try:
            # Validate input data quality
            data_quality = self._assess_data_quality(reddit_data)
            if data_quality['insufficient_data']:
                logger.warning(f"Insufficient data for reliable analysis: {data_quality['message']}")
            
            # Format the data for better readability
            formatted_data = self._format_data(reddit_data)
            
            # Create the prompt with data quality context
            prompt = self._create_robust_prompt(formatted_data, data_quality)
            
            logger.info(f"Sending data to LLM ({self.model_name}) for analysis. Data quality: {data_quality['score']:.2f}")
            
            # Attempt analysis with retry logic
            result = self._invoke_with_retry(prompt)
            
            # Check if this is a preprocessing prompt (expects plain text output)
            is_preprocessing = "reddit_preprocessing_prompt" in str(self.prompt_template_path)
            
            if is_preprocessing:
                return result.content.strip()
            else:
                # Enhanced JSON parsing and validation
                return self._parse_and_validate_json(result.content, data_quality)
                
        except Exception as e:
            logger.error(f"Error during LLM analysis: {e}")
            return self._create_fallback_response()
    
    def _assess_data_quality(self, reddit_data) -> Dict:
        """Assess the quality and sufficiency of Reddit data."""
        if isinstance(reddit_data, list):
            data_points = len(reddit_data)
            avg_length = sum(len(str(item)) for item in reddit_data) / max(1, data_points)
        elif isinstance(reddit_data, dict):
            data_points = len(reddit_data.get('posts', [])) + len(reddit_data.get('comments', []))
            avg_length = 100  # Default estimate
        else:
            data_points = 1
            avg_length = len(str(reddit_data))
        
        # Calculate quality score (0-1)
        score = min(1.0, (data_points / 20) * 0.7 + (min(avg_length, 200) / 200) * 0.3)
        
        return {
            'score': score,
            'data_points': data_points,
            'avg_length': avg_length,
            'insufficient_data': data_points < 5,
            'message': f"{data_points} data points, avg length {avg_length:.0f} chars"
        }
    
    def _create_robust_prompt(self, formatted_data: str, data_quality: Dict) -> str:
        """Create a prompt with data quality context."""
        # Add data quality context to the prompt
        quality_context = f"\n\n# DATA QUALITY ASSESSMENT\nData Points: {data_quality['data_points']}\nQuality Score: {data_quality['score']:.2f}\nNote: {'Sufficient data for reliable analysis' if not data_quality['insufficient_data'] else 'Limited data - focus on observable patterns only'}\n\n"
        
        if isinstance(self.prompt_template, PromptTemplate):
            if "reddit_data" in self.prompt_template.input_variables:
                prompt = self.prompt_template.format(reddit_data=quality_context + formatted_data)
            elif "text" in self.prompt_template.input_variables:
                prompt = self.prompt_template.format(text=quality_context + formatted_data)
            elif len(self.prompt_template.input_variables) > 0:
                prompt = self.prompt_template.format(**{self.prompt_template.input_variables[0]: quality_context + formatted_data})
            else:
                logger.warning("Prompt template has no input variables, using default replacement.")
                prompt = str(self.prompt_template).replace("{reddit_data}", quality_context + formatted_data)
        else:
            prompt = str(self.prompt_template).replace("{reddit_data}", quality_context + formatted_data)
        
        return prompt
    
    def _invoke_with_retry(self, prompt: str, max_retries: int = 2):
        """Invoke LLM with retry logic for robustness."""
        for attempt in range(max_retries + 1):
            try:
                result = self.llm.invoke(prompt)
                if result and result.content:
                    return result
                else:
                    logger.warning(f"Empty response from LLM on attempt {attempt + 1}")
            except Exception as e:
                logger.warning(f"LLM invocation failed on attempt {attempt + 1}: {e}")
                if attempt == max_retries:
                    raise
        
        raise Exception("All LLM invocation attempts failed")
    
    def _parse_and_validate_json(self, content: str, data_quality: Dict) -> Dict:
        """Parse and validate JSON response with enhanced error handling."""
        try:
            # Clean the result content - remove markdown code blocks if present
            content = content.strip()
            if content.startswith('```json'):
                content = content[7:]
            elif content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            # Attempt to parse the result as JSON
            parsed_result = json.loads(content)
            
            if not isinstance(parsed_result, dict):
                logger.warning(f"LLM output was not a dictionary: {type(parsed_result)}")
                return self._create_fallback_response()
            
            # Validate required fields
            validated_result = self._validate_persona_structure(parsed_result, data_quality)
            
            logger.info(f"Successfully parsed and validated LLM response with {len(validated_result)} sections")
            return validated_result
            
        except json.JSONDecodeError as e:
            logger.error(f"LLM output is not valid JSON: {content[:200]}... Error: {e}")
            # Attempt to fix common JSON issues
            return self._attempt_json_repair(content)
    
    def _validate_persona_structure(self, parsed_result: Dict, data_quality: Dict) -> Dict:
        """Validate and enhance the persona structure."""
        required_fields = [
            'executive_summary', 'personality_profile', 'interests_expertise',
            'communication_style', 'engagement_patterns', 'motivations',
            'frustrations', 'goals_needs', 'archetype', 'recommendations'
        ]
        
        # Ensure all required fields exist
        for field in required_fields:
            if field not in parsed_result:
                logger.warning(f"Missing required field: {field}")
                parsed_result[field] = self._create_default_field_value(field)
        
        # Add metadata about analysis quality
        parsed_result['_analysis_metadata'] = {
            'data_quality_score': data_quality['score'],
            'data_points': data_quality['data_points'],
            'confidence_level': 'high' if data_quality['score'] > 0.7 else 'medium' if data_quality['score'] > 0.4 else 'low',
            'limitations': 'Limited data available' if data_quality['insufficient_data'] else None
        }
        
        return parsed_result
    
    def _attempt_json_repair(self, content: str) -> Dict:
        """Attempt to repair common JSON formatting issues."""
        try:
            # Try to fix common issues like trailing commas, unescaped quotes
            import re
            
            # Remove trailing commas before closing brackets/braces
            content = re.sub(r',\s*([}\]])', r'\1', content)
            
            # Try parsing again
            parsed_result = json.loads(content)
            logger.info("Successfully repaired JSON")
            return parsed_result if isinstance(parsed_result, dict) else self._create_fallback_response()
            
        except Exception as e:
            logger.error(f"JSON repair failed: {e}")
            return self._create_fallback_response()
    
    def _create_default_field_value(self, field: str) -> Dict:
        """Create default values for missing fields."""
        defaults = {
            'executive_summary': 'Analysis unavailable due to insufficient data.',
            'personality_profile': {'traits': [], 'summary': 'Personality analysis requires more data.'},
            'interests_expertise': {'primary': [], 'secondary': [], 'summary': 'Interest analysis requires more data.'},
            'communication_style': {'tone': 'unknown', 'formality': 'unknown', 'summary': 'Communication style analysis requires more data.'},
            'engagement_patterns': {'frequency': 'unknown', 'interaction_type': 'unknown', 'summary': 'Engagement pattern analysis requires more data.'},
            'motivations': {'primary_drivers': [], 'values': [], 'summary': 'Motivation analysis requires more data.'},
            'frustrations': {'pain_points': [], 'challenges': [], 'summary': 'Frustration analysis requires more data.'},
            'goals_needs': {'short_term': [], 'long_term': [], 'unmet_needs': [], 'summary': 'Goals and needs analysis requires more data.'},
            'archetype': {'type': 'Unknown', 'description': 'Insufficient data for archetype classification', 'summary': 'Archetype analysis requires more data.'},
            'recommendations': {'approach': 'Data-driven approach recommended', 'topics': [], 'avoid': [], 'summary': 'Recommendations require more comprehensive data.'}
        }
        return defaults.get(field, {'summary': 'Analysis unavailable.'})
    
    def _create_fallback_response(self) -> Dict:
        """Create a fallback response when analysis fails."""
        return {
            'executive_summary': 'Persona analysis could not be completed due to technical issues or insufficient data.',
            'personality_profile': {'traits': [], 'summary': 'Personality analysis unavailable.'},
            'interests_expertise': {'primary': [], 'secondary': [], 'summary': 'Interest analysis unavailable.'},
            'communication_style': {'tone': 'unknown', 'formality': 'unknown', 'summary': 'Communication analysis unavailable.'},
            'engagement_patterns': {'frequency': 'unknown', 'interaction_type': 'unknown', 'summary': 'Engagement analysis unavailable.'},
            'motivations': {'primary_drivers': [], 'values': [], 'summary': 'Motivation analysis unavailable.'},
            'frustrations': {'pain_points': [], 'challenges': [], 'summary': 'Frustration analysis unavailable.'},
            'goals_needs': {'short_term': [], 'long_term': [], 'unmet_needs': [], 'summary': 'Goals analysis unavailable.'},
            'archetype': {'type': 'Unknown', 'description': 'Analysis unavailable', 'summary': 'Archetype analysis unavailable.'},
            'recommendations': {'approach': 'Retry with more data', 'topics': [], 'avoid': [], 'summary': 'Recommendations unavailable.'},
            '_analysis_metadata': {
                'data_quality_score': 0.0,
                'confidence_level': 'none',
                'error': 'Analysis failed'
            }
        }
    
    def _format_data(self, reddit_data) -> str:
        """Format the Reddit data for better readability in the prompt."""
        if isinstance(reddit_data, list):
            # If it's a list of text bodies, format them with numbers
            formatted = "\n\n".join([f"[{i+1}] {text}" for i, text in enumerate(reddit_data)])
            return formatted
        elif isinstance(reddit_data, dict):
            # If it's a structured dict, format it as YAML for readability
            return yaml.dump(reddit_data, default_flow_style=False)
        else:
            # Otherwise, just convert to string
            return str(reddit_data)
