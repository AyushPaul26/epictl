import json
import copy
from tabulate import tabulate
import typer
from ..constants import (
    BPM_DIRECTIVE_KEYS,
    BODY_PAYLOAD,
    INITIAL_BPM_BOM_UPDATE_CONFIG,
    INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS,
    BP_TABLE_METHOD_TEMPLATE,
    BP_TABLE_METHOD_TEMPLATE_KEYS,
)
from ..utils.queries import validate_code

#-------------------------------
#Update Utils                   |
#-------------------------------
def get_parent_data(parent_type, parent_id, describe_fn) -> dict:
    """Get the parent data.

    Args:
        parent_type: The type of the parent entity.
        parent_id: The ID of the parent entity.
        describe_fn: The function to describe the parent entity.
    Returns:
        The parent data.
    """
    match parent_type:
        case "bom":
            return describe_fn("bom", parent_id)
        case "table":
            return describe_fn("table", parent_id)
        case _:
            raise Exception(f"Invalid parent type: {parent_type}")

#-------------------------------
#Apply Utils                    |
#-------------------------------
# both BOM and TABLE
def create_new_bpm_payload(entity_type, parent_type, entity_data) -> dict:
    """Create a new BPM payload.

    Args:
        entity_type: The type of entity to create a new BPM for.
        parent_type: The type of the parent entity.
        entity_data: The data for the entity to create a new BPM for.
    """
    if entity_type != "table" and parent_type != "table":
        payload = {
            "bpMethodCode": entity_data[0][0]["BpMethodCode"],
            "directiveType": 1,
            "ds": entity_data[1],
            "source": entity_data[0][0]["Source"],
        }
    else: 
        new_bpm_method = copy.deepcopy(BP_TABLE_METHOD_TEMPLATE)
        for key in BP_TABLE_METHOD_TEMPLATE_KEYS:
            new_bpm_method[key] = entity_data[1]["returnObj"]["BpMethod"][0][key]

        payload = {
            "bpMethodCode": entity_data[0][0]["BpMethodCode"],
            "directiveType": 1,
            "ds": {
                "BpArgument": entity_data[1]["returnObj"]["BpArgument"],
                "BpDirective": entity_data[1]["returnObj"]["BpDirective"],
                "BpMethod": [new_bpm_method],
            },
            "source": entity_data[0][0]["Source"]
        }
    return payload


def get_initial_bom_bpm(new_bpm,session, base_url) -> dict:
    """Get the initial BOM BPM.

    Args:
        new_bpm: The new BPM.
        session: The session.
        base_url: The base URL.
    """
    for key in INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS:
        INITIAL_BPM_BOM_UPDATE_CONFIG[key] = new_bpm[key]

    payload = {
        "ds": {
            "BpDirective": [INITIAL_BPM_BOM_UPDATE_CONFIG],
            "BpMethod": [],
        }
    }
    print("INITIAL BPM BOM PAYLOAD")
    print(json.dumps(payload, indent=2))
    response = session.post(
        f"{base_url}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
        json=payload
    )

    if response.status_code != 200:
        raise Exception(f"First BPM Update Failed: {response.status_code} {response.text}")

    return response

def create_in_order_manifest(parent_type, bodyfile, bpm_after_first_update, manifest_data, session, base_url) -> dict:
    """Create an in order manifest.

    Args:
        bodyfile: The file path to the body code file.
        bpm_after_first_update: The bpm after the first update.
        manifest_data: The manifest data.
        session: The session.
        base_url: The base URL.
        parent_type: The type of the parent entity.
        parent_id: The ID of the parent entity.
    Returns:
        The in order manifest.
    """

    manifest_in_order = {}
    validation_results = None
    for key in BPM_DIRECTIVE_KEYS:
        if key == "Body":
            body_payload = copy.deepcopy(BODY_PAYLOAD)
            if bodyfile: 
                with open(bodyfile, "r") as f:
                    code = f.read()
                validation_results = validate_code(
                    bpm_data=bpm_after_first_update, 
                    session=session, 
                    base_url=base_url, 
                    code=code, 
                    parent_type=parent_type, 
                    manifest_data=manifest_data,
                )
                body_payload["Nodes"][0]["Action"]["Code"] = code
                manifest_in_order[key] = json.dumps(body_payload)
            else:
                manifest_in_order[key] = json.dumps(body_payload)
        else: 
            manifest_in_order[key] = manifest_data["bpmConfig"][key]

    if validation_results and validation_results["returnObj"]["diagnostics"]:
        typer.echo(tabulate(validation_results["returnObj"]["diagnostics"], headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
        raise Exception("Code validation failed")

    if parent_type == "table":
        manifest_in_order["RowMod"] = "A"
    return manifest_in_order


def get_table_columns(parent_id, describe_fn) -> list:
    """Get the columns and key columns of the table.

    Args:
        parent_id: The ID of the parent entity.
        describe_fn: The function to describe the table.

    Returns:
        The columns and key columns of the table.
    """
    type_info = json.loads(describe_fn("table", parent_id)[1]["returnObj"]["BpArgument"][0]["TypeInfo"])
    return type_info["columns"], type_info["keyColumns"] 


def bpm_name_exists(directive_name: str, bpm_data: list[dict]) -> tuple[bool, dict | None]:
    """Check if the bpm name exists in the system.

    Args:
        directive_name: The name of the directive to check.
        bpm_data: The data for the bpm to check.

    Returns:
        True if the bpm name exists, False otherwise.
    """
    for bpm in bpm_data:
        if bpm["Name"] == directive_name:
            return True, bpm
    return False, None