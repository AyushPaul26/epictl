import typer
import pathlib
from pathlib import Path
from typing import Annotated

from ..interfaces import EpiCtlCliMutatorsInterface


class EpiCtlCliDataDirectivesMutators(EpiCtlCliMutatorsInterface):
    def __init__(self) -> None:
        super().__init__()

    def update(
        self,
        entity_type: str,
        manifest_file_path: Annotated[pathlib.Path, typer.Option(help="The manifest file to update the entity from.")],
        manifest_data: Annotated[dict, typer.Option(help="The data of the entity.")] = None,
       # parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity.")] = None,
       # parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity.")] = None,
        entity_data: Annotated[dict, typer.Option(help="The data of the entity.")] = None,
    ) -> None:
        """Update an existing entity of the given type.

            Args:
                entity_type: The type of entity to update.
                entity_id: The UUID of the entity to update.
                name: The name of the entity.
                description: The description of the entity.
                body: The body of the entity.
                is_enabled: Whether the entity is enabled.
                group: The group of the entity.

            Examples:
                epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled T
        """

        try:
            self.client.update(entity_type=entity_type, manifest_file_path=manifest_file_path, manifest_data=manifest_data, entity_data=entity_data) #not sure if only updating manifest bpms or other bpms from epicor too
        except Exception as e:
            typer.echo(f"Error updating entity: {e}")
            raise typer.Exit(1)

    # epictl apply BPM -f manifest.json. parent_id from manifest.json
    def apply(
        self,
        entity_type: str,
        manifest_file_path: Annotated[pathlib.Path, typer.Option(help="The manifest file to apply the entity from.")],
        manifest_data: Annotated[dict, typer.Option(help="The data of the entity.")] = None,
        bodyfile: Annotated[pathlib.Path | None, typer.Option(help="The file path to the body code file.")] = None,
    ) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            file: The file to apply the entity from.
            bodyfile: The file path to the body code file.
        Examples:
            epictl apply bpm --file manifest.json --bodyfile <body_code_file_path>
        """
        #apply the entity
        try:
            response, updated = self.client.apply(
                entity_type=entity_type, 
                manifest_file_path=manifest_file_path, 
                manifest_data=manifest_data, 
                bodyfile=(Path.home() / bodyfile) if bodyfile else None
            )
        except Exception as e:
            typer.echo(f"Error applying entity: {e}")
            raise typer.Exit(1)

        return response, updated


    def delete(
        self,
        entity_type: Annotated[str, typer.Argument(help="The type of entity to delete.")],
        manifest_data: Annotated[dict, typer.Argument(help="The data of the entity.")],
        manifest_file_path: Annotated[pathlib.Path, typer.Argument(help="The manifest file to delete the entity from.")],
    ) -> None:
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            file: The manifest file to delete the entity from.
        """

        try: 
            self.client.delete(entity_type=entity_type, manifest_data=manifest_data, manifest_file_path=manifest_file_path)
        except Exception as e:
            typer.echo(f"Error deleting entity: {e}")
            raise typer.Exit(1)