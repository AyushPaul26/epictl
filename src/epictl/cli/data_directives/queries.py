import typer
import json
from pathlib import Path
from typing import Annotated
from tabulate import tabulate
from rich.syntax import Syntax
from rich.console import Console
from .utils.queries import format_data_for_display
from .utils.queries import remove_entity_keys_and_move_sysrowid


from ..interfaces import EpiCtlCliQueriesInterface
from ...client.data_directives.utils.queries import validate_code as validate_data_code
from ..interfaces import EpiCtlCliQueriesInterface

console = Console()


class EpiCtlCliDataDirectivesQueries(EpiCtlCliQueriesInterface):
    def __init__(self) -> None:
        super().__init__()

    def get(
        self,
        entities: list[dict],
        output: str = typer.Option("table", help="Output the entities in JSON format."),
    ) -> dict:
        """Get all entities of the given type.

        Args:
            entities: The entities from the client get method.
            output: The output format to use.
        Returns:
            A dictionary containing the success status, message, and entities.
        """

        if output == "json":
            try:
                message = json.dumps(entities["returnObj"]["BpMethodList"], indent=2)
                return {"success": True, "message": message}
            except Exception as e:
                message = typer.echo(f"Error outputting entities as JSON: {e}")
                return {"success": False, "message": message}
        else:
            entities = remove_entity_keys_and_move_sysrowid(
                entity_data=entities["returnObj"]["BpMethodList"]
            )
            try:
                message = typer.echo(
                    tabulate(
                        entities,
                        headers="keys",
                        tablefmt="fancy_grid",
                        numalign="center",
                        stralign="left",
                        maxcolwidths=50,
                    )
                )
                return {"success": True, "message": message}
            except Exception as e:
                message = typer.echo(f"Error outputting entities as table: {e}")
                return {"success": False, "message": message}

    def describe(
        self,
        entity: dict,
        entity_type: str,
        code: Annotated[
            int | None,
            typer.Option(help="How much code to display. -1 for all. (used for BPMs)"),
        ] = None,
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
            output: The output format to use.
        """

        # output the entity
        if output == "json":
            try:
                if entity_type == "bpm":
                    syntax = Syntax(
                        json.dumps(entity[1][0], indent=2),
                        "json",
                        theme="github-dark",
                        line_numbers=False,
                    )
                    console.print(syntax)
                else:
                    syntax = Syntax(
                        json.dumps(entity, indent=2),
                        "json",
                        theme="github-dark",
                        line_numbers=False,
                    )
                    console.print(syntax)
            except Exception as e:
                typer.echo(f"Error outputting entity as JSON: {e}")
                raise typer.Exit(1)
        # output not json
        else:
            try:
                formatted_entity = format_data_for_display(
                    entity_type=entity_type, entity=entity, code=code
                )
                if formatted_entity[0]:
                    typer.echo("Data Directive (Table)")
                    typer.echo(
                        tabulate(
                            formatted_entity[0][0],
                            tablefmt="fancy_grid",
                            numalign="center",
                            stralign="left",
                            maxcolwidths=50,
                        )
                    )
                    typer.echo("\n")
                if formatted_entity[1]:
                    typer.echo("Business Process Management (BPM)")
                    if entity_type != "bpm":
                        typer.echo(
                            tabulate(
                                formatted_entity[1],
                                headers="keys",
                                tablefmt="fancy_grid",
                                numalign="center",
                                stralign="left",
                                maxcolwidths=50,
                            )
                        )
                    else:
                        typer.echo(
                            tabulate(
                                formatted_entity[1],
                                tablefmt="fancy_grid",
                                numalign="center",
                                stralign="left",
                                maxcolwidths=50,
                            )
                        )
            except Exception as e:
                typer.echo(f"Error outputting entity as table: {e}")
                raise typer.Exit(1)

    def validate_code(
        self,
        validation_results: dict,
        output: Annotated[
            str | None,
            typer.Option(help="Output the validation results in JSON format."),
        ] = "table",
    ) -> None:
        """Validate the body code.

        Args:
            validation_results: The validation results from the client validate code method.
            output: The output format to use.
        """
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
                    typer.echo(
                        tabulate(
                            validation_results["returnObj"]["diagnostics"],
                            headers="keys",
                            tablefmt="fancy_grid",
                            numalign="center",
                            stralign="left",
                            maxcolwidths=50,
                        )
                    )
            except Exception as e:
                typer.echo(f"Error outputting validation results as table: {e}")
                raise typer.Exit(1)
