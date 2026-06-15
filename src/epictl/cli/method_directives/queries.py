
import typer
import json
from pathlib import Path
from typing import Annotated
from tabulate import tabulate
from rich.syntax import Syntax
from rich.console import Console
from ..utils.queries import format_data_for_display
from ..utils.queries import remove_entity_keys_and_move_sysrowid
from .constants import VALID_ENTITY_TYPES

from ..interfaces import EpiCtlCliQueriesInterface
from ...client.method_directives.utils.queries import validate_code as validate_method_code

console = Console()

class EpiCtlCliMethodDirectivesQueries(EpiCtlCliQueriesInterface):
    def __init__(self) -> None:
        super().__init__()

    def get(self,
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

        if entity_type.lower() in VALID_ENTITY_TYPES.keys():
            entity_type = VALID_ENTITY_TYPES[entity_type]
        else:
            raise Exception(f"Invalid entity type: {entity_type}")

        try: 
            entities = self.client.get(entity_type)
        except Exception as e:
            typer.echo(f"Error getting entities: {e}")
            raise typer.Exit(1)
        
        if output == "json":
            try:
                typer.echo(json.dumps(entities["returnObj"]["BpMethodList"], indent=2))
            except Exception as e:
                typer.echo(f"Error outputting entities as JSON: {e}")
                raise typer.Exit(1)
        else:
            entities = remove_entity_keys_and_move_sysrowid(entity_type, entities["returnObj"]["BpMethodList"])
            try:
                typer.echo(tabulate(entities, headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
            except Exception as e:
                typer.echo(f"Error outputting entities as table: {e}")
                raise typer.Exit(1)


    def describe(self,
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

        if entity_type.lower() in VALID_ENTITY_TYPES.keys():
            entity_type = VALID_ENTITY_TYPES[entity_type]
        else:
            raise Exception(f"Invalid entity type: {entity_type}")

        try:
            entity = self.client.describe(entity_type, entity_id, file, parent_type, parent_id, output)
        except Exception as e:
            typer.echo(f"Error getting entity: {e}")
            raise typer.Exit(1)
        
        #output the entity
        if output == "json":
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
        #output not json
        else:
            try:    
                formatted_entity = format_data_for_display(entity_type="bom", entity=entity, code=code, parent_type=parent_type)
                if formatted_entity[0]:
                    typer.echo("Method Directive (BOM)")
                    typer.echo(tabulate(formatted_entity[0][0], tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
                    typer.echo("\n")
                if formatted_entity[1]:
                    typer.echo("Business Process Management (BPM)")
                    typer.echo(tabulate(formatted_entity[1], headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
            except Exception as e:
                typer.echo(f"Error outputting entity as table: {e}")
                raise typer.Exit(1)

    def validate_code(self,
        manifest_file: Annotated[str, typer.Argument(help="The file path to the manifest file.")],
        body_file: Annotated[str, typer.Argument(help="The file path to the body code file.")],
        output: Annotated[str | None, typer.Option(help="Output the validation results in JSON format.")] = "table",
    ) -> None:
        """Validate the body code.

        Args:
            bodyFile: The file path to the body code file.
            output: The output format to use.
        """
        if manifest_file.split(".")[-1] != "json":
            manifest_file = manifest_file + ".json"


        #get the manifest data
        try: 
            manifest_data = json.loads((Path.home() / manifest_file).read_text())
        except Exception as e:
            typer.echo(f"Error reading manifest file: {manifest_file}. {e}")
            raise typer.Exit(1)

        try: 
            validation_results = validate_method_code(
                bpm_data=manifest_data["bpmConfig"], 
                session=self.client.session, 
                base_url=self.client.config['base_url'], 
                body_file=body_file, 
                manifest_data=manifest_data, 
                output=output
            )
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

