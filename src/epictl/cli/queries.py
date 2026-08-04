import json
from pathlib import Path
import typer
from typing import Annotated

from . import app
from .factory import get_epictl_cli
from ..client.factory import get_epictl_client
from .constants import VALID_ENTITY_TYPES


@app.command()
def get(
    entity_type: str,
    output: Annotated[
        str | None, typer.Option(help="Output the entities in JSON format.")
    ] = "table",
) -> None:
    """Get all entities of the given type.

    Args:
        entity_type: The type of entity to get.
        output: The output format to use.
    Examples:
        epictl get boms
        epictl get tables
    """

    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    try:
        client = get_epictl_client(entity_type)
        entities = client.get(entity_type)
    except Exception as e:
        typer.secho(f"Error retrieving {entity_type} data: {e}", err=True)
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(entity_type)
        results = cli.get(entities, output)

        if output == "json":
            typer.echo(json.dumps(results, indent=2))
        else:
            typer.echo(results)

    except Exception as e:
        typer.secho(f"Error displaying {entity_type} data: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def describe(
    entity_type: str,
    entity_id: Annotated[
        str | None, typer.Option(help="The ID of the entity to get.")
    ] = "",
    file: Annotated[
        Path | None, typer.Option(help="The manifest file to use.")
    ] = None,
    code: Annotated[
        int | None,
        typer.Option(
            help="How much code to display. -1 for all. (used for BPMs)"
        ),
    ] = None,
    parent_type: Annotated[
        str | None,
        typer.Option(
            help="The type of the parent entity to get the child entities from."
        ),
    ] = None,
    parent_id: Annotated[
        str | None,
        typer.Option(
            help="The ID of the parent entity to get the child entities from."
        ),
    ] = None,
    with_code: Annotated[
        bool,
        typer.Option(
            help="Whether to include the code in the response for an extension."
        ),
    ] = False,
    output: Annotated[
        str | None, typer.Option(help="Output the entity in JSON format.")
    ] = "table",
) -> None:
    """Get a full readout of a single entity of the given type.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        file: The manifest file to use.
        code: The number of lines of code to display. (-1 for all)
        parent_type: The type of the parent entity to get the child entities from.
        parent_id: The ID of the parent entity to get the child entities from.
        with_code: Whether to include the code in the response for an extension.
        output: The output format to use.
    """

    # if file is provided, load the manifest data
    manifest_data = None
    if file:
        if file.suffix != ".json":
            file = file.with_suffix(".json")
        file = file.absolute()

        # load the manifest data if file is provided
        try:
            manifest_data = json.load(open(file))
        except Exception as e:
            typer.secho(f"Error reading {file} as JSON: {e}", err=True)
            raise typer.Exit(1)

    # validate the entity type
    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    parent_entity = None
    if manifest_data:
        parent_entity = manifest_data["epictl"]["parent_type"]
    else:
        parent_entity = parent_type if parent_type else entity_type

    # get the entity data from the client
    try:
        client = get_epictl_client(parent_entity)
        entity = client.describe(
            entity_type=entity_type,
            entity_id=entity_id,
            file_data=manifest_data if manifest_data else None,
            parent_type=parent_type,
            parent_id=parent_id,
            with_code=with_code,
            output=output,
        )
    except Exception as e:
        typer.secho(
            f"Error getting {entity_type} data from client: {e}", err=True
        )
        raise typer.Exit(1)

    # format the entity data in the cli
    try:
        cli = (
            get_epictl_cli(parent_entity)
            if parent_entity
            else get_epictl_cli(entity_type)
        )
        results = cli.describe(
            entity_type=entity_type,
            entity=entity,
            code=code,
            output=output,
            with_code=with_code,
        )
        if output == "json":
            typer.echo(json.dumps(results, indent=2))
        else:
            typer.echo(results)
    except Exception as e:
        typer.secho(
            f"Error formatting {entity_type} data in cli: {e}", err=True
        )
        raise typer.Exit(1)


@app.command()
def validate_code(
    entity_type: Annotated[
        str,
        typer.Argument(help="The type of directive to validate the code for."),
    ],
    manifest_file: Annotated[
        Path | None, typer.Argument(help="The file path to the manifest file.")
    ],
    bodyfile: Annotated[
        Path | None,
        typer.Argument(help="The file path to the body code file."),
    ],
    code: Annotated[
        str | None, typer.Option(help="The code to validate.")
    ] = None,
    output: Annotated[
        str | None,
        typer.Option(help="Output the validation results in JSON format."),
    ] = "table",
) -> None:
    """Validate the body code.

    Args:
        entity_type: The type of directive to validate the code for.
        manifest_file: The manifest file to validate the code for.
        bodyfile: The body code file to validate.
        code: The code to validate.
        output: The output format to use.

    Examples:
        epictl validate_code bpm <manifest_file_name> <body_code_file_path>
    """
    if bodyfile is None:
        raise Exception("Body file is required")

    if entity_type.lower() in VALID_ENTITY_TYPES:
        entity_type = VALID_ENTITY_TYPES[entity_type]
    else:
        raise Exception(f"Invalid entity type: {entity_type}")

    try:
        client = get_epictl_client(entity_type)
        validation_results = client.validate_code(
            manifest_file=manifest_file.absolute(),
            bodyfile=bodyfile.absolute(),
            code=code,
        )
    except Exception as e:
        typer.secho(f"Error getting client: {e}", err=True)
        raise typer.Exit(1)

    try:
        cli = get_epictl_cli(entity_type)
        results = cli.validate_code(validation_results, output)
        if output == "json":
            typer.echo(results["results"])
        else:
            typer.echo(results["message"])
    except Exception as e:
        typer.secho(f"Error getting cli: {e}", err=True)
        raise typer.Exit(1)
