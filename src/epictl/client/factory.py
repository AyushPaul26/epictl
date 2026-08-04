from . import EpiCtlClientInterface
from .method_directives import EpiCtlClientMethodDirectives
from .data_directives import EpiCtlClientDataDirectives


def get_epictl_client(directive: str) -> EpiCtlClientInterface:
    if directive.lower() == "bom":  # bom -> method
        return EpiCtlClientMethodDirectives()
    elif directive.lower() == "table":  # table -> data
        return EpiCtlClientDataDirectives()
    else:
        raise Exception(f"Invalid directive: {directive}")
