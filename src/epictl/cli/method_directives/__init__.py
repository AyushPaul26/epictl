from ..interfaces import EpiCtlCliInterface
from .queries import EpiCtlCliMethodDirectivesQueries
from .mutators import EpiCtlCliMethodDirectivesMutators
from ...client.method_directives import EpiCtlClientMethodDirectives

class EpiCtlCliMethodDirectives(EpiCtlCliInterface, EpiCtlCliMethodDirectivesQueries, EpiCtlCliMethodDirectivesMutators):
    def __init__(self) -> None:
        super().__init__()
        self.client = EpiCtlClientMethodDirectives()