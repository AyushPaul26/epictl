import os
import json
from ...client.constants import HOME_DIR, CODE_VALIDATION_FUNCTION_DEFINITION, CWD


def get_bom_id(entity_type: str, entity_id: str, bom_id: str | None = None) -> str:
    """Get the BOM ID for the given entity.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        bom_id: The BOM ID to use.
    Returns:
        The BOM ID for the given entity.
    """
    if bom_id:
        return bom_id
    elif entity_type == "bpm":
        with open(os.path.join(HOME_DIR, "manifest.json"), "r") as f:
            manifest_data = json.load(f)
        return manifest_data["bomId"]
    else:
        return entity_id

def get_table_id(entity_type: str, entity_id: str, parent_id: str | None = None) -> str:
    """Get the table ID for the given entity.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        parent_id: The ID of the parent entity to get the child entities from.
    Returns:
        The table ID for the given entity.
    """
    if parent_id is not None:
        return parent_id
    elif entity_id is not None:
        return entity_id
    else:
        raise Exception("No entity ID or parent ID provided")

    
def find_entity(entities: list[dict], entity_id: str, key: str = "SysRowID") -> dict | None:
    """Find the entity in the list of entities.

    Args:
        entities: The list of entities to search through.
        entity_id: The ID of the entity to find.
        key: The key to use to find the entity.
    Returns:
        The entity if found, None otherwise.
    """
    for entity in entities:
        if entity[key] == entity_id:
            return entity
    return None


def validate_code(body_file, session, base_url, describe_fn, bpm_id = None) -> dict: 
    """Validate the code.

    Args:
        body_file: The file path to the body code file.
        bpm_id: The ID of the BPM to validate the code for.
        output: The output format to use.
        code: The code to validate.

    Returns:
        A json object containing the validation results.
    """

    with open(body_file, "r") as f:
        code = f.read()

    #get bpm id using manifest file if bpm_id is not provided
    if bpm_id is None:
        with open(os.path.join(HOME_DIR, "manifest.json"), "r") as f:
            manifest_data = json.load(f)
        bpm_id = manifest_data["bpmConfig"]["DirectiveID"]

    #get bpm data
    bpm_data = describe_fn("bpm", bpm_id)[1][0]
    if bpm_data is None:
        raise Exception(f"BPM {bpm_id} not found")

    #update the code validation function defintion with specific values
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["id"] = bpm_data["BpMethodCode"]
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["alias"] = bpm_data["BpMethodCode"]
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] = bpm_data["BpMethodCode"].split(".")[-2]
    CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["method"] = bpm_data["BpMethodCode"].split(".")[-1]
    CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"] = CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] + "Tableset"
    CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["assembly"] = "Erp.Contracts.BO." + CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["TypeName"] = "Erp.Tablesets." + CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"]
    CODE_VALIDATION_FUNCTION_DEFINITION["EfxCurrentFunctionId"] = bpm_data["DirectiveID"]

    #write and read the code validation function definition to and from the file. Gets it in the correct format for api call
    with open(os.path.join(CWD, "code_validation.json"), "w") as f:
        json.dump(CODE_VALIDATION_FUNCTION_DEFINITION, f, indent=2)
    
    with open(os.path.join(CWD, "code_validation.json"), "r") as f:
        cv = json.load(f)

    # Find the ds argument and serialize ONLY its Type field
    for arg in cv["Arguments"]:
        if arg.get("Name") == "ds":
            arg["Type"] = json.dumps(
                arg["Type"]
            )

    # Final serialization of the whole payload
    final_json = json.dumps(cv)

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