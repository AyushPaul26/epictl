

class EpiCtlMutators:

    def update(entity_type: str, entity_id: str, entity_data: dict) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            entity_id: The UUID of the entity to update.
            entity_data: The data for the updated entity.
        """
        print(f"Updating entity: {entity_id} of type: {entity_type} with data: {entity_data}")

    def apply(entity_type: str, entity_id: str) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            entity_id: The UUID of the entity to apply.
        """
        print(f"Applying entity: {entity_id} of type: {entity_type}")