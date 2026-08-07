import copy
import json
from pathlib import Path

import requests

from ..constants import TABLE_CODE_VALIDATION_FUNCTION_DEFINITION


def validate_code(
    bpm_data: dict,
    session: requests.Session,
    base_url: str,
    company: str,
    code: str | None = None,
    bodyfile: Path | None = None,
    manifest_data: dict | None = None,
) -> dict:
    """Validate the code.

    Args:
        bpm_data: The data of the BPM to validate the code for.
        session: The session to use to validate the code.
        base_url: The base URL to use to validate the code.
        company: The Epicor company ID used in OData paths.
        code: The code to validate.
        bodyfile: The body code file to validate.
        manifest_data: The manifest data to validate the code for.
    Returns:
        A json object containing the validation results.
    """
    if manifest_data is None:
        raise Exception(
            "manifest_data is required to validate data directive code"
        )

    function_definition = copy.deepcopy(
        TABLE_CODE_VALIDATION_FUNCTION_DEFINITION
    )
    function_definition["Target"]["id"] = bpm_data["BpMethodCode"]
    function_definition["Target"]["alias"] = bpm_data["BpMethodCode"].replace(
        ".Update", ""
    )
    function_definition["Target"]["name"] = bpm_data["BpMethodCode"].split(
        "."
    )[-2]
    function_definition["Target"]["method"] = ""
    function_definition["Arguments"][0]["Name"] = (
        "tt" + function_definition["Target"]["name"]
    )
    function_definition["Arguments"][0]["Type"]["name"] = function_definition[
        "Target"
    ]["name"]
    function_definition["Arguments"][0]["Type"]["typeName"] = (
        "System.Collections.Generic.List"
        + "<Erp.Bpm.TempTables."
        + function_definition["Target"]["name"]
        + "TempRow>"
    )
    function_definition["Arguments"][0]["Type"]["rowTypeName"] = (
        "Erp.Bpm.TempTables."
        + function_definition["Target"]["name"]
        + "TempRow"
    )
    function_definition["Arguments"][0]["Type"]["linqRowTypeName"] = (
        "Erp.Tables." + function_definition["Target"]["name"]
    )
    function_definition["Arguments"][0]["Type"]["columns"] = manifest_data[
        "epictl"
    ]["columns"]
    function_definition["Arguments"][0]["Type"]["keyColumns"] = manifest_data[
        "epictl"
    ]["keyColumns"]
    function_definition["Arguments"][0]["Type"] = json.dumps(
        function_definition["Arguments"][0]["Type"]
    )
    final_json = json.dumps(function_definition)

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
        f"{base_url}/api/v2/odata/{company}/Ice.BO.BpMethodSvc/ValidateCustomCode",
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
