"""tinyevals: small, typed evals for functions and LLMs."""

from tinyevals.graders import contains, exact_match, numeric_close
from tinyevals.models import Case, CaseResult, Grade
from tinyevals.runner import Grader, run

__all__ = [
    "Case",
    "CaseResult",
    "Grade",
    "Grader",
    "contains",
    "exact_match",
    "numeric_close",
    "run",
]
__version__ = "0.0.1"
