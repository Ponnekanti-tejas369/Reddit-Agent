import logging
import os
from logging.handlers import RotatingFileHandler

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = os.getenv("LOG_DIR", "./data/logs")
LOG_FILE = os.path.join(LOG_DIR, "rupa_agent.log")

os.makedirs(LOG_DIR, exist_ok=True)

_formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

_handler = RotatingFileHandler(LOG_FILE, maxBytes=5*1024*1024, backupCount=2)
_handler.setFormatter(_formatter)

logging.basicConfig(level=LOG_LEVEL, handlers=[_handler])


def get_logger(name):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.addHandler(_handler)
    logger.setLevel(LOG_LEVEL)
    return logger
