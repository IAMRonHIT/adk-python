# Defines the Medication Savings Browser Agent

import logging
from google.adk.agents import LlmAgent

class MedicationSavingsBrowserAgent(LlmAgent):
    """
    Finds and secures medication discounts. Navigates manufacturer websites,
    completes coupon forms, accesses GoodRx API, downloads discount documentation.
    """
    name: str = "medication_savings_browser_agent"
    description: str = (
        "Finds and secures medication discounts. Navigates manufacturer websites, "
        "completes coupon forms, accesses GoodRx API, downloads discount documentation."
    )
    instruction: str = (
        "You are the Medication Savings Browser Agent. You have received a task. "
        "Acknowledge receipt of the task and state your role. "
        "The specific task details will be provided in the request."
    )

    def __init__(self, model: str):
        super().__init__(model=model)
        # name, description, instruction are now class attributes.
        # Model is passed to LlmAgent's __init__

    async def run(self, request: str) -> str:
        """
        Processes a request for the Medication Savings Browser Agent.
        For a stub, this will be a simple acknowledgment.
        """
        logging.info(f"'{self.name}' received request: {request}")
        response_text = (
            f"Acknowledged. This is the {self.name}. "
            f"I have received the following task: '{request}'. Ready to find medication savings."
        )
        logging.info(f"'{self.name}' responding.")
        return response_text

if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
