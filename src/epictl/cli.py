import json
import uuid

import typer
from tabulate import tabulate

from .client import EpiCtlClient

app = typer.Typer()

# epictl config-set 123e4567-e89b-12d3-a456-426614174000
@app.command()
def config_set(
    config_id: str = typer.Argument(..., help="The ID of the config to set as active."),
) -> None:
    """
    Set the active config.
    """

    #set the active config
    e = EpiCtlClient()
    e.set_active_config(config_id)

    #notify the user that the active config has been set
    typer.echo(f"Active config set to: {config_id}")


# epictl config-get --output json
@app.command()
def config_get(output: str = typer.Option("table", help="Output the configs in JSON format.")) -> None:
    """
    Get the active config.
    """
    #get the configuration file contents
    e = EpiCtlClient()
    configs = e.get_all_configs()

    #output the configs as raw json for machine consumption
    if output == "json":
        typer.echo(json.dumps(configs, indent=2))
    #output the configs as a table
    else:
        typer.echo(tabulate(configs, headers="keys", tablefmt="grid"))

# epictl delete-config 123e4567-e89b-12d3-a456-426614174000
@app.command()
def config_delete(config_id: str = typer.Argument(..., help="The ID of the config to delete.")) -> None:
    """
    Delete a config.
    """
    #delete the config
    e = EpiCtlClient()
    success = e.delete_config(config_id)
    if success:
        typer.echo(f"Config {config_id} deleted.")
    else:
        typer.echo(f"Failed to delete config {config_id}.")

@app.command()
def auth_test() -> None:
    """
    Test the authentication credentials.
    """
    #test the authentication credentials
    e = EpiCtlClient()
    success = e.test_auth()
    if success:
        typer.echo("Authentication credentials are valid.")
    else:
        typer.echo("Authentication credentials are invalid.")

def main() -> None:
    app()
