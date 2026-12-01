from collections.abc import Callable
from typing import Any

from tinyevals.models import Case, CaseResult, Grade

Grader = Callable[[Case, Any], Grade]


def run(system: Callable[[Any], Any], cases: list[Case], grader: Grader) -> list[CaseResult]:
    """Run every case through `system` and grade the output."""
    results = []
    for case in cases:
        output = system(case.input)
        results.append(CaseResult(case=case, output=output, grade=grader(case, output)))
    return results
