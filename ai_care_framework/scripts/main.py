# Main entry point for the AI Care Management Framework

import logging
import asyncio
import uuid

# ADK Core Imports
# from google.adk import Runner # No longer using the generic Runner directly here
from google.adk.runners import InMemoryRunner
from google.adk.sessions import Session # Still used by InMemoryRunner's session_service.create_session return type hint
# from google.adk.agents.invocation_context import InvocationContext # Not manually created
# from google.adk.events import Event # Not manually created
from google.genai import types as genai_types # For creating message content

# Agent Imports
from ai_care_framework.agents.project_management_orchestrator import ProjectManagementOrchestratorAgent
from ai_care_framework.agents.deep_research_lead import DeepResearchLeadAgent
from ai_care_framework.agents.clinical_review_guidelines import ClinicalReviewGuidelinesAgent
from ai_care_framework.agents.medication_savings_browser import MedicationSavingsBrowserAgent
from ai_care_framework.agents.voice_communication import VoiceCommunicationAgent
from ai_care_framework.agents.multi_file_code_generation import MultiFileCodeGenerationAgent
from ai_care_framework.agents.super_memory_integration import SuperMemoryIntegrationAgent
from ai_care_framework.agents.rag_knowledge import RAGKnowledgeAgent, RAG_CORPUS_ID_PLACEHOLDER # Import the new RAG agent and placeholder

# Global variable to store stub agents
stub_agents_list = []
model_name_global = "gemini-2.5-pro-latest" # Global model name

async def run_agent_test(test_name: str, agent_to_run, sample_request_text: str):
    """
    Executes a test run against the provided agent using InMemoryRunner.
    """
    print(f"\n--- Starting Test: {test_name} ---")
    logging.info(f"--- Starting Test: {test_name} ---")
    logging.info(f"Target Agent: {agent_to_run.name}, Request: \"{sample_request_text}\"")

    final_response_parts = []
    app_name_for_runner = "ai_care_framework_app" # Consistent app name

    try:
        runner = InMemoryRunner(agent=agent_to_run, app_name=app_name_for_runner)
        logging.info(f"InMemoryRunner instantiated for agent '{agent_to_run.name}'.")

        user_id_for_test = "test_user_" + str(uuid.uuid4())
        # Session object here is likely google.adk.sessions.Session
        session: Session = await runner.session_service.create_session(
            app_name=app_name_for_runner, # Use consistent app_name
            user_id=user_id_for_test
        )
        logging.info(f"Session created via runner.session_service: {session.id} for user {user_id_for_test}")

        user_content = genai_types.Content(role='user', parts=[genai_types.Part.from_text(text=sample_request_text)])
        logging.info(f"User Request Content prepared: {sample_request_text}")
        print(f"User Request to Agent {agent_to_run.name}: {sample_request_text}")

        logging.info(f"Calling runner.run_async with user_id='{user_id_for_test}', session_id='{session.id}'...")
        async for event in runner.run_async(user_id=user_id_for_test, session_id=session.id, new_message=user_content):
            logging.info(f"Event received: {event.model_dump_json(indent=2, exclude_none=True)}")

            content_data = None
            if hasattr(event, 'content') and event.content:
                content_data = event.content
            elif hasattr(event, 'output_content') and event.output_content: # Seen in some ADK event types
                content_data = event.output_content

            if content_data and isinstance(content_data, genai_types.Content):
                if content_data.parts:
                    for part in content_data.parts:
                        if hasattr(part, 'text') and part.text:
                            final_response_parts.append(part.text)

        logging.info("Finished iterating over runner.run_async() events.")

    except Exception as e_run:
        logging.error(f"Error during run_agent_test for '{test_name}': {e_run}", exc_info=True)
        final_response_parts.append(f"\nError during run_agent_test for '{test_name}': {e_run}\n")

    full_response = "".join(final_response_parts)
    if not full_response:
        logging.warning(f"No response text was collected from runner.run_async() events for test '{test_name}'.")

    print(f"Full Agent Response for {test_name}: {full_response.strip()}")
    print(f"--- Test Finished: {test_name} ---")
    return full_response

async def main_async_runner():
    """
    Main async function to orchestrate agent tests.
    """
    global stub_agents_list, model_name_global
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info("Initializing AI Care Management Framework for InMemoryRunner-based test run...")
    logging.info(f"Using model: {model_name_global} for all agents.")

    # Instantiate all stub agents
    try:
        deep_research_agent = DeepResearchLeadAgent(model=model_name_global)
        clinical_review_agent = ClinicalReviewGuidelinesAgent(model=model_name_global)
        med_savings_agent = MedicationSavingsBrowserAgent(model=model_name_global)
        voice_comm_agent = VoiceCommunicationAgent(model=model_name_global)
        code_gen_agent = MultiFileCodeGenerationAgent(model=model_name_global)
        super_memory_agent = SuperMemoryIntegrationAgent(model=model_name_global)
        # RAG Agent from this subtask's instructions (rag_knowledge.py)
        rag_agent = RAGKnowledgeAgent(model=model_name_global)

        stub_agents_list = [
            deep_research_agent, clinical_review_agent, med_savings_agent,
            voice_comm_agent, code_gen_agent, super_memory_agent, rag_agent # Added RAG agent
        ]
        logging.info(f"{len(stub_agents_list)} stub agents (including RAG) instantiated successfully.")
    except ImportError as e_import:
        logging.error(f"Failed to import required modules, possibly 'vertexai.preview.rag': {e_import}", exc_info=True)
        print(f"ImportError: {e_import}. Ensure google-cloud-aiplatform is installed and RAG_CORPUS_ID is correctly configured if applicable.")
        return # Stop execution if essential imports fail
    except Exception as e:
        logging.error(f"Failed to instantiate stub agents: {e}", exc_info=True)
        raise # Raise other critical errors

    # Test 1 (from previous subtask): Orchestrator Isolated
    # This test is being superseded by the RAG agent test for this subtask.
    # If needed, it can be re-enabled. For now, focusing on the new RAG agent test.

    # New Test for RAGKnowledgeAgent directly (as per subtask instructions)
    logging.info("\n--- Preparing Test for RAGKnowledgeAgent Direct Query ---")
    try:
        rag_test_request = "What are the latest treatments for type 2 diabetes?"
        await run_agent_test(
            test_name="RAG Knowledge Agent Direct Query",
            agent_to_run=rag_agent, # Using the RAG agent instance
            sample_request_text=rag_test_request
        )
    except Exception as e:
        logging.error(f"Failed to run RAG Knowledge Agent test: {e}", exc_info=True)

    # New Test for DeepResearchLeadAgent directly
    logging.info("\n--- Preparing Test for DeepResearchLeadAgent Direct Query ---")
    try:
        # deep_research_agent is already instantiated at the start of main_async_runner
        research_request = "What is the current evidence regarding the efficacy of metformin compared to SGLT2 inhibitors for initial type 2 diabetes management in patients with established cardiovascular disease?"
        await run_agent_test(
            test_name="Deep Research Lead Agent Direct Query",
            agent_to_run=deep_research_agent, # Use the instance created at the start
            sample_request_text=research_request
        )
    except Exception as e:
        logging.error(f"Failed to run Deep Research Lead Agent test: {e}", exc_info=True)

    # New Tests for SuperMemoryIntegrationAgent
    logging.info("\n--- Preparing Tests for SuperMemoryIntegrationAgent ---")
    try:
        # super_memory_agent is already instantiated at the start of main_async_runner
        memory_query_request = "Find successful intervention patterns for elderly patients (70+) with newly diagnosed type 2 diabetes and moderate renal impairment."
        await run_agent_test(
            test_name="Super Memory Agent Query",
            agent_to_run=super_memory_agent, # Use the instance created at the start
            sample_request_text=memory_query_request
        )

        add_memory_request = "Add case: Patient ID S456, de-identified summary: 72yo male, T2DM, eGFR 40, started SGLT2i, HbA1c improved from 9.1% to 7.5% in 6mo with no hypoglycemia. Outcome: Positive. Unique Case ID: case_s456_2024"
        await run_agent_test(
           test_name="Super Memory Agent Add Case",
           agent_to_run=super_memory_agent, # Use the same instance
           sample_request_text=add_memory_request
        )
    except Exception as e:
        logging.error(f"Failed to run Super Memory Integration Agent tests: {e}", exc_info=True)

    # Test: Clinical Review Guidelines Agent (via Orchestrator) using FHIR-like input
    logging.info("\n--- Preparing Test: Clinical Review with FHIR (via Orchestrator) ---")
    try:
        orchestrator_with_subs = ProjectManagementOrchestratorAgent(
            model=model_name_global,
            sub_agents=stub_agents_list # This list includes ClinicalReviewGuidelinesAgent and RAGKnowledgeAgent
        )
        logging.info("Orchestrator (with all sub-agents) instantiated for Clinical Review FHIR test.")

        simulated_fhir_request = {
            "resourceType": "Patient",
            "name": [{"given": ["John"], "family": "Doe"}],
            "birthDate": "1978-04-05",
            "conditions": ["hypertension"],
            "medications": ["Lisinopril"]
        }
        clinical_review_fhir_input_string = str(simulated_fhir_request)

        # This request will go to the orchestrator.
        # Orchestrator's LLM should delegate to ClinicalReviewGuidelinesAgent.
        # ClinicalReviewGuidelinesAgent's LLM should:
        # 1. Call its 'parse_fhir_resource' tool.
        # 2. Formulate a query for guidelines.
        # 3. Request the 'query_medical_guidelines' tool.
        # Orchestrator's LLM should then map this to its own 'query_knowledge_base' tool (from RAGKnowledgeAgent).
        # The result from RAG (simulated/error) goes back to Clinical, which then formulates final response.
        response = await run_agent_test(
            test_name="Clinical Review with FHIR (via Orchestrator)",
            agent_to_run=orchestrator_with_subs,
            sample_request_text=clinical_review_fhir_input_string
        )
        # Conceptual checks for the multi-step flow:
        if "parse_fhir_resource" in response and "query_medical_guidelines" in response and "Simulated RAG response" in response:
            logging.info("SUCCESS (Conceptual): Multi-step delegation for Clinical Review with FHIR likely occurred.")
            print("SUCCESS (Conceptual): Multi-step delegation for Clinical Review with FHIR likely occurred.")
        elif "Missing key inputs argument" in response:
             logging.info("Test hit expected API key/config error during an LLM call.")
        else:
            logging.warning("Full expected delegation flow for Clinical Review not clearly observed in response. Response: " + response)
            print("Full expected delegation flow for Clinical Review not clearly observed in response.")

    except Exception as e:
        logging.error(f"Failed to run Clinical Review with FHIR (via Orchestrator) test: {e}", exc_info=True)

    logging.info("AI Care Management Framework InMemoryRunner-based test run finished.")

if __name__ == "__main__":
    asyncio.run(main_async_runner())
