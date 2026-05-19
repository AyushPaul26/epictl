from . import app
from ..client import EpiCtlClient

import typer
import json
from tabulate import tabulate

# epictl update BPM 123e4567-e89b-12d3-a456-426614174000 --name "New BPM" --group "WBC"
@app.command()
def update(
    entity_type: str,
    entity_id: str,
    name: str = typer.Option(..., help="The name of the entity."),
    group: str = typer.Option(..., help="The group of the entity."),
    #TODO: more fields will need to be added here, to update other aspects of the entity
) -> None:
    """Update an existing entity of the given type.
    """
    e = EpiCtlClient()

    #update the entity
    try:
        e.update(entity_type, entity_id, name, group)
    except Exception as e:
        typer.echo(f"Error updating entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been updated
    typer.echo(f"Entity {entity_id} of type {entity_type} has been updated.")

# epictl apply BPM -f manifest.json
@app.command()
def apply(
    file: str = typer.Argument(..., help="The file to apply the entity from."),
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
        e.apply(file)
    except Exception as e:
        typer.echo(f"Error applying entity: {e}")
        raise typer.Exit(1)

    #notify the user that the entity has been applied
    typer.echo(f"Entity has been applied from {file}.")
