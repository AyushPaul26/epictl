import typer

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

app = typer.Typer()
# Import command modules so their decorators register on `app`.
from . import auth as _auth  # noqa: E402,F401
from . import config as _config  # noqa: E402,F401
from . import queries as _queries  # noqa: E402,F401
from . import mutators as _mutators  # noqa: E402,F401

#main 
def main() -> None:
    app()