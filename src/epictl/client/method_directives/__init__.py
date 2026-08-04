from ...client import EpiCtlClientInterface
from .mutators import EpiCtlClientMethodDirectivesMutators
from .queries import EpiCtlClientMethodDirectivesQueries


class EpiCtlClientMethodDirectives(
    EpiCtlClientInterface,
    EpiCtlClientMethodDirectivesMutators,
    EpiCtlClientMethodDirectivesQueries,
):
    def __init__(self) -> None:
        super().__init__()
