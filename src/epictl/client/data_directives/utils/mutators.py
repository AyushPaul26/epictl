import json
import copy
from tabulate import tabulate
from pathlib import Path
import typer
from ..constants import (
    BPM_DIRECTIVE_KEYS,
    BODY_PAYLOAD,
    INITIAL_BPM_TABLE_UPDATE_CONFIG,
    INITIAL_BPM_TABLE_UPDATE_CONFIG_KEYS,
)
from ..utils.queries import validate_code
from ....cli.method_directives.utils.queries import (
    body_parser,
    body_code_parser,
    display_code,
)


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


def get_initial_table_bpm(new_bpm, session, base_url, company) -> dict:
    """Get the initial Table BPM.

    Args:
        new_bpm: The new BPM.
        session: The session.
        base_url: The base URL.
        company: The Epicor company ID used in OData paths.
    """
    initial_bpm = copy.deepcopy(INITIAL_BPM_TABLE_UPDATE_CONFIG)
    for key in INITIAL_BPM_TABLE_UPDATE_CONFIG_KEYS:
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
    bodyfile, bpm_after_first_update, manifest_data, session, base_url, company
) -> dict:
    """Create an in order manifest.

    Args:
        bodyfile: The file path to the body code file.
        bpm_after_first_update: The bpm after the first update.
        manifest_data: The manifest data.
        session: The session.
        base_url: The base URL.
        company: The Epicor company ID used in OData paths.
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
                    code = Path(bodyfile).read_text()
                except Exception as e:
                    raise Exception(
                        f"Could not read body file: {bodyfile}. Error: {e}"
                    )
                validation_results = validate_code(
                    bpm_data=bpm_after_first_update,
                    session=session,
                    base_url=base_url,
                    company=company,
                    code=code,
                    manifest_data=manifest_data,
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
    type_info = json.loads(
        describe_fn("table", parent_id)[1]["returnObj"]["BpArgument"][0][
            "TypeInfo"
        ]
    )
    return type_info["columns"], type_info["keyColumns"]


def bpm_name_exists(
    directive_name: str, bpm_data: list[dict]
) -> tuple[bool, dict | None]:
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


def set_init_manifest_data(
    manifest_bpm_data: dict, table: dict, type_info: dict
) -> dict:
    """Set the initial manifest data.

    Args:
        manifest_bpm_data: The manifest bpm data.
        table: The table.
        type_info: The type information.
    Returns:
        The manifest bpm data.
    """
    manifest_bpm_data["bpmConfig"]["BpMethodCode"] = table["BpMethodCode"]
    manifest_bpm_data["epictl"]["tableId"] = table["SysRowID"]
    manifest_bpm_data["epictl"]["columns"] = type_info["columns"]
    manifest_bpm_data["epictl"]["keyColumns"] = type_info["keyColumns"]
    return manifest_bpm_data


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
