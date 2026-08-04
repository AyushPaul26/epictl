from . import app
from ..client import EpiCtlConfigClient

import typer
import json
from tabulate import tabulate
from typing import Annotated
from pathlib import Path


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
        configs = [
            {
                "Base URL": config["base_url"],
                "ID": config["id"][:8] + "...",
                "Username": config["username"],
                "Password": "********" if config["password"] else None,
                "API Key": "********" if config["api_key"] else None,
            }
            for config in configs
        ]
        typer.echo(tabulate(configs, headers="keys", tablefmt="grid"))


# epictl delete-config 123e4567-e89b-12d3-a456-426614174000
@app.command()
def config_delete(
    config_id: str = typer.Argument(
        ..., help="The ID of the config to delete."
    ),
    output: Annotated[
        str | None, typer.Option(help="Output the results in JSON format.")
    ] = "table",
) -> None:
    """
    Delete a config.
    """
    # delete the config
    e = EpiCtlConfigClient()
    try:
        success = e.delete_config(config_id)
        if output == "json":
            typer.echo(
                json.dumps(
                    {
                        "success": success,
                        "message": "Config deleted successfully",
                    },
                    indent=2,
                )
            )
        else:
            if success:
                typer.echo(f"Config {config_id} deleted.")
            else:
                typer.echo(f"Failed to delete config {config_id}.")
    except Exception as e:
        if output == "json":
            typer.echo(
                json.dumps({"success": False, "message": str(e)}, indent=2)
            )
        else:
            typer.echo(f"Failed to delete config {config_id}: {e}")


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
    output: Annotated[
        str | None, typer.Option(help="Output the results in JSON format.")
    ] = "table",
) -> None:
    """
    Create a new config.
    """
    # create the config
    e = EpiCtlConfigClient()
    success, config_id = e.upsert_config(
        {
            "base_url": base_url,
            "username": username,
            "password": password,
            "api_key": api_key,
        }
    )
    if output == "json":
        if success:
            result = {
                "success": True,
                "message": "Config created successfully",
                "config_id": config_id,
            }
            typer.echo(json.dumps(result, indent=2))
        else:
            result = {
                "success": False,
                "message": "Failed to create config",
                "config_id": None,
            }
            typer.echo(json.dumps(result, indent=2))
    else:
        if success:
            typer.echo("Config created successfully.")
        else:
            typer.echo("Failed to create config.")


@app.command()
def config_active(
    output: Annotated[
        str | None, typer.Option(help="Output the results in JSON format.")
    ] = "table",
) -> None:
    """
    Get the active config.
    """
    # get the active config
    e = EpiCtlConfigClient()
    try:
        config = e.load_config()
    except Exception as e:
        typer.echo(
            json.dumps(
                {
                    "success": False,
                    "message": f"Failed to get active config: {e}",
                },
                indent=2,
            )
        )

    active_config = next(
        config_item
        for config_item in config["configs"]
        if config_item["id"] == config["active_config"]
    )

    if output == "json":
        typer.echo(
            json.dumps(
                {
                    "success": True,
                    "active_config": Path(active_config["base_url"]).name,
                },
                indent=2,
            )
        )
    else:
        typer.echo(f"Active config: {Path(active_config['base_url']).name}")
