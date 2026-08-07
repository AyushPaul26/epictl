import copy
import json
import typer
from pathlib import Path
from tabulate import tabulate
from .queries import validate_code
from ..constants import (
    INITIAL_BPM_BOM_UPDATE_CONFIG,
    INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS,
    BODY_PAYLOAD,
    BPM_DIRECTIVE_KEYS,
)

from ....cli.method_directives.utils.queries import (
    body_parser,
    body_code_parser,
    display_code,
)


def get_initial_bom_bpm(new_bpm, session, base_url, company) -> dict:
    """Get the initial BOM BPM.

    Args:
        new_bpm: The new BPM.
        session: The session.
        base_url: The base URL.
        company: The Epicor company ID used in OData paths.
    """
    initial_bpm = copy.deepcopy(INITIAL_BPM_BOM_UPDATE_CONFIG)
    for key in INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS:
        initial_bpm[key] = new_bpm[key]
    initial_bpm["Company"] = company

    payload = {
        "ds": {
            "BpDirective": [initial_bpm],
            "BpMethod": [],
        }
    }

    response = session.post(
        f"{base_url}/api/v2/odata/{company}/Ice.BO.BpMethodSvc/Update",
        json=payload,
    )

    if response.status_code != 200:
        raise Exception(
            f"First BPM Update Failed: {response.status_code} {response.text}"
        )

    return response


def create_in_order_manifest(
    bodyfile: Path,
    bpm_after_first_update,
    manifest_data,
    session,
    base_url,
    company,
) -> dict:
    """Create an in order manifest.

    Args:
        bodyfile: The file path to the body code file.
        bpm_after_first_update: The bpm after the first update.
        manifest_data: The manifest data.
        session: The session.
        base_url: The base URL.
        company: The Epicor company ID used in OData paths.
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
                try:
                    code = bodyfile.read_text()
                except Exception as e:
                    raise Exception(
                        f"Could not read body file: {bodyfile}. Error: {e}. Try using the --bodyfile option."
                    )
                validation_results = validate_code(
                    bpm_data=manifest_data,
                    session=session,
                    base_url=base_url,
                    company=company,
                    code=code,
                )
                body_payload["Nodes"][0]["Action"]["Code"] = code
                manifest_in_order[key] = json.dumps(body_payload)
            else:
                manifest_in_order[key] = json.dumps(body_payload)
        elif key == "Company":
            manifest_in_order[key] = company
        else:
            manifest_in_order[key] = manifest_data["bpmConfig"][key]

    if validation_results and validation_results["returnObj"]["diagnostics"]:
        typer.echo(
            tabulate(
                validation_results["returnObj"]["diagnostics"],
                headers="keys",
                tablefmt="grid",
                numalign="center",
                stralign="left",
                maxcolwidths=50,
            )
        )
        raise Exception("Code validation failed")

    return manifest_in_order


def set_init_manifest_data(
    manifest_bpm_data: dict, bom: dict, arguments: list[dict]
) -> dict:
    """Set the initial manifest data.

    Args:
        manifest_bpm_data: The manifest bpm data.
        bom: The BOM.
        arguments: The BOM arguments.
    Returns:
        The manifest bpm data.
    """
    manifest_bpm_data["bpmConfig"]["BpMethodCode"] = bom["BpMethodCode"]
    manifest_bpm_data["epictl"]["bomId"] = bom["SysRowID"]
    manifest_bpm_data["epictl"]["arguments"] = arguments
    return manifest_bpm_data


def get_bom_arguments(bom: dict) -> list[dict]:
    """Get the arguments for the BOM.

    Args:
        bom: The BOM.
    Returns:
        The arguments for the BOM.
    """
    arguments = bom[1]["returnObj"]["BpArgument"]
    result = []

    for argument in arguments:
        itm = {}
        itm["Name"] = argument["BpArgumentName"]
        if argument["TypeInfo"]:
            itm["Type"] = argument["TypeInfo"]
        itm["TypeName"] = argument["Type"]
        itm["Direction"] = 0 if argument["Direction"] == "INPUT" else 1
        itm["Kind"] = 1
        result.append(itm)

    return result


def get_code_from_body(body: str, for_extension: bool = False) -> str:
    """Get the code for the clone.

    Args:
        body: The body of the BPM.
    Returns:
        The code for the clone.
    """
    body_code = body_parser(
        body, "<DirectiveStep.Action>", "</DirectiveStep.Action>"
    )
    body_code_lines = body_code_parser(body_code)
    code_lines = display_code(
        body_code_lines,
        len(body_code_lines),
        total_lines=len(body_code_lines),
        for_extension=for_extension,
    )
    return code_lines
