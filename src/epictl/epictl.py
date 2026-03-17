class EpiCtl:
    @staticmethod
    def get(entity_type: str) -> None:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.

        Examples:
            epictl get boms
            epictl get bpms
        """
        print(f"Getting all entities of type: {entity_type}")

    
    @staticmethod
    def describe(entity_type: str, entity_id: str) -> None:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
        """
        print(f"Getting full readout of entity: {entity_id} of type: {entity_type}")

    @staticmethod
    def update(entity_type: str, entity_id: str, entity_data: dict) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            entity_id: The UUID of the entity to update.
            entity_data: The data for the updated entity.
        """
        print(f"Updating entity: {entity_id} of type: {entity_type} with data: {entity_data}")

    @staticmethod
    def apply(entity_type: str, entity_id: str) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            entity_id: The UUID of the entity to apply.
        """
        print(f"Applying entity: {entity_id} of type: {entity_type}")