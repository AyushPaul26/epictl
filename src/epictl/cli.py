import typer

from .epictl import EpiCtl

app = typer.Typer()

# get all entities of a given type
@app.command()
def get(
    entity_type: str = typer.Argument(..., help="The type of entity to get."),
) -> None:
    """
    Get all entities of the given type.

    Args:
        entity_type: The type of entity to get.

    Examples:
        epictl get boms
        epictl get bpms
    """
    EpiCtl.get(entity_type)

# get a full readout of a single entity of a given type
@app.command()
def describe(
    entity_type: str = typer.Argument(..., help="The type of entity to get."),
    entity_id: str = typer.Argument(..., help="The UUID of the entity to get."),
) -> None:
    """
    Get a full readout of a single entity of the given type.

    Args:
        entity_type: The type of entity to get.
        entity_id: The UUID of the entity to get.

    Examples:
        epictl describe boms 123e4567-e89b-12d3-a456-426614174000
        epictl describe bpms 123e4567-e89b-12d3-a456-426614174000
    """
    EpiCtl.describe(entity_type, entity_id)


def main() -> None:
    app()
