

class EpiCtlQueries:

    def __init__(self) -> None:
        """Initialize the EpiCtlQueries."""
        super().__init__()

    def get(entity_type: str) -> None:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.

        Examples:
            epictl get boms
            epictl get bpms
        """
        print(f"Getting all entities of type: {entity_type}")

    
    def describe(entity_type: str, entity_id: str) -> None:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
        """
        print(f"Getting full readout of entity: {entity_id} of type: {entity_type}")
