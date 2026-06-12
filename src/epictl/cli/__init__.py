import typer
from abc import ABC, abstractmethod
from typing import Annotated

from ..client import EpiCtlClientInterface
from ..client.method_directives import EpiCtlClientMethodDirectives
from ..client.data_directives import EpiCtlClientDataDirectives


def get_epictl_client(directive: str) -> EpiCtlClientInterface:
    if directive == "method":
        return EpiCtlClientMethodDirectives()
    elif directive == "data":
        return EpiCtlClientDataDirectives()
    else: 
        raise Exception(f"Invalid directive: {directive}")



class EpiCtlClientCliQueriesInterface(ABC):
    @abstractmethod
    def get(self, entity_type: str, output: str = "table") -> None:
        pass

    @abstractmethod
    def describe(
        entity_type: str , 
        entity_id: Annotated[str | None, typer.Argument(help="The ID of the entity to get.")] = "", 
        file: Annotated[str | None, typer.Option(help="The manifest file to use.")] = None,
        code: Annotated[int | None, typer.Option(help="How much code to display. -1 for all. (used for BPMs)")]=None,
        parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity to get the child entities from.")] = "bom",
        parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity to get the child entities from.")] = None,
        output: Annotated[str | None, typer.Option(help="Output the entity in JSON format.")] = "table",
    ) -> None:
        pass

class EpiCtlClientCliMutatorsInterface(ABC): 
    
    @abstractmethod
    def apply(
        entity_type: str,
        filename: Annotated[str, typer.Option(help="The file to apply the entity from.")],
        bodyfile: Annotated[str | None, typer.Option(help="The file path to the body code file.")] = None,
    ) -> None:
        pass    

    @abstractmethod
    def update(
        entity_type: str,
        #entity_id: str,
        filename: Annotated[str, typer.Option(help="The manifest file to update the entity from.")],
        parent_type: Annotated[str | None, typer.Option(help="The type of the parent entity.")] = None,
        parent_id: Annotated[str | None, typer.Option(help="The ID of the parent entity.")] = None,
        name: Annotated[str | None, typer.Option(help="The name of the entity.")] = None,
        description: Annotated[str | None, typer.Option(help="The description of the entity.")] = None,
        bodyFile: Annotated[str | None, typer.Option(help="The file path to the body code file.")] = None,
        isEnabled: Annotated[bool | None, typer.Option(help="Whether the entity is enabled.")] = None,
        group: Annotated[str | None, typer.Option(help="The group of the entity.")] = None,
        order: Annotated[int | None, typer.Option(help="The order of the entity.")] = None,
        source: Annotated[str | None, typer.Option(help="The source of the entity.")] = None,
        reenter_max: Annotated[int | None, typer.Option(help="The reenter max of the entity.")] = None,
        preventDeadloops: Annotated[bool | None, typer.Option(help="Whether the entity has prevent deadloops.")] = None,
        visibilityScope: Annotated[int | None, typer.Option(help="The visibility scope of the entity.")] = None,
        company: Annotated[int | None, typer.Option(help="The company of the entity.")] = None,
        directiveGroup: Annotated[str | None, typer.Option(help="The directive group of the entity.")] = None,
        isUpToDate: Annotated[bool | None, typer.Option(help="Whether the entity is up to date.")] = None,
        cgccode: Annotated[str | None, typer.Option(help="The CGCCode of the entity.")] = None,
        thumbnail: Annotated[str | None, typer.Option(help="The thumbnail of the entity.")] = None,
        compilerDiagnostics: Annotated[str | None, typer.Option(help="The compiler diagnostics of the entity.")] = None,
        bitFlag: Annotated[int | None, typer.Option(help="The bit flag of the entity.")] = None,
        rowMod: Annotated[str | None, typer.Option(help="The row mod of the entity.")] = None,
        directiveType: Annotated[int | None, typer.Option(help="The directive type of the entity.")] = None,
    ) -> None:
        pass

    @abstractmethod
    def delete(
        entity_type: str,
        filename: Annotated[str, typer.Option(help="The manifest file to delete the entity from.")] = None
    ) -> None:
        pass

class EpiCtlClientCliInterface(EpiCtlClientCliQueriesInterface, EpiCtlClientCliMutatorsInterface):
    pass

app = typer.Typer()
# Import command modules so their decorators register on `app`.
from . import auth as _auth  # noqa: E402,F401
from . import config as _config  # noqa: E402,F401
from . import queries as _queries  # noqa: E402,F401
from . import mutators as _mutators  # noqa: E402,F401

#main 
def main() -> None:
    app()