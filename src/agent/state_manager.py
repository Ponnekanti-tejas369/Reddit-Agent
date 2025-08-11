from src.utils.logging import get_logger

logger = get_logger(__name__)

class AgentStateManager:
    def __init__(self):
        self.state = 'idle'

    def update_state(self, new_state: str):
        logger.info(f"Agent state changed from {self.state} to {new_state}")
        self.state = new_state

    def get_state(self) -> str:
        return self.state
