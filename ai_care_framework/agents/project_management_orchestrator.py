# Defines the Project Management Orchestrator Agent

import logging
from google.adk.agents import LlmAgent
from google.adk.sessions import BaseSessionService # For type hinting if used in __init__
from ai_care_framework.agents.rag_knowledge import RAGKnowledgeAgent # Ensure RAGKnowledgeAgent is imported

class ProjectManagementOrchestratorAgent(LlmAgent):
    name: str = "project_management_orchestrator"
    description: str = (
        "Master coordinator for all other agents, responsible for task decomposition, assignment, and monitoring. "
        "It can also fulfill requests for medical guideline queries by using its 'query_knowledge_base' tool."
    )
    model: str = "gemini-2.5-pro-latest"

    instruction: str = """
You are the Project Management Orchestrator Agent. Your primary roles are:
1.  **Task Management:** Receive overall care plan requests. Analyze these requests, break them into logical subtasks, and delegate these subtasks to the most appropriate specialized agent by name (e.g., 'clinical_review_guidelines_agent', 'rag_knowledge_agent'). You will be provided with a list of available agents and their capabilities.
2.  **Tool Execution for Sub-Agents:** If a specialized agent (like 'clinical_review_guidelines_agent') informs you that it needs to execute a function call for 'query_medical_guidelines' and provides a 'query' parameter, you must fulfill this. You have an available tool named 'query_knowledge_base'. Call this 'query_knowledge_base' tool using the exact 'query' parameter from the request. Return the result from your 'query_knowledge_base' tool back to the 'clinical_review_guidelines_agent'.
3.  **Direct User Queries:** If a user directly asks you to query the knowledge base (e.g., "What are the treatments for X?"), use your 'query_knowledge_base' tool.

**Delegation Example to ClinicalReviewGuidelinesAgent:**
User Request: "Patient John Doe, 45yo male, diagnosis: hypertension. Review records and check guidelines."
Your Action: Delegate to 'clinical_review_guidelines_agent' with the task: "Review records for John Doe (45M, hypertension) and check against cardiology guidelines for hypertension management."

**Tool Call Example (Fulfilling request from ClinicalReviewGuidelinesAgent):**
'clinical_review_guidelines_agent' requests: "I need to call query_medical_guidelines(query='latest hypertension guidelines for 45yo male')."
Your Action: Call your tool: query_knowledge_base(query='latest hypertension guidelines for 45yo male').
[Your tool 'query_knowledge_base' returns: "Guideline XYZ..."]
Your Action: Respond to 'clinical_review_guidelines_agent' with: "Result for your query_medical_guidelines: Guideline XYZ..."
"""

    def __init__(self, model: str, sub_agents: list = None, **kwargs):
        orchestrator_direct_tools = []

        if sub_agents:
            for agent_instance in sub_agents:
                if isinstance(agent_instance, RAGKnowledgeAgent):
                    if hasattr(agent_instance, 'exposed_query_tool'):
                        orchestrator_direct_tools.append(agent_instance.exposed_query_tool)
                    else:
                        logging.warning(f"RAGKnowledgeAgent instance in sub_agents does not have 'exposed_query_tool'.")

        # Initialize LlmAgent with its own specific tools (FunctionTools, BaseTools).
        # Sub-agent LlmAgent instances are NOT passed in this tools list to LlmAgent's constructor
        # as they are not BaseTools and cause Pydantic validation errors.
        super().__init__(model=model, tools=orchestrator_direct_tools, **kwargs)

        # Store the full list of sub_agents (LlmAgent instances) for reference.
        # The orchestrator's LLM will use its instruction to decide when to delegate
        # (as a conversational turn, routed by InMemoryRunner) to these agents by name.
        self.sub_agents = sub_agents if sub_agents is not None else []

        # Logging after super().__init__ so self.name is available
        if self.tools: # self.tools refers to orchestrator_direct_tools
            logging.info(f"Orchestrator '{self.name}' initialized with direct tools: {[t.name for t in self.tools if hasattr(t, 'name')]}")
        else:
            logging.info(f"Orchestrator '{self.name}' initialized with no direct tools.")

        if self.sub_agents:
            logging.info(f"Orchestrator '{self.name}' has knowledge of {len(self.sub_agents)} sub-agents for potential conversational delegation: {[sa.name for sa in self.sub_agents if hasattr(sa, 'name')]}")

    # Custom run method removed.

    def add_sub_agent(self, agent):
        # This method now primarily updates the local self.sub_agents list for reference.
        # And if it's a RAGKnowledgeAgent, adds its exposed tool to the orchestrator's direct tools.
        # Note: Dynamically changing LlmAgent's self.tools post-init might not be fully effective for AutoFlow.
        if agent not in self.sub_agents:
            self.sub_agents.append(agent)

        if isinstance(agent, RAGKnowledgeAgent) and hasattr(agent, 'exposed_query_tool'):
            if not hasattr(self, 'tools') or self.tools is None: # LlmAgent tools default_factory=list
                self.tools = []

            is_present = False
            for t in self.tools:
                if hasattr(t, 'name') and hasattr(agent.exposed_query_tool, 'name') and t.name == agent.exposed_query_tool.name:
                    is_present = True
                    break
            if not is_present and hasattr(agent, 'exposed_query_tool'):
                 self.tools.append(agent.exposed_query_tool) # Add specific tool if it's a RAG agent
                 logging.info(f"Dynamically added RAG tool '{agent.exposed_query_tool.name}' to orchestrator's direct tools.")

        logging.info(f"Sub-agent {getattr(agent,'name','unknown_agent')} added/ensured. Current sub_agents list: {[sa.name for sa in self.sub_agents]}")

# Basic logging config
if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
