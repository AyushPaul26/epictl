import requests
import json
from ..constants import CODE_VALIDATION_FUNCTION_DEFINITION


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

    print("VALIDATING CODE PARAMS")
    print("BPM DATA: ", bpm_data)
    print("SESSION: ", session)
    print("BASE URL: ", base_url)
    print("CODE: ", code)
    print("BODY FILE: ", body_file)
    print("MANIFEST DATA: ", manifest_data)
    print("PARENT TYPE: ", parent_type)
    print("OUTPUT: ", output)

    #update the code validation function defintion with specific values based on the bpm data

    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["id"] = bpm_data["BpMethodCode"]
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["alias"] = bpm_data["BpMethodCode"]
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] = bpm_data["BpMethodCode"].split(".")[-2]
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["method"] = bpm_data["BpMethodCode"].split(".")[-1]
    CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"] = CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] + "Tableset"
    CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["assembly"] = "Erp.Contracts.BO." + CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["TypeName"] = "Erp.Tablesets." + CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"]
    CODE_VALIDATION_FUNCTION_DEFINITION["EfxCurrentFunctionId"] = bpm_data["DirectiveID"]

    #serialize the ds field value
    for arg in CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"]:
        if arg.get("Name") == "ds":
            arg["Type"] = json.dumps(
                arg["Type"]
            )
    final_json = json.dumps(CODE_VALIDATION_FUNCTION_DEFINITION)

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