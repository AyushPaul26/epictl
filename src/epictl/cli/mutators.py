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
    name: Annotated[str | None, typer.Option(help="The name of the entity.")] = None,
    description: Annotated[str | None, typer.Option(help="The description of the entity.")] = None,
    body: Annotated[str | None, typer.Option(help="The body of the entity.")] = None,
    is_enabled: Annotated[str | None, typer.Option(help="Whether the entity is enabled.")] = None,
    group: Annotated[str | None, typer.Option(help="The group of the entity.")] = None,

    #TODO: more fields will need to be added here, to update other aspects of the entity
) -> None:
    """Update an existing entity of the given type.
    """
    e = EpiCtlClient()

    #consolidate the entity data
    entity_data = {
        "Name": name if name else None,
        "Group": group if group else None,
        "Description": description if description else None,
        "Body": body if body else None,
        "IsEnabled": True if is_enabled == "T" else False if is_enabled == "F" else None,
    }

    if not entity_data:
        typer.echo("No entity data provided, no updates will be made.")
        raise typer.Exit(0)

    #update the entity
    try:
        e.update(entity_type, entity_id, entity_data)
    except Exception as e:
        typer.echo(f"Error updating entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been updated
    typer.echo(f"Entity {entity_id} of type {entity_type} has been updated.")

# epictl apply BPM -f manifest.json
@app.command()
def apply(
    entity_type: str,
    entity_id: Annotated[str,typer.Option("--bom-id", help="The UUID of the entity to apply.")],
    file: str =  Annotated[str, typer.Option("--f", help="The file to apply the entity from.")],
    #TODO: add other options here, such as --name, --group, etc.
) -> None:
    """Apply an entity to the Epicor system.

    Args:
        file: The file to apply the entity from.
    """
    e = EpiCtlClient()

    #TODO: should we read the file here, or should the client do it?

    #apply the entity
    try:
        e.apply(entity_type, file, entity_id)
    except Exception as e:
        typer.echo(f"Error applying entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been applied
    typer.echo(f"Entity has been applied from {file}.")
