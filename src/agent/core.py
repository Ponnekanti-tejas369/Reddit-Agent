import os
from langchain.agents import initialize_agent
from langchain.llms import OpenAI
from langchain.memory import ConversationBufferMemory
from .state_manager import AgentStateManager
from .memory import AgentMemory
from .workflow import AgentWorkflow
from src.utils.logging import get_logger

logger = get_logger(__name__)

class RUPAAgent:
    def __init__(self):
        # Get model from config
        from src.utils.config import get_config_value
        model_name = get_config_value('llm.model', 'gpt-4o-mini')
        temperature = get_config_value('llm.temperature', 0.7)
        max_tokens = get_config_value('llm.max_tokens', 4000)
        
        self.llm = OpenAI(
            api_key=os.getenv('OPENAI_API_KEY'),
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens
        )
        self.memory = AgentMemory()
        self.state_manager = AgentStateManager()
        self.workflow = AgentWorkflow()
        self.agent = self._initialize_agent()

    def _initialize_agent(self):
        try:
            agent = initialize_agent(
                llm=self.llm,
                memory=self.memory.get_memory(),
                verbose=True
            )
            logger.info("Agent initialized successfully.")
            return agent
        except Exception as e:
            logger.error(f"Failed to initialize agent: {e}")
            raise

    def run(self, input_data):
        try:
            self.state_manager.update_state('running')
            result = self.agent.run(input_data)
            self.state_manager.update_state('idle')
            return result
        except Exception as e:
            self.state_manager.update_state('error')
            logger.error(f"Agent run failed: {e}")
            raise
