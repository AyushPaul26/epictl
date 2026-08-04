import typer


app = typer.Typer()
# Import command modules so their decorators register on `app`.
from . import auth as _auth  # noqa: E402,F401
from . import config as _config  # noqa: E402,F401
from . import queries as _queries  # noqa: E402,F401
from . import mutators as _mutators  # noqa: E402,F401


# main
def main() -> None:
    app()
