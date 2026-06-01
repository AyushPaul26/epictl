import os
import json
from ...client.constants import HOME_DIR


def get_bom_id(entity_type: str, entity_id: str, bom_id: str | None = None) -> str:
    """Get the BOM ID for the given entity.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        bom_id: The BOM ID to use.
    Returns:
        The BOM ID for the given entity.
    """
    if bom_id is not None:
        return bom_id
    elif entity_type == "bpm":
        with open(os.path.join(HOME_DIR, "manifest.json"), "r") as f:
            manifest_data = json.load(f)
        return manifest_data["bomId"]
    else:
        return entity_id

def get_table_id(entity_type: str, entity_id: str, parent_id: str | None = None) -> str:
    """Get the table ID for the given entity.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        parent_id: The ID of the parent entity to get the child entities from.
    Returns:
        The table ID for the given entity.
    """
    if entity_id is not None:
        return entity_id
    elif parent_id is not None:
        return parent_id
    else:
        raise Exception("No entity ID or parent ID provided")