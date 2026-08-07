import typer

app = typer.Typer()
from . import auth as _auth  # noqa: E402,F401
from . import config as _config  # noqa: E402,F401
from . import queries as _queries  # noqa: E402,F401
from . import mutators as _mutators  # noqa: E402,F401


def main() -> None:
    app()
