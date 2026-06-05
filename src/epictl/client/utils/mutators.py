import json
import copy
from tabulate import tabulate
import typer
from ..constants import BPM_DIRECTIVE_KEYS, BODY_PAYLOAD, INITIAL_BPM_BOM_UPDATE_CONFIG, INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS
from .queries import validate_code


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

    response = session.post(
        f"{base_url}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
        json=payload
    )

    if response.status_code != 200:
        raise Exception(f"First BPM Update Failed: {response.status_code} {response.text}")

    return response

def create_in_order_manifest(entity_type, body_file, bpm_after_first_update, manifest_data, session, base_url, describe_fn) -> dict:
    """Create an in order manifest.

    Args:
        body_file: The file path to the body code file.
        bpm_after_first_update: The bpm after the first update.
        manifest_data: The manifest data.

    Returns:
        The in order manifest.
    """

    manifest_in_order = {}
    validation_results = None
    for key in BPM_DIRECTIVE_KEYS:
        if key == "Body":
            body_payload = copy.deepcopy(BODY_PAYLOAD)
            if body_file: 
                with open(body_file, "r") as f:
                    code = f.read()
                validation_results = validate_code(body_file, session=session, base_url=base_url, describe_fn=describe_fn, bpm_id=bpm_after_first_update["DirectiveID"])
                body_payload["Nodes"][0]["Action"]["Code"] = code
                manifest_in_order[key] = json.dumps(body_payload)
            else:
                manifest_in_order[key] = json.dumps(body_payload)
        else: 
            manifest_in_order[key] = manifest_data["bpmConfig"][key]

    if validation_results and validation_results["returnObj"]["diagnostics"]:
        typer.echo(tabulate(validation_results["returnObj"]["diagnostics"], headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
        raise Exception("Code validation failed")

    if entity_type == "table":
        manifest_in_order["BpMethodCode"] = bpm_after_first_update["BpMethodCode"]
    
    return manifest_in_order