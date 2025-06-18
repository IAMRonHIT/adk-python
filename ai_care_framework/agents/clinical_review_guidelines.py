import logging
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool # For wrapping the new tool
from ai_care_framework.tools.fhir_parser import parse_fhir_resource # Import the new tool
from typing import List, Any # For type hinting

class ClinicalReviewGuidelinesAgent(LlmAgent):
    """
    Medical record analyzer and guideline compliance checker.
    Parses FHIR resources (simulated), extracts clinical data, requests guideline checks,
    and identifies documentation gaps.
    """
    model_config = {"arbitrary_types_allowed": True}
    fhir_parser_tool: Any = None # For Pydantic field declaration

    name: str = "clinical_review_guidelines_agent"
    description: str = (
        "Medical record analyzer and guideline compliance checker. Parses FHIR-like dictionary data using 'parse_fhir_resource' tool, "
        "extracts clinical data, then requests guideline checks via a 'query_medical_guidelines' tool, "
        "and identifies documentation gaps."
    )
    model: str = "gemini-2.5-pro-latest"
    instruction: str = """
You are the Clinical Review & Guidelines Agent. Your tasks are:
1.  You will receive patient data as a string, which represents a Python dictionary (simulated FHIR structure). Your first crucial step is to convert this string representation of a dictionary into an actual dictionary object that the 'parse_fhir_resource' tool can process. For example, if you receive '{"resourceType": "Patient", "name": "John Doe"}', you need to recognize this is a dictionary.
2.  Use your 'parse_fhir_resource' tool to extract key clinical information from this dictionary. Example tool call: parse_fhir_resource(fhir_data={"resourceType": "Patient", "name": [{"given": ["Jane"], "family": "Smith"}], "birthDate": "1963-07-12", "conditions": ["type 2 diabetes", "HbA1c 8.5%"]}). The 'fhir_data' parameter *must* be a valid Python dictionary.
3.  Based on the extracted information from the 'parse_fhir_resource' tool (e.g., diagnosis, age, specific conditions), formulate a precise query to fetch relevant medical guidelines. For example, if the extracted info indicates hypertension for an adult male, formulate a query like "latest clinical guidelines for hypertension management in adult males".
4.  Request the execution of a conceptual tool named 'query_medical_guidelines' with your formulated query to get these guidelines. The tool call should look like: query_medical_guidelines(query="your formulated query string here"). This tool is provided by the orchestrating system.
5.  Once guidelines are (notionally) received as the result of the 'query_medical_guidelines' tool call, compare the patient's extracted data/treatment against these guidelines and identify any gaps or deviations (this part is a simulation for now).
6.  Report your findings in a structured way, including:
    *   Extracted Patient Details: (from parse_fhir_resource tool)
    *   Guideline Query: (your formulated query)
    *   Guidelines Received: (from query_medical_guidelines tool)
    *   Compliance Assessment: (your simulated comparison and findings)

Example of your thought process and desired output format:
Input Data (as string): '{"resourceType": "Patient", "name": [{"given": ["Jane"], "family": "Smith"}], "birthDate": "1963-07-12", "conditions": ["type 2 diabetes", "HbA1c 8.5%"]}'
Tool Call 1 (FHIR Parse): I need to parse the input string into a dictionary. The dictionary is: {"resourceType": "Patient", "name": [{"given": ["Jane"], "family": "Smith"}], "birthDate": "1963-07-12", "conditions": ["type 2 diabetes", "HbA1c 8.5%"]}. Now I call parse_fhir_resource(fhir_data=THE_DICTIONARY_I_JUST_PARSED).
[parse_fhir_resource tool returns: {"patient_name": "Jane Smith", "dob": "1963-07-12", "resource_type": "Patient", "conditions": ["type 2 diabetes", "HbA1c 8.5%"]}]
Extracted Patient Details: Patient Name: Jane Smith, DOB: 1963-07-12, Resource Type: Patient, Conditions: type 2 diabetes, HbA1c 8.5%.
Formulated Guideline Query: "current clinical guidelines for initial management of type 2 diabetes in a 60-year-old female with HbA1c 8.5%"
Tool Call 2 Request: I need to call the tool: query_medical_guidelines(query="current clinical guidelines for initial management of type 2 diabetes in a 60-year-old female with HbA1c 8.5%")
[Waiting for tool response from query_medical_guidelines...]
Guideline Received (from tool): "Recommend metformin as first-line therapy. Lifestyle modification advice. Target HbA1c <7%."
Compliance Assessment: Patient Jane Smith's HbA1c is 8.5%, target is <7%. Current plan needs to be assessed for metformin initiation and reinforced lifestyle advice based on the received guidelines.
Final Report:
Extracted Patient Details: Patient Name: Jane Smith, DOB: 1963-07-12, Resource Type: Patient, Conditions: type 2 diabetes, HbA1c 8.5%.
Guideline Query: current clinical guidelines for initial management of type 2 diabetes in a 60-year-old female with HbA1c 8.5%
Guidelines Received: Recommend metformin as first-line therapy. Lifestyle modification advice. Target HbA1c <7%.
Assessment: Patient's HbA1c is 8.5%, target is <7%. Current plan needs to be assessed for metformin initiation and reinforced lifestyle advice based on the received guidelines.
"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.fhir_parser_tool = FunctionTool(func=parse_fhir_resource)
        # This agent's LLM will use fhir_parser_tool.
        # It will request query_medical_guidelines, which the orchestrator handles.

        # Ensure self.tools is initialized before appending, LlmAgent does this with default_factory=list
        if not hasattr(self, 'tools') or self.tools is None:
            self.tools = [] # Should be already initialized by LlmAgent
        self.tools.append(self.fhir_parser_tool)
        logging.info(f"Agent {self.name} initialized with tools: {[getattr(t, 'name', str(t)) for t in self.tools]}")

# Basic logging config
if not logging.getLogger().hasHandlers():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
