from . import app
from ..client import EpiCtlClient
import typer
import json
from tabulate import tabulate
from typing import Annotated

# epictl update BPM 123e4567-e89b-12d3-a456-426614174000 --name "New BPM" --group "WBC"
@app.command()
def update(
    entity_type: str,
    entity_id: str,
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
    e = EpiCtlClient()

    #print("isEnabled: ", isEnabled)

    #consolidate the entity data
    entity_data = {
        "Name": name if name else None,
        "Group": group if group else None,
        "Description": description if description else None,
        "Body": bodyFile if bodyFile else None,
        "IsEnabled": isEnabled,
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
        e.update(entity_type, entity_id, entity_data, parent_type, parent_id)
    except Exception as e:
        typer.echo(f"Error updating entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been updated
    typer.echo(f"Entity {entity_id} of type {entity_type} has been updated.")

# epictl apply BPM -f manifest.json. parent_id from manifest.json
@app.command()
def apply(
    entity_type: str,
    file: Annotated[str, typer.Option(help="The file to apply the entity from.")],
    body_file: Annotated[str | None, typer.Option(help="The file path to the body code file.")] = None,
) -> None:
    """Apply an entity to the Epicor system.

    Args:
        entity_type: The type of entity to apply.
        file: The file to apply the entity from.
        body_file: The file path to the body code file.
    Examples:
        epictl apply bpm --file manifest.json --body_file <body_code_file_path>
    """
    e = EpiCtlClient()

    #apply the entity
    try:
        response, updated = e.apply(entity_type, file, body_file)
    except Exception as e:
        typer.echo(f"Error applying entity: {e}")
        raise typer.Exit(1)


    #notify the user that the entity has been applied
    if updated: 
        typer.echo(f"Entity has been updated from {file}.")
    else: 
        typer.echo(f"Entity has been applied from {file}.")

    typer.echo(f"Directive ID: {response['DirectiveID']}")



@app.command()
def delete(
    entity_type: str,
    file: Annotated[str, typer.Option(help="The manifest file to delete the entity from.")] = None
) -> None:
    """Delete an entity from the Epicor system.

    Args:
        entity_type: The type of entity to delete.
        file: The manifest file to delete the entity from.
    """

    e = EpiCtlClient()
    try: 
        e.delete(entity_type, file)
    except Exception as e:
        typer.echo(f"Error deleting entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been deleted
    typer.echo(f"Entity from {manifest_file} of type {entity_type} has been deleted.")


@app.command()
def set_manifest_directory(
    filepath: Annotated[str, typer.Option(help="The filepath to the manifest file.")]
) -> None:
    """Set the directory to the manifest files.

    Args:
        directory: The directory to the manifest file.
    """
    return