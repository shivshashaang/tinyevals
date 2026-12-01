"""tinyevals: small, typed evals for functions and LLMs."""

from tinyevals.graders import exact_match
from tinyevals.models import Case, CaseResult, Grade
from tinyevals.runner import run

__all__ = ["Case", "CaseResult", "Grade", "exact_match", "run"]
__version__ = "0.0.1"
