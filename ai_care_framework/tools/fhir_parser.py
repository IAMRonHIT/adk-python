# Defines a simulated FHIR parsing tool

def parse_fhir_resource(fhir_data: dict) -> dict:
    """
    Parses a FHIR resource (simulated) and extracts key clinical data.
    For now, this is a simulation. It will look for predefined keys in the input dict
    and return a structured dict of extracted information.

    Args:
        fhir_data: A dictionary representing a FHIR resource (e.g., Patient, Observation).
                 Example for simulation: {"resourceType": "Patient", "name": [{"given": ["John"], "family": "Doe"}], "birthDate": "1978-04-05"}
                 Example for simulation: {"resourceType": "Observation", "code": {"text": "Blood Pressure"}, "valueQuantity": {"value": 140, "unit": "mmHg"}, "subject": {"reference": "Patient/JohnDoe"}}

    Returns:
        A dictionary containing extracted clinical information.
        Example: {"patient_name": "John Doe", "dob": "1978-04-05", "resource_type": "Patient"}
        Example: {"observation_type": "Blood Pressure", "value": "140 mmHg", "patient_ref": "Patient/JohnDoe"}
    """
    # Using print for logging in this simple tool function for now.
    # A more robust tool might use the logging module.
    print(f"[Tool: parse_fhir_resource] Received data: {fhir_data}")
    if not isinstance(fhir_data, dict):
        print(f"[Tool: parse_fhir_resource] Error: Input data is not a dictionary. Received: {type(fhir_data)}")
        return {"error": "Input data must be a dictionary representing a FHIR resource.", "received_type": str(type(fhir_data))}

    extracted_info = {"parsed_fhir_status": "simulated_parsing"}

    resource_type = fhir_data.get("resourceType", "Unknown")
    extracted_info["resource_type"] = resource_type

    if resource_type == "Patient":
        name_data_list = fhir_data.get("name", [])
        if name_data_list and isinstance(name_data_list, list) and len(name_data_list) > 0:
            name_data = name_data_list[0] # Take the first name entry
            if isinstance(name_data, dict):
                given_name = " ".join(name_data.get("given", []))
                family_name = name_data.get("family", "")
                if given_name or family_name:
                    extracted_info["patient_name"] = f"{given_name} {family_name}".strip()
        if "birthDate" in fhir_data:
            extracted_info["dob"] = fhir_data.get("birthDate")
        # Pass through custom fields for this simulation
        if "conditions" in fhir_data:
            extracted_info["conditions"] = fhir_data.get("conditions")
        if "medications" in fhir_data:
            extracted_info["medications"] = fhir_data.get("medications")

    elif resource_type == "Observation":
        if "code" in fhir_data and isinstance(fhir_data["code"], dict) and "text" in fhir_data["code"]:
            extracted_info["observation_type"] = fhir_data["code"]["text"]
        if "valueQuantity" in fhir_data and isinstance(fhir_data["valueQuantity"], dict):
            value = fhir_data["valueQuantity"].get("value")
            unit = fhir_data["valueQuantity"].get("unit", "")
            extracted_info["value"] = f"{value} {unit}".strip() if value is not None else "N/A"
        if "subject" in fhir_data and isinstance(fhir_data["subject"], dict) and "reference" in fhir_data["subject"]:
             extracted_info["patient_ref"] = fhir_data["subject"]["reference"]
    else:
        extracted_info["details"] = f"Simulated parsing for resourceType '{resource_type}'. No specific extractors implemented."

    print(f"[Tool: parse_fhir_resource] Extracted info: {extracted_info}")
    return extracted_info
