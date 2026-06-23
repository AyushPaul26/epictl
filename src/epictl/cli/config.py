from . import app
from ..client import EpiCtlConfigClient

import typer
import json
from tabulate import tabulate
from typing import Annotated


# epictl config-set 123e4567-e89b-12d3-a456-426614174000
@app.command()
def config_set(
    config_id: str = typer.Argument(
        ..., help="The ID of the config to set as active."
    ),
) -> None:
    """
    Set the active config.
    """

    # set the active config
    e = EpiCtlConfigClient()
    e.set_active_config(config_id)

    # notify the user that the active config has been set
    typer.echo(f"Active config set to: {config_id}")


# epictl config-get --output json
@app.command()
def config_get(
    output: str = typer.Option(
        "table", help="Output the configs in JSON format."
    ),
) -> None:
    """
    Get the active config.
    """
    # get the configuration file contents
    e = EpiCtlConfigClient()
    configs = e.get_all_configs()

    # output the configs as raw json for machine consumption
    if output == "json":
        typer.echo(json.dumps(configs, indent=2))
    # output the configs as a table
    else:
        typer.echo(tabulate(configs, headers="keys", tablefmt="grid"))


# epictl delete-config 123e4567-e89b-12d3-a456-426614174000
@app.command()
def config_delete(
    config_id: str = typer.Argument(
        ..., help="The ID of the config to delete."
    ),
) -> None:
    """
    Delete a config.
    """
    # delete the config
    e = EpiCtlConfigClient()
    success = e.delete_config(config_id)
    if success:
        typer.echo(f"Config {config_id} deleted.")
    else:
        typer.echo(f"Failed to delete config {config_id}.")


@app.command()
def config_create(
    base_url: Annotated[
        str, typer.Option(..., help="The base URL of the config.")
    ],
    username: Annotated[
        str, typer.Option(..., help="The username of the config.")
    ],
    password: Annotated[
        str, typer.Option(..., help="The password of the config.")
    ],
    api_key: Annotated[
        str, typer.Option(..., help="The API key of the config.")
    ],
) -> None:
    """
    Create a new config.
    """
    # create the config
    e = EpiCtlConfigClient()
    success = e.upsert_config(
        {
            "base_url": base_url,
            "username": username,
            "password": password,
            "api_key": api_key,
        }
    )
    if success:
        typer.echo(f"Config created successfully.")
    else:
        typer.echo(f"Failed to create config.")
