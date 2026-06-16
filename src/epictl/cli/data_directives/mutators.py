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
        response: dict,
        updated: bool,
    ) -> None:
        """Update an existing entity of the given type.

            Args:
                entity_type: The type of entity to update.
                response: The response from the client update method.
                updated: Whether the entity was updated.
        """
        if updated:
            typer.echo(f"Entity {response['DirectiveID']} of type {entity_type} has been updated.")
        else: 
            typer.echo(f"Entity {response['DirectiveID']} of type {entity_type} has not been updated.")
       

    # epictl apply BPM -f manifest.json. parent_id from manifest.json
    def apply(
        self,
        entity_type: str,
        response: dict,
        updated: bool,
    ) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            response: The response from the client apply method.
            updated: Whether the entity was applied.
        Examples:
            epictl apply bpm
        """
        if updated:
            typer.echo(f"Entity {response['DirectiveID']} of type {entity_type} has been applied.")
        else: 
            typer.echo(f"Entity {response['DirectiveID']} of type {entity_type} has not been applied.")

    def delete(
        self,
        entity_type: str,
        response: dict,
        deleted: bool,
    ) -> None:
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            file: The manifest file to delete the entity from.
        """

        if deleted:
            typer.echo(f"Entity {response['DirectiveID']} of type {entity_type} has been deleted.")
        else: 
            typer.echo(f"Entity {response['DirectiveID']} of type {entity_type} has not been deleted.")