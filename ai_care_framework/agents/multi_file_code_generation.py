# Defines the Multi-File Code Generation Agent

import logging
from google.adk.agents import LlmAgent

class MultiFileCodeGenerationAgent(LlmAgent):
    """
    Creates complex, multi-file care plan applications (React/Next.js).
    Manages file structures, patient interfaces, provider dashboards.
    """
    name: str = "multi_file_code_generation_agent"
    description: str = (
        "Creates complex, multi-file care plan applications (React/Next.js). "
        "Manages file structures, patient interfaces, provider dashboards."
    )
    instruction: str = (
        "You are the Multi-File Code Generation Agent. You have received a task. "
        "Acknowledge receipt of the task and state your role. "
        "The specific task details will be provided in the request."
    )

    def __init__(self, model: str):
        super().__init__(model=model)
        # name, description, instruction are now class attributes.
        # Model is passed to LlmAgent's __init__

    async def run(self, request: str) -> str:
        """
        Processes a request for the Multi-File Code Generation Agent.
        For a stub, this will be a simple acknowledgment.
        """
        logging.info(f"'{self.name}' received request: {request}")
        response_text = (
            f"Acknowledged. This is the {self.name}. "
            f"I have received the following task: '{request}'. Ready to generate multi-file code."
        )
        logging.info(f"'{self.name}' responding.")
        return response_text

if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
