import copy
import json
from pathlib import Path

import requests

from ..constants import CODE_VALIDATION_FUNCTION_DEFINITION


def validate_code(
    bpm_data: dict,
    session: requests.Session,
    base_url: str,
    company: str,
    code: str | None = None,
    bodyfile: Path | None = None,
) -> dict:
    """Validate the code.

    Args:
        bpm_data: The data of the BPM to validate the code for.
        session: The session to use to validate the code.
        base_url: The base URL to use to validate the code.
        company: The Epicor company ID used in OData paths.
        code: The code to validate.
        bodyfile: The body code file to validate.
    Returns:
        A json object containing the validation results.
    """
    function_definition = copy.deepcopy(CODE_VALIDATION_FUNCTION_DEFINITION)
    bp_method_code = bpm_data["bpmConfig"]["BpMethodCode"]
    target_name = bp_method_code.split(".")[-2]
    target_method = bp_method_code.split(".")[-1]

    function_definition["Target"]["id"] = bp_method_code
    function_definition["Target"]["alias"] = bp_method_code
    function_definition["Target"]["name"] = target_name
    function_definition["Target"]["method"] = target_method
    function_definition["EfxCurrentFunctionId"] = bpm_data["bpmConfig"][
        "DirectiveID"
    ]
    function_definition["Arguments"] = copy.deepcopy(
        bpm_data["epictl"]["arguments"]
    )

    for arg in function_definition["Arguments"]:
        if "Type" in arg and not isinstance(arg["Type"], str):
            arg["Type"] = json.dumps(arg["Type"])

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
