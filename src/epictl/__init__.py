"""Top-level package for epictl - Epicor CLI."""

__author__ = "Jacob Graham"
__email__ = "jacobgraham@woosterbrush.com"

#from .client import EpiCtlClient
from .client import EpiCtlClientInterface
__all__ = ["EpiCtlClient"]
