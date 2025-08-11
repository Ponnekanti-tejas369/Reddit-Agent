from langchain.memory import ConversationBufferMemory
from src.utils.logging import get_logger

logger = get_logger(__name__)

class AgentMemory:
    def __init__(self):
        self.memory = ConversationBufferMemory()
        logger.info("Agent memory initialized.")

    def get_memory(self):
        return self.memory

    def reset_memory(self):
        self.memory.clear()
        logger.info("Agent memory reset.")
