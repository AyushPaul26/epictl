from . import app
from ..client import EpiCtlClient

import typer
import json
from tabulate import tabulate

@app.command()
def get(
    entity_type: str, 
    output: str = typer.Option("table", help="Output the entities in JSON format.")
) -> None:
    """Get all entities of the given type.

    Args:
        entity_type: The type of entity to get.
        output: The output format to use.
    """
    e = EpiCtlClient()

    #get the entities
    try:
        entities = e.get(entity_type)
    except Exception as e:
        typer.echo(f"Error getting entities: {e}")
        raise typer.Exit(1)

    #output the entities
    if output == "json":
        #try to echo it as json
        try:
            typer.echo(json.dumps(entities, indent=2))
        except Exception as e:
            typer.echo(f"Error outputting entities as JSON: {e}")
            raise typer.Exit(1)
    else:
        #try to echo it as a table
        try:
            typer.echo(tabulate(entities, headers="keys", tablefmt="fancy_grid", numalign="center",
    stralign="left", maxcolwidths=50))
        except Exception as e:
            typer.echo(f"Error outputting entities as table: {e}")
            raise typer.Exit(1)

@app.command()
def describe(
    entity_type: str, 
    entity_id: str, 
    aux_id: str = typer.Option(None, "--bom-id", help="The ID of the BOM to get."),
    output: str = typer.Option("table", help="Output the entity in JSON format.")
) -> None:
    """Get a full readout of a single entity of the given type.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        aux_id: The ID of the BOM to get. (--bom-id <bom_id>)
        output: The output format to use.
    """
    e = EpiCtlClient()

    #get the entity
    try:
        entity = e.describe(entity_type, entity_id, aux_id)
    except Exception as e:
        typer.echo(f"Error getting entity: {e}")
        raise typer.Exit(1)


    #set entries: body, thumbnail to empty strings
    for entry in entity[1]:
        entry["Body"] = ""
        entry["Thumbnail"] = ""

    #output the entity
    if output == "json":
        #try to echo it as json
        try:
            typer.echo(json.dumps(entity, indent=2))
        except Exception as e:
            typer.echo(f"Error outputting entity as JSON: {e}")
            raise typer.Exit(1)
    else:
        #try to echo it as a table
        try:    
            if entity[0]:
                print("Business Object")
                typer.echo(tabulate(entity[0], headers="keys", tablefmt="fancy_grid", numalign="center",
    stralign="left", maxcolwidths=50))
                print("\n")
            if entity[1]:
                print("Business Object Directive (BPMs)")
                typer.echo(tabulate(entity[1], headers="keys", tablefmt="fancy_grid", numalign="center",
    stralign="left", maxcolwidths=50))
        except Exception as e:
            typer.echo(f"Error outputting entity as table: {e}")
            raise typer.Exit(1)