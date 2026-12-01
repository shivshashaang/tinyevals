import time
from collections.abc import Callable, Iterable
from typing import Any

from tinyevals.models import Case, CaseResult, Grade

Grader = Callable[[Case, Any], Grade]


def _error_grade(prefix: str, exc: Exception) -> Grade:
    return Grade(passed=False, score=0.0, reason=f"{prefix}: {type(exc).__name__}: {exc}")


def run(system: Callable[[Any], Any], cases: Iterable[Case], grader: Grader) -> list[CaseResult]:
    """Run every case through `system` and grade the output.

    Never raises because of a case: if `system` raises, the case gets a failed
    Grade with reason "error: <ExceptionType>: <message>" and the run continues.
    `duration_ms` measures only the call to `system`, not grading.
    """
    results = []
    for case in cases:
        start = time.perf_counter()
        try:
            output = system(case.input)
        except Exception as exc:  # noqa: BLE001 - a failing case must not stop the run
            duration_ms = (time.perf_counter() - start) * 1000
            results.append(
                CaseResult(case=case, grade=_error_grade("error", exc), duration_ms=duration_ms)
            )
            continue
        duration_ms = (time.perf_counter() - start) * 1000
        try:
            grade = grader(case, output)
        except Exception as exc:  # noqa: BLE001 - a failing case must not stop the run
            grade = _error_grade("grader error", exc)
        results.append(CaseResult(case=case, output=output, grade=grade, duration_ms=duration_ms))
    return results
