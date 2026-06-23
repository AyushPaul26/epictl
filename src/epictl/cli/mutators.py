from . import app
import typer
import json
from pathlib import Path
from typing import Annotated

from .factory import get_epictl_cli
from ..client.factory import get_epictl_client
from .constants import VALID_ENTITY_TYPES


# epictl update BPM 123e4567-e89b-12d3-a456-426614174000 --name "New BPM" --group "WBC"
@app.command()
def update(
    entity_type: str,
    # entity_id: str,
    file: Annotated[
<<<<<<< HEAD
        str, typer.Option(help="The manifest file to update the entity from.")
    ],
    # parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity.")] = None, -> would be used if we want to update bpms not tied to a manifest file
    # parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity.")] = None,
    name: Annotated[str | None, typer.Option(help="The name of the entity.")] = None,
=======
        Path, typer.Option(help="The manifest file to update the entity from.")
    ],
    # parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity.")] = None, -> would be used if we want to update bpms not tied to a manifest file
    # parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity.")] = None,
    name: Annotated[
        str | None, typer.Option(help="The name of the entity.")
    ] = None,
>>>>>>> origin/4-pathlib-support
    description: Annotated[
        str | None, typer.Option(help="The description of the entity.")
    ] = None,
    bodyFile: Annotated[
<<<<<<< HEAD
        str | None, typer.Option(help="The file path to the body code file.")
    ] = None,
    isEnabled: Annotated[
        bool | None,
        typer.Option(("--enable/--disable"), help="Whether the entity is enabled."),
    ] = None,
    group: Annotated[str | None, typer.Option(help="The group of the entity.")] = None,
    order: Annotated[int | None, typer.Option(help="The order of the entity.")] = None,
=======
        Path | None, typer.Option(help="The file path to the body code file.")
    ] = None,
    isEnabled: Annotated[
        bool | None, typer.Option(help="Whether the entity is enabled.")
    ] = None,
    group: Annotated[
        str | None, typer.Option(help="The group of the entity.")
    ] = None,
    order: Annotated[
        int | None, typer.Option(help="The order of the entity.")
    ] = None,
>>>>>>> origin/4-pathlib-support
    source: Annotated[
        str | None, typer.Option(help="The source of the entity.")
    ] = None,
    reenter_max: Annotated[
        int | None, typer.Option(help="The reenter max of the entity.")
    ] = None,
    preventDeadloops: Annotated[
<<<<<<< HEAD
        bool | None, typer.Option(help="Whether the entity has prevent deadloops.")
=======
        bool | None,
        typer.Option(help="Whether the entity has prevent deadloops."),
>>>>>>> origin/4-pathlib-support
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
        bool | None, typer.Option(help="Whether the entity is up to date.")
    ] = None,
    cgccode: Annotated[
        str | None, typer.Option(help="The CGCCode of the entity.")
    ] = None,
    thumbnail: Annotated[
        str | None, typer.Option(help="The thumbnail of the entity.")
    ] = None,
    compilerDiagnostics: Annotated[
<<<<<<< HEAD
        str | None, typer.Option(help="The compiler diagnostics of the entity.")
=======
        str | None,
        typer.Option(help="The compiler diagnostics of the entity."),
>>>>>>> origin/4-pathlib-support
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
) -> None:
    """Update an existing entity of the given type.

    Args:
        entity_type: The type of entity to update.
        entity_id: The UUID of the entity to update.
        name: The name of the entity.
        description: The description of the entity.
        body: The body of the entity.
        is_enabled: Whether the entity is enabled.
        group: The group of the entity.

    Examples:
<<<<<<< HEAD
        epictl update bpm --file <manifest_file_name> --name "New BPM" --description "New BPM description" --enable
        epictl update bpm --file <manifest_file_name> --bodyfile <body_code_file_path> --disable
    """

    # open manifest file
    if file.split(".")[-1] != "json":
        file = file + ".json"

    manifest_file_path = Path.home() / file

    try:
        manifest_data = json.loads(manifest_file_path.read_text())
=======
        epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled T
    """

    try:
        manifest_data = json.load(open(file))
>>>>>>> origin/4-pathlib-support
    except Exception as e:
        typer.echo(f"{file} not found: {e}")
        raise typer.Exit(1)

    # consolidate the entity data
    entity_data = {
        "Name": name if name else None,
        "Group": group if group else None,
        "Description": description if description else None,
        "Body": bodyFile.absolute() if bodyFile else None,
        "IsEnabled": isEnabled if isEnabled is not None else None,
        "Order": order if order and order > 0 else None,
        "Source": source if source else None,
        "ReenterMax": reenter_max if reenter_max and reenter_max > 0 else None,
        "PreventDeadloops": preventDeadloops,
<<<<<<< HEAD
        "VisibilityScope": (
            visibilityScope if visibilityScope and visibilityScope > 0 else None
        ),
=======
        "VisibilityScope": visibilityScope
        if visibilityScope and visibilityScope > 0
        else None,
>>>>>>> origin/4-pathlib-support
        "Company": company if company and company > 0 else None,
        "DirectiveGroup": directiveGroup if directiveGroup else None,
        "IsUpToDate": isUpToDate,
        "CGCCode": cgccode if cgccode else None,
        "Thumbnail": thumbnail if thumbnail else None,
        "CompilerDiagnostics": compilerDiagnostics
        if compilerDiagnostics
        else None,
        "BitFlag": bitFlag if bitFlag and bitFlag > 0 else None,
        "RowMod": rowMod if rowMod else None,
        "DirectiveType": directiveType
        if directiveType and directiveType > 0
        else None,
    }

    if not entity_data:
        typer.echo("No entity data provided, no updates will be made.")
        raise typer.Exit(0)

    try:
        client = get_epictl_client(manifest_data["epictl"]["parent_type"])
        response, updated = client.update(
            entity_type=entity_type,
<<<<<<< HEAD
            manifest_file_path=manifest_file_path,
=======
            manifest_file_path=file,
>>>>>>> origin/4-pathlib-support
            manifest_data=manifest_data,
            entity_data=entity_data,
        )
    except Exception as e:
        typer.echo(f"Error updating entity with client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(manifest_data["epictl"]["parent_type"])
        cli.update(response=response, updated=updated, entity_type=entity_type)
    except Exception as e:
        typer.echo(f"Error formatting response for update: {e}")
        raise typer.Exit(1)


@app.command()
def apply(
    entity_type: str,
    file: Annotated[
<<<<<<< HEAD
        str, typer.Option(help="The manifest file to apply the entity from.")
    ],
    bodyfile: Annotated[
        str | None, typer.Option(help="The file path to the body code file.")
=======
        Path, typer.Option(help="The file to apply the entity from.")
    ],
    bodyfile: Annotated[
        Path | None, typer.Option(help="The file path to the body code file.")
>>>>>>> origin/4-pathlib-support
    ] = None,
) -> None:
    """Apply an entity to the Epicor system.

    Args:
        entity_type: The type of entity to apply.
        file: The manifest file to apply the entity from.
        bodyfile: The file path to the body code file.
    Examples:
        epictl apply bpm --file <manifest_file_name>
        epictl apply bpm --file <manifest_file_name> --bodyfile <body_code_file_path>
    """

<<<<<<< HEAD
    manifest_file_path = Path.home() / file

    try:
        manifest_data = json.loads(manifest_file_path.read_text())
=======
    try:
        manifest_data = json.load(open(file))
>>>>>>> origin/4-pathlib-support
    except Exception as e:
        typer.echo(f"Error reading manifest file: {e}")
        raise typer.Exit(1)

    parent_type = manifest_data["epictl"]["parent_type"]

    try:
        client = get_epictl_client(parent_type)
        response, updated = client.apply(
            entity_type=entity_type,
<<<<<<< HEAD
            manifest_file_path=manifest_file_path,
            manifest_data=manifest_data,
            bodyfile=(Path.home() / bodyfile) if bodyfile else None,
=======
            manifest_file_path=file,
            manifest_data=manifest_data,
            bodyfile=bodyfile if bodyfile else None,
>>>>>>> origin/4-pathlib-support
        )
    except Exception as e:
        typer.echo(f"Error applying entity with client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(parent_type)
        cli.apply(response=response, updated=updated, entity_type=entity_type)
    except Exception as e:
        typer.echo(f"Error formatting response for application: {e}")
        raise typer.Exit(1)


@app.command()
def delete(
    entity_type: str,
    file: Annotated[
<<<<<<< HEAD
        str, typer.Option(help="The manifest file to delete the entity from.")
=======
        Path, typer.Option(help="The manifest file to delete the entity from.")
>>>>>>> origin/4-pathlib-support
    ] = None,
) -> None:
    """Delete an entity from the Epicor system.

    Args:
        entity_type: The type of entity to delete.
        file: The manifest file to delete the entity from.

    Examples:
        epictl delete bpm --file <manifest_file_name>
    """

<<<<<<< HEAD
    if file.split(".")[-1] != "json":
        file = file + ".json"

    manifest_file_path = Path.home() / file
    try:
        manifest_data = json.loads(manifest_file_path.read_text())
=======
    try:
        manifest_data = json.load(open(file))
>>>>>>> origin/4-pathlib-support
    except Exception as e:
        typer.echo(f"Error reading manifest file: {e}")
        raise typer.Exit(1)

    try:
        client = get_epictl_client(manifest_data["epictl"]["parent_type"])
        deleted = client.delete(
            entity_type=entity_type,
            manifest_data=manifest_data,
<<<<<<< HEAD
            manifest_file_path=manifest_file_path,
=======
            manifest_file_path=file,
>>>>>>> origin/4-pathlib-support
        )
    except Exception as e:
        typer.echo(f"Error deleting entity with client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(manifest_data["epictl"]["parent_type"])
        cli.delete(file=file, deleted=deleted, entity_type=entity_type)
    except Exception as e:
        typer.echo(f"Error formatting response for deletion: {e}")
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
            help="Not necessarily the actual parent id, but the identifier information of the parent entity (name, BpMethodCode, etc.)."
        ),
    ],
<<<<<<< HEAD
    filename: Annotated[
        str | None, typer.Option(help="The filename of the manifest file.")
=======
    file: Annotated[
        Path | None, typer.Option(help="The path to the manifest file.")
>>>>>>> origin/4-pathlib-support
    ] = None,
) -> None:
    """Initialize a manifest for the given entity type.

    Args:
        entity_type: The type of entity to initialize the manifest for.
        file: The path to the manifest file.
        parent_id: The identifier information of the parent entity (name, BpMethodCode, etc.).

    Examples:
        epictl init_manifest bpm --parent-id "New BPM" --filename <manifest_file_name>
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
<<<<<<< HEAD
            filename=filename, parent_id=parent_id
=======
            filename=file, parent_id=parent_id
>>>>>>> origin/4-pathlib-support
        )
    except Exception as e:
        typer.echo(f"Error initializing manifest with client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(entity_type)
        cli.init_manifest(
            results=results,
            success=success,
            duplicate=duplicate,
            entity_type=entity_type,
        )
    except Exception as e:
        typer.echo(f"Error formatting response for initialization: {e}")
        raise typer.Exit(1)


@app.command()
<<<<<<< HEAD
def clone_manifest(entity_type: str, bpm_id: str, parent_id: str) -> None:
=======
def clone_manifest(
    entity_type: str, bpm_id: str, parent_id: str, file: Path | None = None
) -> None:
>>>>>>> origin/4-pathlib-support
    """Clone a manifest for an existing entity.

    Args:
        entity_type: The type of entity to clone the manifest for (bom or table).
        bpm_id: The ID of the BPM to clone the manifest for (DirectiveID).
        parent_id: The identifier information of the parent entity (SysRowID).

    Examples:
        epictl clone_manifest bpm --bpm-id <bpm_id> --parent-id <parent_id>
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
        results, success, duplicate = client.clone_manifest(
<<<<<<< HEAD
            bpm_id=bpm_id, parent_id=parent_id
=======
            bpm_id=bpm_id, parent_id=parent_id, file=file
>>>>>>> origin/4-pathlib-support
        )
    except Exception as e:
        typer.echo(f"Error cloning manifest with client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(entity_type)
        cli.clone_manifest(
            results=results,
            success=success,
            duplicate=duplicate,
            entity_type=entity_type,
        )
    except Exception as e:
        typer.echo(f"Error formatting response for cloning: {e}")
        raise typer.Exit(1)
