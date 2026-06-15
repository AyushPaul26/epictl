import requests
import json
from ..constants import TABLE_CODE_VALIDATION_FUNCTION_DEFINITION

def validate_code(
    bpm_data: dict,
    session: requests.Session,
    base_url: str,
    code: str | None = None,
    body_file: str | None = None,
    manifest_data: dict | None = None,
    parent_type: str | None = None,
    output: str = "json",
) -> dict:
    """Validate the code.

    Args:
        bpm_data: The data of the BPM to validate the code for.
        session: The session to use to validate the code.
        base_url: The base URL to use to validate the code.
        code: The code to validate.
        entity_type: The type of entity to validate the code for.
        output: The output format to use.
    Returns:
        A json object containing the validation results.
    """

    #update the code validation function defintion with specific values based on the bpm data
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["id"] = bpm_data["BpMethodCode"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["alias"] = bpm_data["BpMethodCode"].replace(".Update", "") 
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] = bpm_data["BpMethodCode"].split(".")[-2]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["method"] = ""
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Name"] = "tt" + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]["name"] =  TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]["typeName"] = "System.Collections.Generic.List" + "<Erp.Bpm.TempTables." + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] + "TempRow>"
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]["rowTypeName"] = "Erp.Bpm.TempTables." + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] + "TempRow"
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]["linqRowTypeName"] = "Erp.Tables." + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]["columns"] = manifest_data["epictl"]["columns"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]["keyColumns"] = manifest_data["epictl"]["keyColumns"]

    #serialize the Type field value
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"] = json.dumps(
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]
    )
    final_json = json.dumps(TABLE_CODE_VALIDATION_FUNCTION_DEFINITION)

    if not final_json:
        raise Exception("Failed to serialize the code validation function definition")

    if body_file:
        with open(body_file, "r") as f:
            code = f.read()

    code = code.replace("\n", "\r\n")
    code = {
        "Code": code,
        "IsCondition": False,
    }

    payload = {
        "codeSnippetWithScope": json.dumps(code),
        "functionDefinition": final_json,
        "isAsync": False,
    }

    response = session.post(
        f"{base_url}/api/v2/odata/165371/Ice.BO.BpMethodSvc/ValidateCustomCode",
        json=payload
    )
    
    if response.status_code != 200:
        raise Exception(f"Failed to validate code: {response.status_code} {response.text}")

    
    return response.json()