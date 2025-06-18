import logging
from google.adk.agents import LlmAgent
from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from google.adk.tools import FunctionTool # For wrapping the exposed method
from vertexai.preview import rag # As per ADK RAG sample

from typing import Any # For type hinting fields

# Placeholder for the actual RAG corpus ID - replace with a real one for actual RAG calls
RAG_CORPUS_ID_PLACEHOLDER = "projects/YOUR_PROJECT/locations/YOUR_LOCATION/ragCorpora/YOUR_CORPUS_ID"

class RAGKnowledgeAgent(LlmAgent):
    """
    Maintains and queries a medical knowledge base using RAG.
    Indexes literature/guidelines, performs semantic search, and provides attributed answers.
    """

    # Pydantic model config to allow arbitrary types like VertexAiRagRetrieval, FunctionTool
    model_config = {"arbitrary_types_allowed": True}

    # Declaring fields for Pydantic
    internal_rag_tool: Any = None
    exposed_query_tool: Any = None

    name: str = "rag_knowledge_agent"
    description: str = "Maintains and queries a medical knowledge base using RAG. Indexes literature/guidelines, performs semantic search, and provides attributed answers."
    model: str = "gemini-2.5-pro-latest" # Project's standard model placeholder
    instruction: str = """
You are the RAG Knowledge Agent. Your primary role is to answer questions based on a vast medical knowledge base.
When a user asks you a question, use the 'retrieve_medical_knowledge' tool to find relevant documents and information to construct your answer.
Provide concise, fact-based answers with source attribution if available from the RAG tool.
If the knowledge base does not contain relevant information, state that clearly.
If you are called via your 'query_knowledge_base' tool by another system/agent, that means they are directly asking you to perform a RAG query with the provided text.
"""

    def __init__(self, **kwargs): # Allow model, name, etc., to be passed or rely on class vars
        # Ensure 'tools' is not passed up if we are defining it here based on instance methods
        # However, LlmAgent's __init__ takes 'tools'. We need to set self.tools *after* super().__init__
        # if tools depend on instance methods, or prepare them before.
        # For this setup, tools are defined after super().__init__ and then assigned to self.tools.
        # LlmAgent will pick up self.tools.

        passed_tools = kwargs.pop('tools', None) # Remove tools from kwargs if passed, handle manually
        super().__init__(**kwargs)

        # 1. Tool for this agent's LLM to use internally for its own RAG-based responses
        self.internal_rag_tool = VertexAiRagRetrieval(
            name="retrieve_medical_knowledge",
            description="Retrieves information from the medical knowledge base using RAG when this agent is processing a query.",
            rag_resources=[
                rag.RagResource(
                    rag_corpus=RAG_CORPUS_ID_PLACEHOLDER,
                    # Optionally, specify rag_custom_prompt_template_id for custom prompts
                )
            ],
            similarity_top_k=3, # Default is 5
            vector_distance_threshold=0.5, # Default is 1.0 (no threshold)
        )
        logging.info(f"Initialized internal_rag_tool for {self.name}")

        # 2. Tool this agent EXPOSES to other agents (wraps a method of this instance)
        self.exposed_query_tool = FunctionTool(
            func=self.query_knowledge_base # Renamed method
            # name is derived from func.__name__
            # description is derived from func.__doc__
        )
        logging.info(f"Initialized exposed_query_tool for {self.name} (tool name: '{self.exposed_query_tool.name}', description: '{self.exposed_query_tool.description}')")

        # Assign tools that this agent can use (for its own LLM) and expose (for others)
        # LlmAgent base class expects `self.tools` to be a list of tool objects.
        # If tools were passed in kwargs, decide how to merge them or if these are exclusive.
        # For this agent, its core function revolves around these tools.
        current_tools = [self.internal_rag_tool, self.exposed_query_tool]
        if passed_tools:
            # If tools were somehow passed in, merge them (e.g. for testing/mocking)
            # This is unlikely for this specific agent's design.
            current_tools.extend(passed_tools)
            logging.warning(f"Agent {self.name} received tools via kwargs, merging with its defined tools.")

        self.tools = current_tools # This makes the tools available to the LlmAgent's AutoFlow
        logging.info(f"Agent {self.name} initialized with tools: {[getattr(tool, 'name', str(tool)) for tool in self.tools]}")


    async def query_knowledge_base(self, query: str) -> str: # Renamed method
        """
        This method is called when another agent uses the 'query_knowledge_base' tool.
        It directly uses this agent's internal_rag_tool to perform the RAG query and returns results.
        This bypasses re-triggering this agent's own LLM for the query that came via the tool call,
        making it a more direct RAG lookup.
        """
        logging.info(f"RAGKnowledgeAgent: 'query_knowledge_base' (exposed tool) called with query: '{query}'")
        try:
            # Directly execute the internal RAG tool with the query.
            # The VertexAiRagRetrieval tool's execute method expects keyword arguments that match its schema.
            # The schema for VertexAiRagRetrieval is typically a single 'query' string.
            logging.info(f"RAGKnowledgeAgent: Executing internal_rag_tool for query: '{query}'")
            rag_results_dict = await self.internal_rag_tool._execute(query=query) # _execute takes kwargs

            # The result from VertexAiRagRetrieval is a dict with 'answer' and 'context'
            # For now, returning a summary. A real application might format this better.
            answer = rag_results_dict.get("answer", "No direct answer found.")
            # context_docs = rag_results_dict.get("context", [])
            # formatted_context = "\n".join([doc.get("text_content", "") for doc in context_docs])
            # response = f"Answer based on RAG: {answer}\n\nSupporting Context:\n{formatted_context}"

            logging.info(f"RAGKnowledgeAgent: internal_rag_tool executed. Answer: {answer[:100]}...") # Log snippet
            return f"RAG query for '{query}' processed. Answer: {answer}"

        except Exception as e:
            logging.error(f"RAGKnowledgeAgent: Error during internal_rag_tool execution for query '{query}': {e}", exc_info=True)
            return f"Error performing RAG query for '{query}': {str(e)}"

# Basic logging config
if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
