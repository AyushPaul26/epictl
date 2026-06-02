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
    if bom_id:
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
    if parent_id is not None:
        return parent_id
    elif entity_id is not None:
        return entity_id
    else:
        raise Exception("No entity ID or parent ID provided")

    
def find_entity(entities: list[dict], entity_id: str, key: str = "SysRowID") -> dict | None:
    """Find the entity in the list of entities.

    Args:
        entities: The list of entities to search through.
        entity_id: The ID of the entity to find.
        key: The key to use to find the entity.
    Returns:
        The entity if found, None otherwise.
    """
    for entity in entities:
        if entity[key] == entity_id:
            return entity
    return None