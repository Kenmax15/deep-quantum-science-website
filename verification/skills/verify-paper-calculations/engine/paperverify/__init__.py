"""paperverify: independent verification of the analytical results of a scientific paper."""
from .engine import Claim, run, save, summary
from . import checks

__version__ = "0.1.0"
