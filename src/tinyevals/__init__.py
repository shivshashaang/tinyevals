"""tinyevals: small, typed evals for functions and LLMs."""

from tinyevals.graders import contains, exact_match, numeric_close
from tinyevals.jsonl import load_cases, save_results
from tinyevals.models import Case, CaseResult, Grade
from tinyevals.report import Summary, print_table, summarize
from tinyevals.runner import Grader, run

__all__ = [
    "Case",
    "CaseResult",
    "Grade",
    "Grader",
    "Summary",
    "contains",
    "exact_match",
    "load_cases",
    "numeric_close",
    "print_table",
    "run",
    "save_results",
    "summarize",
]
__version__ = "0.0.1"
