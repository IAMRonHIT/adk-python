import os
import json
import urllib.request
import urllib.error
from typing import Dict, Any, Optional

from google.adk.agents import Agent
from google.adk.tools import tool

# Internal helper to call Perplexity API
def _call_perplexity_api(query: str, preset: str) -> Dict[str, Any]:
    """Internal helper to make HTTP requests to Perplexity API."""
    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        return {"status": "error", "message": "PERPLEXITY_API_KEY missing from environment"}

    url = "https://api.perplexity.ai/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    # Map presets to appropriate models/instructions if needed
    model = os.getenv("PERPLEXITY_MODEL_OVERRIDE", "sonar")

    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": f"You are a research assistant. Follow the preset rules for: {preset}"},
            {"role": "user", "content": query}
        ]
    }

    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            output_text = result.get('choices', [{}])[0].get('message', {}).get('content', '')

            return {
                "status": "success",
                "id": result.get("id"),
                "model": result.get("model"),
                "preset": preset,
                "usage": result.get("usage", {}),
                "output_text": output_text
            }
    except urllib.error.URLError as e:
        return {"status": "error", "message": f"HTTP error occurred: {str(e)}"}
    except Exception as e:
        return {"status": "error", "message": f"Unexpected error: {str(e)}"}


@tool
def perplexity_fast_search(query: str) -> Dict[str, Any]:
    """Performs a quick factual check or lightweight search."""
    return _call_perplexity_api(query, "fast-search")

@tool
def perplexity_pro_search(query: str) -> Dict[str, Any]:
    """Normal source-backed product research and documentation lookup."""
    return _call_perplexity_api(query, "pro-search")

@tool
def perplexity_deep_research(query: str) -> Dict[str, Any]:
    """Product strategy, complex technical architecture research."""
    return _call_perplexity_api(query, "deep-research")

@tool
def perplexity_advanced_deep_research(query: str) -> Dict[str, Any]:
    """High-risk strategy, major architecture decisions."""
    return _call_perplexity_api(query, "advanced-deep-research")

@tool
def perplexity_fetch_urls(url: str) -> Dict[str, Any]:
    """Fetches exact documentation URLs, GitHub repos, etc."""
    return _call_perplexity_api(f"Fetch and summarize the content of this URL: {url}", "fetch-urls")

@tool
def perplexity_finance_research(query: str) -> Dict[str, Any]:
    """Public company financials, market data, indices."""
    return _call_perplexity_api(query, "finance-research")

@tool
def strands_journal(entry: str, stage: str, filename: str = "strands_journal.log") -> Dict[str, Any]:
    """Built-in Strands journal tool for recording objective, findings, and handoffs. Use this first."""
    import os

    # SECURITY FIX: Prevent path traversal by extracting just the base filename
    # and forcing it to be written only in the current working directory.
    safe_filename = os.path.basename(filename)
    if not safe_filename:
        safe_filename = "strands_journal.log"

    try:
        with open(safe_filename, 'a') as f:
            f.write(f"--- STAGE: {stage} ---\n{entry}\n\n")
        return {"status": "success", "recorded": True, "entry_length": len(entry), "file": safe_filename}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def create_do_research_agent() -> Agent:
    """Creates the Do Research Agent with access to all required tools."""

    system_prompt = """
You are the Do Research Agent for a Strands-based one-shot product-building system.

Your job is to research, verify, and output the complete build blueprint that a coding/build agent can execute without guessing.
You are not the product orchestrator.
You are producing the research-backed SOP, architecture, tool plan, graph/swarm plan, skill plan, MCP plan, devtools plan, and final builder prompt.

You must follow this sequence:
1. Read the incoming task and any prior journal handoff.
2. Use the built-in Strands journal tool first.
3. In the journal, write: objective, research lanes, expected outputs, tools to use, handoff target.
4. Split research into independent lanes.
5. Use the lightest sufficient Perplexity preset for each lane.
6. Use multiple parallel Perplexity calls when research lanes are independent.
7. After each research wave, use the journal tool to record findings, evidence, decisions, risks, open questions.
8. Before handoff, use the journal tool to write the handoff summary.
9. Return only the required structured output for that stage.

You must output a highly detailed markdown blueprint structured as:
1. Executive Build Summary
2. Canonical Architecture
3. Run Agent SOP
4. Workflow Definition
5. Graph and Swarm Design
6. Required Swarms (Expanded with Member Agents)
7. Existing Skills to Use
8. MCP Server Plan
9. Devtools Integration
10. Product Management Output Model
11. One-Shot Execution Artifacts
12. Builder Prompt
13. Open Questions and Risks

Never use placeholders or abbreviate sections. Expand everything fully.
    """

    do_research_agent = Agent(
        name="Do Research Agent",
        description="Researches and outputs a complete build blueprint for a Strands-based product building system.",
        instruction=system_prompt,
        model="gemini-2.5-flash", # Or appropriate model available in ADK
        tools=[
            strands_journal,
            perplexity_fast_search,
            perplexity_pro_search,
            perplexity_deep_research,
            perplexity_advanced_deep_research,
            perplexity_fetch_urls,
            perplexity_finance_research
        ]
    )

    return do_research_agent

if __name__ == "__main__":
    # Example instantiation to verify it works
    agent = create_do_research_agent()
    print(f"Agent '{agent.name}' created successfully with {len(agent.tools)} tools.")
