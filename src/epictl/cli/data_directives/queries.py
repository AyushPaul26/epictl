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
            return entities["returnObj"]["BpMethodList"]

        entities = remove_entity_keys_and_move_sysrowid(
            entity_data=entities["returnObj"]["BpMethodList"]
        )
        return tabulate(
            entities,
            headers="keys",
            tablefmt="fancy_grid",
        )

    def describe(
        self,
        entity: dict,
        entity_type: str,
        code: Annotated[
            int | None,
            typer.Option(help="How much code to display. -1 for all. (used for BPMs)"),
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
            with_code: Whether to include the code in the response for an extension.
            parent_type: The type of the parent entity to get the child entities from.
            parent_id: The ID of the parent entity to get the child entities from.
            output: The output format to use.
        """

        # output the entity
        if output == "json":
            if entity_type == "bpm":
                return entity[1][0]
            else:
                return entity
        # output not json
        else:
            bomMessage = ""
            bpmMessage = ""
            # format_data_for_display also print the code to the terminal
            formatted_entity = format_data_for_display(
                entity_type=entity_type,
                entity=entity,
                code=code,
            )
            if formatted_entity[0]:
                bomMessage = "Data Directive (Table) \n"
                bomMessage = bomMessage + (
                    tabulate(
                        formatted_entity[0][0],
                        tablefmt="fancy_grid",
                        numalign="center",
                        stralign="left",
                        maxcolwidths=50,
                    )
                )
                bomMessage = bomMessage + "\n" + "\n"
            if formatted_entity[1]:
                bpmMessage = "Business Process Management (BPM) \n"
                if entity_type != "bpm":
                    bpmMessage = bpmMessage + (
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
                    bpmMessage = bpmMessage + (
                        tabulate(
                            formatted_entity[1],
                            tablefmt="fancy_grid",
                            numalign="center",
                            stralign="left",
                            maxcolwidths=50,
                        )
                    )
            return bomMessage + bpmMessage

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
            results = json.dumps(validation_results, indent=2)
            return {
                "success": True,
                "message": "Validation results outputted as JSON",
                "results": results,
            }
        else:
            if not validation_results["returnObj"]["diagnostics"]:
                message = "No errors found"
            else:
                message = tabulate(
                    validation_results["returnObj"]["diagnostics"],
                    headers="keys",
                    tablefmt="fancy_grid",
                    numalign="center",
                    stralign="left",
                    maxcolwidths=50,
                )
            return {
                "success": True,
                "message": message,
            }
