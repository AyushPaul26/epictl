from ..interfaces import EpiCtlCliInterface
from .queries import EpiCtlCliDataDirectivesQueries
from .mutators import EpiCtlCliDataDirectivesMutators
from ...client.data_directives import EpiCtlClientDataDirectives


class EpiCtlCliDataDirectives(
    EpiCtlCliInterface,
    EpiCtlCliDataDirectivesQueries,
    EpiCtlCliDataDirectivesMutators,
):
    def __init__(self) -> None:
        super().__init__()
        self.client = EpiCtlClientDataDirectives()
