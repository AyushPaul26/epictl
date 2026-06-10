import os
import json
import requests
from ...client.constants import HOME_DIR, CWD, CODE_VALIDATION_FUNCTION_DEFINITION, TABLE_CODE_VALIDATION_FUNCTION_DEFINITION


def get_directives(entity_type, entity_id, get_fn) -> list[dict]:
    """Get the directives for the given entity.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
    Returns:
        The directives for the given entity.
    """
    match entity_type:
        case "bom":
            boms = get_fn("bom")["returnObj"]["BpMethodList"]
            return find_entity(boms, entity_id)
        case "table":
            tables = get_fn("table")["returnObj"]["BpMethodList"]
            return find_entity(tables, entity_id)
        case _:
            return None # no directives for this entity type


def get_bom_id(entity_type: str, parent_id: str) -> str:
    """Get the BOM ID for the given entity.

    Args:
        entity_type: The type of entity to get.
        parent_id: The ID of the parent entity to get.
    Returns:
        The BOM ID for the given entity.
    """
    # might not need this is getting the bom id from the manifest file only
    if parent_id:
        return parent_id
    elif entity_type == "bom":
        with open(os.path.join(HOME_DIR, "manifest.json"), "r") as f:
            manifest_data = json.load(f)
        return manifest_data["epictl"]["bomId"]
    else:
       raise Exception("No parent ID provided, or entity type is not BOM")


def get_table_id(entity_type: str, parent_id: str) -> str:
    """Get the table ID for the given entity.

    Args:
        entity_type: The type of entity to get.
        parent_id: The ID of the parent entity to get.
    Returns:
        The table ID for the given entity.
    """
    # might not need this is getting the table id from the manifest file only
    if parent_id:
        return parent_id
    elif entity_type == "table":
        with open(os.path.join(HOME_DIR, "manifest2.json"), "r") as f:
            manifest_data = json.load(f)
        return manifest_data["epictl"]["tableId"]
    else:
        raise Exception("No parent ID provided, or entity type is not TABLE")

    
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


def validate_code(
    bpm_data: dict,
    session: requests.Session,
    base_url: str,
    code: str | None = None,
    entity_type: str = "bom",
    body_file: str | None = None,
    manifest_data: dict | None = None,
    parent_type: str | None = None,
    output: str = "table",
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
    if parent_type == "bom":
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

    else: 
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