import os
import json
from ...client.constants import HOME_DIR, CWD, CODE_VALIDATION_FUNCTION_DEFINITION, TABLE_CODE_VALIDATION_FUNCTION_DEFINITION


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


def validate_code(entity_type, bpm_data, session, base_url, code) -> dict: 
    """Validate the code.

    Args:
        bpm_data: The data of the BPM to validate the code for.
        session: The session to use to validate the code.
        base_url: The base URL to use to validate the code.
        code: The code to validate.

    Returns:
        A json object containing the validation results.
    """
    
    print("BPM DATA FROM CODE VALIDATION")
    print(json.dumps(bpm_data, indent=2))

    #update the code validation function defintion with specific values based on the bpm data
    if entity_type == "bom":
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["id"] = bpm_data["BpMethodCode"]
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["alias"] = bpm_data["BpMethodCode"]
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] = bpm_data["BpMethodCode"].split(".")[-2]
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["method"] = bpm_data["BpMethodCode"].split(".")[-1]
        CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"] = CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] + "Tableset"
        CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["assembly"] = "Erp.Contracts.BO." + CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
        CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["TypeName"] = "Erp.Tablesets." + CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"]
        CODE_VALIDATION_FUNCTION_DEFINITION["EfxCurrentFunctionId"] = bpm_data["DirectiveID"]

    else: 
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["id"] = bpm_data["BpMethodCode"]
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["alias"] = bpm_data["BpMethodCode"].replace(".Update", "") 
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["name"] = bpm_data["BpMethodCode"].split(".")[-2]
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["method"] = ""
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Name"] = "tt" + TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["name"]
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Type"]["name"] =  TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["name"]
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Type"]["typeName"] = "System.Collections.Generic.List" + "<Erp.Bpm.TempTables." + TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["name"] + "TempRow>"
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Type"]["rowTypeName"] = "Erp.Bpm.TempTables." + TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["name"] + "TempRow"
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Type"]["linqRowTypeName"] = "Erp.Tables." + TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Target"]["name"]
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Type"]["columns"] = bpm_data["epictl"]["columns"]
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITIONS["Arguments"][0]["Type"]["keyColumns"] = bpm_data["epictl"]["keyColumns"]


    cv = update_code_validation_function_definition(entity_type, bpm_data)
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