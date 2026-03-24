class EpiCtlQueries:
    def get(self, entity_type: str) -> list[dict]:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.

        Examples:
            epictl get boms
            epictl get bpms
        """
        #TODO: implement this
        print(f"TODO: Implement get for {entity_type}")
        return []

    def describe(self, entity_type: str, entity_id: str) -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
        """
        #TODO: implement this
        print(f"TODO: Implement describe for {entity_type} {entity_id}")
        return {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "status": "not implemented",
        }
