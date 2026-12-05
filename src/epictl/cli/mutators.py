from __future__ import annotations

from . import app
import typer
import json
from pathlib import Path
from typing import Annotated

from .factory import get_epictl_cli
from ..client.factory import get_epictl_client
from .constants import VALID_ENTITY_TYPES


def describe_error(e: Exception) -> str:
    """Render an exception for the user.

    The client raises plain Exceptions with self-describing messages; anything
    else (a KeyError, for instance) is unreadable without its type.
    """
    return str(e) if type(e) is Exception else f"{type(e).__name__}: {e}"


@app.command()
def update(
    entity_type: str,
    file: Annotated[
        Path, typer.Option(help="The manifest file to update the entity from.")
    ],
    name: Annotated[str | None, typer.Option(help="The name of the entity.")] = None,
    description: Annotated[
        str | None, typer.Option(help="The description of the entity.")
    ] = None,
    bodyFile: Annotated[
        Path | None, typer.Option(help="The file path to the body code file.")
    ] = None,
    isEnabled: Annotated[
        bool | None,
        typer.Option("--enabled/--disabled", help="Whether the entity is enabled."),
    ] = None,
    group: Annotated[
        str | None,
        typer.Option(help="The directive group of the entity. (alias)"),
    ] = None,
    order: Annotated[int | None, typer.Option(help="The order of the entity.")] = None,
    source: Annotated[
        str | None, typer.Option(help="The source of the entity.")
    ] = None,
    reenter_max: Annotated[
        int | None, typer.Option(help="The reenter max of the entity.")
    ] = None,
    preventDeadloops: Annotated[
        bool | None,
        typer.Option(help="Whether the entity has prevent deadloops."),
    ] = None,
    visibilityScope: Annotated[
        int | None, typer.Option(help="The visibility scope of the entity.")
    ] = None,
    company: Annotated[
        int | None, typer.Option(help="The company of the entity.")
    ] = None,
    directiveGroup: Annotated[
        str | None, typer.Option(help="The directive group of the entity.")
    ] = None,
    isUpToDate: Annotated[
        bool | None,
        typer.Option("--updated/--outdated", help="Whether the entity is up to date."),
    ] = None,
    cgccode: Annotated[
        str | None, typer.Option(help="The CGCCode of the entity.")
    ] = None,
    thumbnail: Annotated[
        str | None, typer.Option(help="The thumbnail of the entity.")
    ] = None,
    compilerDiagnostics: Annotated[
        str | None,
        typer.Option(help="The compiler diagnostics of the entity."),
    ] = None,
    bitFlag: Annotated[
        int | None, typer.Option(help="The bit flag of the entity.")
    ] = None,
    rowMod: Annotated[
        str | None, typer.Option(help="The row mod of the entity.")
    ] = None,
    directiveType: Annotated[
        int | None, typer.Option(help="The directive type of the entity.")
    ] = None,
    output: Annotated[
        str,
        typer.Option(help="The output format of the response. (json or text)"),
    ] = "table",
) -> None:
    """Update an existing entity of the given type.

    Args:
        entity_type: The type of entity to update.
        entity_id: The UUID of the entity to update.
        name: The name of the entity.
        description: The description of the entity.
        body: The body of the entity.
        is_enabled: Whether the entity is enabled.
        group: The directive group of the entity.

    Examples:
        epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled T
    """

    try:
        manifest_data = json.load(open(file))
    except Exception as e:
        typer.echo(f"{file} not found: {e}")
        raise typer.Exit(1)

    entity_data = {
        "Name": name if name else None,
        "Description": description if description else None,
        "Body": bodyFile.absolute() if bodyFile else None,
        "IsEnabled": isEnabled if isEnabled is not None else None,
        "Order": order if order and order > 0 else None,
        "Source": source if source else None,
        "ReenterMax": reenter_max if reenter_max and reenter_max > 0 else None,
        "PreventDeadloops": preventDeadloops,
        "VisibilityScope": (
            visibilityScope if visibilityScope and visibilityScope > 0 else None
        ),
        "Company": company if company and company > 0 else None,
        # BpDirective has no "Group" field; --group is an alias for this one.
        "DirectiveGroup": directiveGroup or group or None,
        "IsUpToDate": isUpToDate,
        "CGCCode": cgccode if cgccode else None,
        "Thumbnail": thumbnail if thumbnail else None,
        "CompilerDiagnostics": compilerDiagnostics if compilerDiagnostics else None,
        "BitFlag": bitFlag if bitFlag and bitFlag > 0 else None,
        "RowMod": rowMod if rowMod else None,
        "DirectiveType": (
            directiveType
            if directiveType is not None and directiveType >= 0
            else None
        ),
    }

    if not entity_data:
        typer.secho("No entity data provided, no updates will be made.", err=True)
        raise typer.Exit(0)

    try:
        client = get_epictl_client(manifest_data["epictl"]["parent_type"])
        response, updated = client.update(
            entity_type=entity_type,
            manifest_file_path=file,
            manifest_data=manifest_data,
            entity_data=entity_data,
        )
    except Exception as e:
        typer.secho(
            f"Error updating entity with client: {describe_error(e)}",
            err=True,
        )
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(manifest_data["epictl"]["parent_type"])
        result = cli.update(response=response, updated=updated, entity_type=entity_type)
        if output == "json":
            typer.echo(json.dumps(result, indent=2))
        else:
            typer.echo(result["message"])
    except Exception as e:
        typer.secho(f"Error formatting response for update: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def apply(
    entity_type: str,
    file: Annotated[Path, typer.Option(help="The file to apply the entity from.")],
    bodyfile: Annotated[
        Path | None, typer.Option(help="The file path to the body code file.")
    ] = None,
    directive_type: Annotated[
        int | None,
        typer.Option(help="Type for a new directive (table: 0/1; bom: 1/2/3)."),
    ] = None,
    output: Annotated[
        str,
        typer.Option(help="The output format of the response. (json or text)"),
    ] = "table",
) -> None:
    """Apply an entity to the Epicor system.

    Args:
        entity_type: The type of entity to apply.
        file: The file to apply the entity from.
        bodyfile: The file path to the body code file.
    Examples:
        epictl apply bpm --file manifest.json --bodyfile <body_code_file_path>
    """

    try:
        manifest_data = json.load(open(file))
    except Exception as e:
        typer.secho(f"Error reading manifest file: {e}", err=True)
        raise typer.Exit(1)

    parent_type = manifest_data["epictl"]["parent_type"]

    try:
        if directive_type is not None:
            manifest_data["bpmConfig"]["DirectiveType"] = directive_type
        client = get_epictl_client(parent_type)
        response, updated = client.apply(
            entity_type=entity_type,
            manifest_file_path=file,
            manifest_data=manifest_data,
            parent_type=parent_type,
            bodyfile=bodyfile if bodyfile else None,
        )
    except Exception as e:
        typer.secho(
            f"Error applying entity with client: {describe_error(e)}",
            err=True,
        )
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(parent_type)
        result = cli.apply(response=response, updated=updated, entity_type=entity_type)
        if output == "json":
            typer.echo(json.dumps(result, indent=2))
        else:
            typer.echo(result["message"])
    except Exception as e:
        typer.secho(f"Error formatting response for application: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def delete(
    entity_type: str,
    file: Annotated[
        Path, typer.Option(help="The manifest file to delete the entity from.")
    ] = None,
    output: Annotated[
        str,
        typer.Option(help="The output format of the response. (json or text)"),
    ] = "table",
) -> None:
    """Delete an entity from the Epicor system.

    Args:
        entity_type: The type of entity to delete.
        file: The manifest file to delete the entity from.
    """

    try:
        manifest_data = json.load(open(file))
    except Exception as e:
        typer.secho(f"Error reading manifest file: {e}", err=True)
        raise typer.Exit(1)

    try:
        client = get_epictl_client(manifest_data["epictl"]["parent_type"])
        deleted = client.delete(
            entity_type=entity_type,
            manifest_data=manifest_data,
            manifest_file_path=file,
        )
    except Exception as e:
        typer.secho(
            f"Error deleting entity with client: {describe_error(e)}",
            err=True,
        )
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(manifest_data["epictl"]["parent_type"])
        result = cli.delete(file=file, deleted=deleted, entity_type=entity_type)
        if output == "json":
            typer.echo(json.dumps(result, indent=2))
        else:
            typer.echo(result["message"])
    except Exception as e:
        typer.secho(f"Error formatting response for deletion: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def init_manifest(
    entity_type: Annotated[
        str,
        typer.Argument(
            help="The type of entity to initialize the manifest for. (bom or table)"
        ),
    ],
    parent_id: Annotated[
        str,
        typer.Argument(
            help="The identifier information of the parent entity (SysRowID)."
        ),
    ],
    file: Annotated[
        Path | None, typer.Option(help="The path to the manifest file.")
    ] = None,
    directive_type: Annotated[
        int | None,
        typer.Option(help="Type for a new directive (table: 0/1; bom: 1/2/3)."),
    ] = None,
    output: Annotated[
        str,
        typer.Option(help="The output format of the response. (json or text)"),
    ] = "table",
) -> None:
    """Initialize a manifest for the given entity type.

    Args:
        entity_type: The type of entity to initialize the manifest for.
        file: The path to the manifest file.
        parent_id: The identifier information of the parent entity (SysRowID).
    """
    if parent_id is None:
        raise Exception("Parent identifier information is required")

    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    try:
        client = get_epictl_client(entity_type)
        results, success, duplicate = client.init_manifest(
            parent_id=parent_id, file=file, directive_type=directive_type
        )
    except Exception as e:
        typer.secho(
            f"Error initializing manifest with client: {describe_error(e)}",
            err=True,
        )
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(entity_type)
        result = cli.init_manifest(
            results=results,
            success=success,
            duplicate=duplicate,
            entity_type=entity_type,
        )
        if output == "json":
            typer.echo(json.dumps(result, indent=2))
        else:
            typer.echo(result["message"])
    except Exception as e:
        typer.secho(f"Error formatting response for initialization: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def clone_manifest(
    entity_type: str,
    bpm_id: str,
    parent_id: str,
    manifest_file: Path | None = None,
    code_file: Path | None = None,
    for_extension: bool = False,
    output: Annotated[
        str,
        typer.Option(help="The output format of the response. (json or text)"),
    ] = "table",
) -> None:
    """Clone a manifest for an existing entity.

    Args:
        entity_type: The type of entity to clone the manifest for (bom or table).
        bpm_id: The ID of the BPM to clone the manifest for (DirectiveID).
        parent_id: The identifier information of the parent entity (SysRowID).
        manifest_file: The path to the manifest file.
        code_file: The path to the code file.
        for_extension: Whether to clone the manifest for an extension.
    """
    if parent_id is None:
        raise Exception("Parent SysRowID is required")
    if bpm_id is None:
        raise Exception("BPM DirectiveID is required")

    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    try:
        client = get_epictl_client(entity_type)
        results, code_lines, name, success, duplicate = client.clone_manifest(
            bpm_id=bpm_id,
            parent_id=parent_id,
            manifest_file=manifest_file,
            code_file=code_file,
            for_extension=for_extension,
        )
    except Exception as e:
        typer.secho(
            f"Error cloning manifest with client: {describe_error(e)}",
            err=True,
        )
        raise typer.Exit(1)

    if not duplicate:
        try:
            if code_file:
                if code_file.suffix != ".cs":
                    code_file = code_file.with_suffix(".cs")
                code_file = Path(code_file)
                if code_file.exists():
                    code_file.write_text(code_lines)
                else:
                    code_file.write_text(code_lines)
        except Exception as e:
            typer.secho(f"Error writing code file: {e}", err=True)
            raise typer.Exit(1)

    try:
        cli = get_epictl_cli(entity_type)
        result = cli.clone_manifest(
            results=results,
            success=success,
            duplicate=duplicate,
            entity_type=entity_type,
        )
        if output == "json":
            result["codeLines"] = code_lines
            result["name"] = name
            typer.echo(json.dumps(result, indent=2))
        else:
            typer.echo(result["message"])
    except Exception as e:
        typer.secho(f"Error formatting response for cloning: {e}", err=True)
        raise typer.Exit(1)
