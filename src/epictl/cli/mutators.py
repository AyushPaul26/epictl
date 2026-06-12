from . import app
from ..client import EpiCtlClientInterface
from ..cli import get_epictl_client
import typer
import json
import pathlib
from pathlib import Path
from tabulate import tabulate
from typing import Annotated

# epictl update BPM 123e4567-e89b-12d3-a456-426614174000 --name "New BPM" --group "WBC"
@app.command()
def update(
    entity_type: str,
   # entity_id: str,
    filename: Annotated[str, typer.Option(help="The manifest file to update the entity from.")],
    parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity.")] = None,
    parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity.")] = None,
    name: Annotated[str | None, typer.Option(help="The name of the entity.")] = None,
    description: Annotated[str | None, typer.Option(help="The description of the entity.")] = None,
    bodyFile: Annotated[str | None, typer.Option(help="The file path to the body code file.")] = None,
    isEnabled: Annotated[bool | None, typer.Option(help="Whether the entity is enabled.")] = None,
    group: Annotated[str | None, typer.Option(help="The group of the entity.")] = None,
    order: Annotated[int | None, typer.Option(help="The order of the entity.")] = None,
    source: Annotated[str | None, typer.Option(help="The source of the entity.")] = None,
    reenter_max: Annotated[int | None, typer.Option(help="The reenter max of the entity.")] = None,
    preventDeadloops: Annotated[bool | None, typer.Option(help="Whether the entity has prevent deadloops.")] = None,
    visibilityScope: Annotated[int | None, typer.Option(help="The visibility scope of the entity.")] = None,
    company: Annotated[int | None, typer.Option(help="The company of the entity.")] = None,
    directiveGroup: Annotated[str | None, typer.Option(help="The directive group of the entity.")] = None,
    isUpToDate: Annotated[bool | None, typer.Option(help="Whether the entity is up to date.")] = None,
    cgccode: Annotated[str | None, typer.Option(help="The CGCCode of the entity.")] = None,
    thumbnail: Annotated[str | None, typer.Option(help="The thumbnail of the entity.")] = None,
    compilerDiagnostics: Annotated[str | None, typer.Option(help="The compiler diagnostics of the entity.")] = None,
    bitFlag: Annotated[int | None, typer.Option(help="The bit flag of the entity.")] = None,
    rowMod: Annotated[str | None, typer.Option(help="The row mod of the entity.")] = None,
    directiveType: Annotated[int | None, typer.Option(help="The directive type of the entity.")] = None,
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
            epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled T
    """

    #open manifest file
    if filename.split(".")[-1] != "json":
        filename = filename + ".json"

    manifest_file_path = Path.home() / filename
    try: 
        manifest_data = json.loads(manifest_file_path.read_text())
    except Exception as e:
        typer.echo(f"{filename} not found: {e}")
        raise typer.Exit(1)
    
    directives = {
        "bom": "method",
        "table": "data",
    }
    print("parent type: ", manifest_data["epictl"]["parent_type"])
    print("parent type: ", parent_type)
    e = get_epictl_client(directives[manifest_data["epictl"]["parent_type"]]) if parent_type is None else get_epictl_client(directives[parent_type])

    #consolidate the entity data
    entity_data = {
        "Name": name if name else None,
        "Group": group if group else None,
        "Description": description if description else None,
        "Body": bodyFile if bodyFile else None,
        "IsEnabled": True if isEnabled else False,
        "Order": order if order and order > 0 else None,
        "Source": source if source else None,
        "ReenterMax": reenter_max if reenter_max and reenter_max > 0 else None,
        "PreventDeadloops": preventDeadloops,
        "VisibilityScope": visibilityScope if visibilityScope and visibilityScope > 0 else None,
        "Company": company if company and company > 0 else None,
        "DirectiveGroup": directiveGroup if directiveGroup else None,
        "IsUpToDate": isUpToDate,
        "CGCCode": cgccode if cgccode else None,
        "Thumbnail": thumbnail if thumbnail else None,
        "CompilerDiagnostics": compilerDiagnostics if compilerDiagnostics else None,
        "BitFlag": bitFlag if bitFlag and bitFlag > 0 else None,
        "RowMod": rowMod if rowMod else None,
        "DirectiveType": directiveType if directiveType and directiveType > 0 else None,
    }

    if not entity_data:
        typer.echo("No entity data provided, no updates will be made.")
        raise typer.Exit(0)

    # print("PARAMETERS PASSED")
    # print(f"entity_type: {entity_type}")
    # print(f"entity_id: {entity_id}")
    # print(f"parent_type: {parent_type}")
    # print(f"parent_id: {parent_id}")
    print("BODY FILE")
    print(bodyFile)


    #update the entity
    try:
        e.update(entity_type, manifest_file_path, manifest_data, entity_data) #not sure if only updating manifest bpms or other bpms from epicor too
    except Exception as e:
        typer.echo(f"Error updating entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been updated
    typer.echo(f"Entity {manifest_data['bpmConfig']['DirectiveID']} of type {entity_type} has been updated.")

# epictl apply BPM -f manifest.json. parent_id from manifest.json
@app.command()
def apply(
    entity_type: str,
    filename: Annotated[str, typer.Option(help="The file to apply the entity from.")],
    bodyfile: Annotated[str | None, typer.Option(help="The file path to the body code file.")] = None,
) -> None:
    """Apply an entity to the Epicor system.

    Args:
        entity_type: The type of entity to apply.
        file: The file to apply the entity from.
        bodyfile: The file path to the body code file.
    Examples:
        epictl apply bpm --file manifest.json --bodyfile <body_code_file_path>
    """
    # get the manifest file path and read it
    if filename.split(".")[-1] != "json":
        filename = filename + ".json"

    manifest_file_path = Path.home() / filename

    try: 
        manifest_data = json.loads(manifest_file_path.read_text())
    except Exception as e:
        typer.echo(f"Error reading manifest file: {e}")
        raise typer.Exit(1)
    

    print("MANIFEST DATA: ")
    print(json.dumps(manifest_data, indent=2))
    parent_type = manifest_data["epictl"]["parent_type"]
    print("PARENT TYPE: ", parent_type)
    print("ENTITY TYPE: ", entity_type)


    directives = {
        "bom": "method",
        "table": "data",
    }
    e = get_epictl_client(directives[parent_type])

    #apply the entity
    try:
        response, updated = e.apply(entity_type, manifest_data, manifest_file_path, bodyfile)
    except Exception as e:
        typer.echo(f"Error applying entity: {e}")
        raise typer.Exit(1)


    #notify the user that the entity has been applied
    if updated: 
        typer.echo(f"Entity has been updated from {filename}.")
    else: 
        typer.echo(f"Entity has been applied from {filename}.")

    typer.echo(f"Directive ID: {response['DirectiveID']}")



@app.command()
def delete(
    entity_type: str,
    filename: Annotated[str, typer.Option(help="The manifest file to delete the entity from.")] = None
) -> None:
    """Delete an entity from the Epicor system.

    Args:
        entity_type: The type of entity to delete.
        file: The manifest file to delete the entity from.
    """

    if filename.split(".")[-1] != "json":
        filename = filename + ".json"

    manifest_file_path = Path.home() / filename
    try: 
        manifest_data = json.loads(manifest_file_path.read_text())
    except Exception as e:
        typer.echo(f"Error reading manifest file: {e}")
        raise typer.Exit(1)


    directives = {
        "bom": "method",
        "table": "data",
    }

    e = get_epictl_client(directives[manifest_data["epictl"]["parent_type"]])

    try: 
        e.delete(entity_type, manifest_data, manifest_file_path)
    except Exception as e:
        typer.echo(f"Error deleting entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been deleted
    typer.echo(f"Entity from {filename} of type {entity_type} has been deleted.")


@app.command()
def set_manifest_directory(
    filepath: Annotated[str, typer.Option(help="The filepath to the manifest file.")]
) -> None:
    """Set the directory to the manifest files.

    Args:
        directory: The directory to the manifest file.
    """
    return