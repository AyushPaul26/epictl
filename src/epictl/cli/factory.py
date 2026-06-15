from .method_directives import EpiCtlCliMethodDirectives
from .data_directives import EpiCtlCliDataDirectives

def get_epictl_cli(directive: str) -> EpiCtlCliMethodDirectives | EpiCtlCliDataDirectives:
    if directive.lower() == "method":
        return EpiCtlCliMethodDirectives()
    elif directive.lower() == "data":
        return EpiCtlCliDataDirectives()
    else: 
        raise Exception(f"Invalid directive: {directive}")