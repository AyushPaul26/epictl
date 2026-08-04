import requests
import json
from pathlib import Path
from ..constants import TABLE_CODE_VALIDATION_FUNCTION_DEFINITION


def validate_code(
    bpm_data: dict,
    session: requests.Session,
    base_url: str,
    code: str | None = None,
    bodyfile: Path | None = None,
    manifest_data: dict | None = None,
) -> dict:
    """Validate the code.

    Args:
        bpm_data: The data of the BPM to validate the code for.
        session: The session to use to validate the code.
        base_url: The base URL to use to validate the code.
        code: The code to validate.
        bodyfile: The body code file to validate.
        manifest_data: The manifest data to validate the code for.
    Returns:
        A json object containing the validation results.
    """
    # update the code validation function defintion with specific values based on the bpm data
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["id"] = bpm_data[
        "BpMethodCode"
    ]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["alias"] = bpm_data[
        "BpMethodCode"
    ].replace(".Update", "")
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] = bpm_data[
        "BpMethodCode"
    ].split(".")[-2]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["method"] = ""
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Name"] = (
        "tt" + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    )
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"][
        "name"
    ] = TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"][
        "typeName"
    ] = (
        "System.Collections.Generic.List"
        + "<Erp.Bpm.TempTables."
        + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
        + "TempRow>"
    )
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"][
        "rowTypeName"
    ] = (
        "Erp.Bpm.TempTables."
        + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
        + "TempRow"
    )
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"][
        "linqRowTypeName"
    ] = (
        "Erp.Tables."
        + TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
    )
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"][
        "columns"
    ] = manifest_data["epictl"]["columns"]
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"][
        "keyColumns"
    ] = manifest_data["epictl"]["keyColumns"]
    # serialize the Type field value
    TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"] = (
        json.dumps(
            TABLE_CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][0]["Type"]
        )
    )
    final_json = json.dumps(TABLE_CODE_VALIDATION_FUNCTION_DEFINITION)

    if not final_json:
        raise Exception(
            "Failed to serialize the code validation function definition"
        )

    if bodyfile:
        try:
            code = bodyfile.read_text()
        except Exception as e:
            raise Exception(
                f"Could not read body file: {bodyfile}. Error: {e}. Try using the --bodyfile option."
            )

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
        json=payload,
    )

    if response.status_code != 200:
        raise Exception(
            f"Failed to validate code: {response.status_code} {response.text}"
        )

    return response.json()


def find_entity(
    entities: list[dict], entity_id: str, key: str = "SysRowID"
) -> dict | None:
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
