from click import echo
from .import app
from .constants import VALID_ENTITY_TYPES
import typer
from typing import Annotated
from .factory import get_epictl_cli
from ..client.factory import get_epictl_client
from ..client.method_directives.utils.queries import validate_code as validate_method_code
from ..client.data_directives.utils.queries import validate_code as validate_data_code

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

    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    directives = {
        "bom": "method",
        "table": "data",
    }

    try:
        client = get_epictl_client(directives[entity_type])
        entities = client.get(entity_type)
    except Exception as e:
        typer.echo(f"Error retrieving {entity_type} data: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(directives[entity_type])
        cli.get(entities, output)
    except Exception as e:
        typer.echo(f"Error displaying {entity_type} data: {e}")
        raise typer.Exit(1)


@app.command()
def describe(
    entity_type: str , 
    entity_id: Annotated[str | None, typer.Argument(help="The ID of the entity to get.")] = "", 
    file: Annotated[str | None, typer.Option(help="The manifest file to use.")] = None,
    code: Annotated[int | None, typer.Option(help="How much code to display. -1 for all. (used for BPMs)")]=None,
    parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity to get the child entities from.")] = "bom",
    parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity to get the child entities from.")] = None,
    output: Annotated[str | None, typer.Option(help="Output the entity in JSON format.")] = "table",
) -> None:
    """Get a full readout of a single entity of the given type.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        file: The manifest file to use.
        code: The number of lines of code to display. (-1 for all)
        parent_type: The type of the parent entity to get the child entities from.
        parent_id: The ID of the parent entity to get the child entities from.
        output: The output format to use.
    """
    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    directives = {
        "bom": "method",
        "table": "data",
    }

    try:
        client = get_epictl_client(directives[entity_type]) if parent_id is None else get_epictl_client(directives[parent_type])
        entity = client.describe(
            entity_type=entity_type, 
            entity_id=entity_id, 
            file=file, 
            parent_type=parent_type, 
            parent_id=parent_id, 
            output=output
        )
    except Exception as e:
        typer.echo(f"Error getting {entity_type} data from client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(directives[entity_type]) if parent_id is None else get_epictl_cli(directives[parent_type])
        cli.describe(
            entity_type=entity_type, 
            entity=entity, 
            code=code, 
            output=output
        )
    except Exception as e:
        typer.echo(f"Error formatting {entity_type} data in cli: {e}")
        raise typer.Exit(1)

@app.command()
def validate_code(
    entity_type: Annotated[str, typer.Argument(help="The type of directive to validate the code for.")],
    manifest_file: Annotated[str | None, typer.Argument(help="The file path to the manifest file.")],
    body_file: Annotated[str | None, typer.Argument(help="The file path to the body code file.")],
    code: Annotated[str | None, typer.Option(help="The code to validate.")] = None,
    output: Annotated[str | None, typer.Option(help="Output the validation results in JSON format.")] = "table",
) -> None:
    """Validate the body code.

    Args:
        bodyFile: The file path to the body code file.
        output: The output format to use.
    """
    if body_file is None:
        raise Exception("Body file is required")

    if manifest_file.split(".")[-1] != "json":
        manifest_file = manifest_file + ".json"

    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    directives = {
        "bom": "method",
        "table": "data",
    }   

    
    try:
        client = get_epictl_client(directives[entity_type])
        validation_results = client.validate_code(manifest_file, body_file, code)
    except Exception as e:
        typer.echo(f"Error getting client: {e}")
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(directives[entity_type])
        cli.validate_code(validation_results, output)
    except Exception as e:
        typer.echo(f"Error getting cli: {e}")
        raise typer.Exit(1)


    