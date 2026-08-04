import pathlib

from ..interfaces import EpiCtlCliMutatorsInterface


class EpiCtlCliMethodDirectivesMutators(EpiCtlCliMutatorsInterface):
    def __init__(self) -> None:
        super().__init__()

    def update(
        self,
        response: dict,
        updated: bool,
        entity_type: str,
    ) -> dict:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            response: The response from the client update method.
            updated: Whether the entity was updated.

        """

        if updated:
            message = f"Entity {response['DirectiveID'] if response['DirectiveID'] else response['Name']} of type {entity_type} has been updated."
        else:
            message = f"Entity {response['DirectiveID'] if response['DirectiveID'] else {response['Name']}} of type {entity_type} has not been updated."

        return {
            "success": updated,
            "message": message,
            "entity_type": entity_type,
        }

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
            file: The file to apply the entity from.
            bodyfile: The file path to the body code file.
        Examples:
            epictl apply bpm --file manifest.json --bodyfile <body_code_file_path>
        """
        if updated:
            message = f"Entity {response['Name']} of type {entity_type} has been applied."
        else:
            message = f"Entity {response['Name']} of type {entity_type} has not been applied."

        return {
            "success": updated,
            "message": message,
            "entity_type": entity_type,
        }

    def delete(
        self,
        entity_type: str,
        file: pathlib.Path,
        deleted: bool,
    ) -> None:
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            file: The file to delete the entity from.
            deleted: Whether the entity was deleted.
        """

        if deleted:
            message = (
                f"Entity {file.name} of type {entity_type} has been deleted."
            )
        else:
            message = f"Entity {file.name} of type {entity_type} has not been deleted."

        return {
            "success": deleted,
            "message": message,
            "entity_type": entity_type,
        }

    def init_manifest(
        self,
        results: pathlib.Path,
        success: bool,
        duplicate: bool,
        entity_type: str,
    ) -> dict:
        """Initialize a manifest for the given entity type.

        Args:
            entity_type: The type of entity to initialize a manifest for.
        Returns:
            The success, duplicate, message, results, entity_type.
        """
        if success:
            message = f"Manifest {results} of type {entity_type} has been initialized."
        elif duplicate:
            message = (
                f"Manifest {results} of type {entity_type} already exists."
            )
        else:
            message = f"Manifest {results} of type {entity_type} has not been initialized."

        return {
            "success": success,
            "duplicate": duplicate,
            "message": message,
            "results": str(results),
            "entity_type": entity_type,
        }

    def clone_manifest(
        self,
        results: pathlib.Path,
        success: bool,
        duplicate: bool,
        entity_type: str,
    ) -> dict:
        """Clone a manifest for the given entity type.

        Args:
            results: The results from the client clone_manifest method.
            success: Whether the manifest was cloned successfully.
            duplicate: Whether the manifest already exists.
            entity_type: The type of entity to clone a manifest for.
        """
        if success:
            message = (
                f"Manifest {results} of type {entity_type} has been cloned."
            )
        elif duplicate:
            message = (
                f"Manifest {results} of type {entity_type} already exists."
            )
        else:
            message = f"Manifest {results} of type {entity_type} has not been cloned."

        return {
            "success": success,
            "duplicate": duplicate,
            "message": message,
            "results": str(results),
            "entity_type": entity_type,
        }
