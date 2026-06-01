from . import app
from ..client import EpiCtlClient
from ..client.constants import VALID_ENTITY_TYPES
import typer
import json
from typing import Annotated
from tabulate import tabulate
from rich.syntax import Syntax
from rich.console import Console
from .utils.queries import print_bpm_code_to_terminal, remove_entity_keys_and_move_sysrowid, remove_BPM_keys, convert_table_format, sort_bpm_data


console = Console()

@app.command()
def get(
    entity_type: str, 
    output: str = typer.Option("table", help="Output the entities in JSON format.")
) -> None:
    """Get all entities of the given type.

    Args:
        entity_type: The type of entity to get.
        output: The output format to use.
    Examples:
        epictl get boms
        epictl get bpms <bpm_id> --bom-id <bom_id> (get bpm data for a specific BOM)
    """
    e = EpiCtlClient()

    if entity_type not in VALID_ENTITY_TYPES.keys():
        raise Exception(f"Invalid entity type: {entity_type}")
    
    if entity_type in VALID_ENTITY_TYPES.keys():
        entity_type = VALID_ENTITY_TYPES[entity_type]


    #get the entities
    try:
        entities = e.get(entity_type)
    except Exception as e:
        typer.echo(f"Error getting entities: {e}")
        raise typer.Exit(1)

    #output the entities
    if output == "json":
        #try to echo it as json, format using rich.syntax
        try:
            typer.echo(json.dumps(entities["returnObj"]["BpMethodList"], indent=2))
        except Exception as e:
            typer.echo(f"Error outputting entities as JSON: {e}")
            raise typer.Exit(1)
    else:
        if entity_type != "table":
            # remove the keys from the entities
            entities = remove_entity_keys_and_move_sysrowid(entity_type, entities["returnObj"]["BpMethodList"])

          #try to echo it as a table
            try:
                typer.echo(tabulate(entities, headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
            except Exception as e:
                typer.echo(f"Error outputting entities as table: {e}")
                raise typer.Exit(1)
    
        else:
            entities = remove_entity_keys_and_move_sysrowid(entity_type, entities["returnObj"]["BpMethodList"])
            try:
                typer.echo(tabulate(entities, headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
            except Exception as e:
                typer.echo(f"Error outputting entities as table: {e}")
                raise typer.Exit(1)

@app.command()
def describe(
    entity_type: str , 
    entity_id: str, 
    code: Annotated[int | None, typer.Option(help="How much code to display. -1 for all. (used for BPMs)")]=None,
    parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity to get the child entities from.")] = "bom",
    bom_id: Annotated[str | None, typer.Option(help="The ID of the BOM to get the BPMs from.")] = None,
    output: Annotated[str | None, typer.Option(help="Output the entity in JSON format.")] = "table",
) -> None:
    """Get a full readout of a single entity of the given type.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        code: The number of lines of code to display. (-1 for all)
        parent_type: The type of the parent entity to get the child entities from.
        bom_id: The ID of the BOM to get the BPMs from.
        output: The output format to use.
    """

    e = EpiCtlClient()


    if entity_type in VALID_ENTITY_TYPES.keys():
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")


    #--------------------------------
    #Entity type is a mehtod type   |
    #--------------------------------
    try:
        entity = e.describe(entity_type, entity_id, code, parent_type, bom_id, output)
    except Exception as e:
        typer.echo(f"Error getting entity: {e}")
        raise typer.Exit(1)
    
    #output the entity
    if output == "json":
        #try to echo it as json
        try:
            if entity_type == "bpm":
                syntax = Syntax(json.dumps(entity[1][0], indent=2), "json", theme="github-dark", line_numbers=False)
                console.print(syntax)
            else:
                syntax = Syntax(json.dumps(entity, indent=2), "json", theme="github-dark", line_numbers=False)
                console.print(syntax)
        except Exception as e:
            typer.echo(f"Error outputting entity as JSON: {e}")
            raise typer.Exit(1)
    else:
        if entity_type != "table":
            if entity_type == "bpm":
                try: 
                    print_bpm_code_to_terminal(entity[1][0], code)
                except Exception as e:
                    typer.echo(f"Error printing BPM code to terminal: {e}")
                    raise typer.Exit(1)
                entity[1] = remove_BPM_keys(entity[1])
                entity[1] = convert_table_format(entity[1])
            else:
                del entity[0][0]["RowMod"]
                entity[0] = convert_table_format(entity[0])
                entity[1] = entity[1]["BpDirective"]
                entity[1] = remove_BPM_keys(entity[1])
                entity[1] = sort_bpm_data(entity[1])

            #try to echo it as a table
            try:    
                if entity[0]:
                    print("Business Object")
                    typer.echo(tabulate(entity[0], tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
                    print("\n")
                if entity[1]:
                    print("Business Process Management (BPM)")
                    typer.echo(tabulate(entity[1], tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
            except Exception as e:
                typer.echo(f"Error outputting entity as table: {e}")
                raise typer.Exit(1)

        #-----------------------        
        #Entity type is a table |
        #-----------------------
        

@app.command()
def validate_code(
    body_file: Annotated[str | None, typer.Argument(help="The file path to the body code file.")],
    output: Annotated[str | None, typer.Option(help="Output the validation results in JSON format.")] = "table",
) -> None:
    """Validate the body code.

    Args:
        bodyFile: The file path to the body code file.
        output: The output format to use.
    """
    e = EpiCtlClient()
    if body_file is None:
        raise Exception("Body file is required")

    try: 
        validation_results = e.validate_code(body_file, output=output)
    except Exception as e:
        typer.echo(f"Error validating code: {e}")
        raise typer.Exit(1)

    if output == "json":
        try: 
            typer.echo(json.dumps(validation_results, indent=2))
        except Exception as e:
            typer.echo(f"Error outputting validation results as JSON: {e}")
            raise typer.Exit(1)
    else:    
        try: 
            if not validation_results["returnObj"]["diagnostics"]:
                typer.echo("No errors found")
            else: 
                typer.echo(tabulate(validation_results["returnObj"]["diagnostics"], headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
        except Exception as e:
            typer.echo(f"Error outputting validation results as table: {e}")
            raise typer.Exit(1)

