# Defines the Voice Communication Agent

import logging
from google.adk.agents import LlmAgent

class VoiceCommunicationAgent(LlmAgent):
    """
    Handles phone-based interactions. Initiates outbound calls via VAPI,
    navigates IVR, conducts prior authorization calls, schedules appointments.
    """
    name: str = "voice_communication_agent"
    description: str = (
        "Handles phone-based interactions. Initiates outbound calls via VAPI, "
        "navigates IVR, conducts prior authorization calls, schedules appointments."
    )
    instruction: str = (
        "You are the Voice Communication Agent. You have received a task. "
        "Acknowledge receipt of the task and state your role. "
        "The specific task details will be provided in the request."
    )

    def __init__(self, model: str):
        super().__init__(model=model)
        # name, description, instruction are now class attributes.
        # Model is passed to LlmAgent's __init__

    async def run(self, request: str) -> str:
        """
        Processes a request for the Voice Communication Agent.
        For a stub, this will be a simple acknowledgment.
        """
        logging.info(f"'{self.name}' received request: {request}")
        response_text = (
            f"Acknowledged. This is the {self.name}. "
            f"I have received the following task: '{request}'. Ready to handle voice communications."
        )
        logging.info(f"'{self.name}' responding.")
        return response_text

if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
