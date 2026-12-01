from typing import Any

from tinyevals.models import Case, Grade


def exact_match(case: Case, output: Any) -> Grade:
    """Pass when the output equals the expected value exactly."""
    passed = output == case.expected
    return Grade(
        passed=passed,
        score=1.0 if passed else 0.0,
        reason="" if passed else f"expected {case.expected!r}, got {output!r}",
    )
