class EpiCtlMutators:
    def update(self, 
        entity_type: str, 
        entity_id: str, 
        entity_data: dict,
        force: bool = False
        #todo: add other options here, such as --name, --group, etc.
    ) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            entity_id: The UUID of the entity to update.
            entity_data: The data for the updated entity.
        """
        #TODO: implement this
        print(f"Updating entity: {entity_id} of type: {entity_type} with data: {entity_data}")

    def apply(
        self, 
        entity_type: str, 
        entity_id: str,
        force: bool = False
        #todo: add other options here, such as --name, --group, etc.
    ) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            entity_id: The UUID of the entity to apply.
        """
        #TODO: implement this
        print(f"TODO: Implement apply for {entity_type} {entity_id}")