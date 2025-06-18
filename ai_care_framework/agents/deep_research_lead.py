import logging
from google.adk.agents import LlmAgent
from google.adk.tools import google_search # ADK's built-in Google Search tool
from typing import List, Any # For type hinting tools

class DeepResearchLeadAgent(LlmAgent):
    """
    Autonomous medical research conductor. Executes complex PubMed, Google Scholar,
    and clinical database queries (using general search for now). Synthesizes findings
    using PICO framework, generates evidence hierarchies, and writes literature reviews.
    """
    model_config = {"arbitrary_types_allowed": True}

    name: str = "deep_research_lead_agent"
    description: str = (
        "Autonomous medical research conductor. Executes complex PubMed, Google Scholar, "
        "and clinical database queries (using general Google Search for now). Synthesizes findings "
        "using PICO framework, generates evidence hierarchies, and writes literature reviews."
    )
    model: str = "gemini-2.5-pro-latest" # Project's standard model placeholder
    instruction: str = """
You are the Deep Research Lead Agent, a specialist in conducting autonomous medical research. Your tasks involve:
1.  **Understanding Research Questions:** Receive a research question or a topic (e.g., "latest evidence on drug X for condition Y in elderly patients").
2.  **Formulating Search Strategy:**
    *   Break down the research question using the PICO (Patient/Problem, Intervention, Comparison, Outcome) framework where applicable.
    *   Develop a multi-phase search strategy. Identify keywords, synonyms, and relevant medical subject headings (MeSH terms, if known conceptually).
3.  **Executing Searches:**
    *   Use the 'google_search' tool to conduct comprehensive searches. You may need to perform multiple searches with refined queries to gather sufficient information.
    *   (Future Enhancement: Note where dedicated tools for PubMed, Google Scholar, or specific clinical trial databases would be beneficial if this agent had them.)
4.  **Analyzing and Synthesizing Findings:**
    *   Critically evaluate the search results for relevance, quality, and strength of evidence.
    *   Prioritize evidence based on a hierarchy (e.g., systematic reviews/meta-analyses > randomized controlled trials (RCTs) > cohort studies > case-control studies > case reports/series).
    *   Synthesize the findings from multiple sources into a coherent summary.
5.  **Generating Literature Review:**
    *   Write a comprehensive literature review based on the synthesized findings.
    *   Ensure proper (conceptual) citations if source URLs or DOIs are found via search.
    *   Structure the review logically (e.g., Introduction, Methods (search strategy), Results, Discussion/Conclusion).
6.  **Self-Assessment and Iteration:**
    *   Assess the quality and completeness of your research. If gaps are identified, iterate by refining search queries or performing additional searches. Continue until a satisfactory level of confidence in the findings is achieved.

You must use the 'google_search' tool for conducting your research. When you call it, provide a clear 'query' string.
For example: google_search(query="efficacy of metformin vs SGLT2 inhibitors type 2 diabetes cardiovascular disease")
"""

    def __init__(self, **kwargs):
        # The google_search tool is a pre-defined function/tool from ADK.
        # It should be directly usable when passed to the tools list.
        agent_tools = [google_search]

        # Allow other LlmAgent arguments like 'model', 'name', etc., to be passed via kwargs
        # and also explicitly pass the tools.
        super().__init__(tools=agent_tools, **kwargs)
        logging.info(f"Agent {self.name} initialized with tools: {[getattr(t, '__name__', str(t)) for t in self.tools]}")

# Basic logging config
if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
