from ..interfaces import EpiCtlCliInterface
from .queries import EpiCtlCliMethodDirectivesQueries
from .mutators import EpiCtlCliMethodDirectivesMutators


class EpiCtlCliMethodDirectives(
    EpiCtlCliInterface,
    EpiCtlCliMethodDirectivesQueries,
    EpiCtlCliMethodDirectivesMutators,
):
    def __init__(self) -> None:
        super().__init__()
