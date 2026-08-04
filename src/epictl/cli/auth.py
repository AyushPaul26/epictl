from . import app
from ..client import EpiCtlClientBase

import typer


# authentication test with current context
@app.command()
def auth_test() -> None:
    """
    Test the authentication credentials.
    """
    # test the authentication credentials
    e = EpiCtlClientBase()
    success = e.test_auth()
    if success:
        typer.echo("Authentication credentials are valid.")
    else:
        typer.echo("Authentication credentials are invalid.")
