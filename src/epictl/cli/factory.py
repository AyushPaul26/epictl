from .method_directives import EpiCtlCliMethodDirectives
from .data_directives import EpiCtlCliDataDirectives
from .interfaces import EpiCtlCliInterface


def get_epictl_cli(directive: str) -> EpiCtlCliInterface:
    if directive.lower() == "bom":  # bom -> method
        return EpiCtlCliMethodDirectives()
    elif directive.lower() == "table":  # table -> data
        return EpiCtlCliDataDirectives()
    else:
        raise Exception(f"Invalid directive: {directive}")
