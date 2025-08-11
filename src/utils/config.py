import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Load environment variables
load_dotenv()

# Global config cache
_config_cache = None

def get_env(key: str, default=None):
    """Get a value from environment variables."""
    value = os.getenv(key, default)
    return value

def get_config(reload: bool = False) -> Dict[str, Any]:
    """Load and return the agent configuration from YAML."""
    global _config_cache
    
    # Return cached config if available and not forced to reload
    if _config_cache is not None and not reload:
        return _config_cache
    
    try:
        # Determine config directory
        config_dir = Path(os.getenv('CONFIG_DIR', 'config'))
        config_path = config_dir / 'agent_config.yaml'
        
        # Check if config file exists
        if not config_path.exists():
            logger.warning(f"Config file not found at {config_path}. Using default configuration.")
            _config_cache = {}
            return {}
        
        # Load YAML config
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        logger.info(f"Loaded configuration from {config_path}")
        _config_cache = config
        return config
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        _config_cache = {}
        return {}

def get_config_value(path: str, default: Any = None) -> Any:
    """Get a specific configuration value using dot notation path.
    
    Example: get_config_value('llm.model', 'gpt-4')
    """
    config = get_config()
    
    # Handle empty path
    if not path:
        return config
    
    # Navigate through the config using the path
    parts = path.split('.')
    current = config
    
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return default
    
    return current
