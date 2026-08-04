from ...client import EpiCtlClientInterface
from .mutators import EpiCtlClientDataDirectivesMutators
from .queries import EpiCtlClientDataDirectivesQueries


class EpiCtlClientDataDirectives(
    EpiCtlClientInterface,
    EpiCtlClientDataDirectivesMutators,
    EpiCtlClientDataDirectivesQueries,
):
    def __init__(self) -> None:
        super().__init__()
