import math
import numbers
from typing import Any

from tinyevals.models import Case, Grade
from tinyevals.runner import Grader


def _is_number(value: Any) -> bool:
    # numbers.Real covers int, float, Fraction and numpy scalars (np.float32, np.int64).
    # bool is a subclass of int, but True == 1 is almost never what an eval means.
    return isinstance(value, numbers.Real) and not isinstance(value, bool)


def _pass() -> Grade:
    return Grade(passed=True, score=1.0)


def _fail(reason: str) -> Grade:
    return Grade(passed=False, score=0.0, reason=reason)


def exact_match(case: Case, output: Any) -> Grade:
    """Pass when the output equals the expected value exactly."""
    try:
        equal = bool(output == case.expected)
    except Exception as exc:  # noqa: BLE001 - e.g. numpy arrays have no single truth value
        return _fail(f"cannot compare output with expected: {type(exc).__name__}: {exc}")
    if equal:
        return _pass()
    return _fail(f"expected {case.expected!r}, got {output!r}")


def numeric_close(tol: float) -> Grader:
    """Return a grader that passes when `abs(output - expected) <= tol`.

    The boundary is inclusive and tolerant of float rounding, so `numeric_close(0.1)`
    passes 1.1 against 1.0.

    Fails (never raises) when the output or expected value is not an int or float.
    """
    if not _is_number(tol) or math.isnan(tol) or tol < 0:
        raise ValueError(f"tol must be a non-negative number, got {tol!r}")

    def grade(case: Case, output: Any) -> Grade:
        if not _is_number(output):
            return _fail(f"output is not a number: {output!r}")
        if not _is_number(case.expected):
            return _fail(f"expected value is not a number: {case.expected!r}")
        try:
            diff = abs(float(output) - float(case.expected))
        except OverflowError:
            return _fail(f"number too large to compare: {output!r} vs {case.expected!r}")
        # isclose absorbs float noise on the boundary: abs(1.1 - 1.0) is 0.10000000000000009.
        if diff <= tol or math.isclose(diff, tol):
            return _pass()
        return _fail(f"expected {case.expected!r} +/- {tol}, got {output!r} (off by {diff:g})")

    return grade


def contains(substring: str, case_sensitive: bool = False) -> Grader:
    """Return a grader that passes when the output string contains `substring`.

    Fails (never raises) when the output is not a string.
    """
    if not isinstance(substring, str):
        raise TypeError(f"substring must be a str, got {type(substring).__name__}")
    needle = substring if case_sensitive else substring.casefold()

    def grade(case: Case, output: Any) -> Grade:
        if not isinstance(output, str):
            return _fail(f"output is not a string: {output!r}")
        haystack = output if case_sensitive else output.casefold()
        if needle in haystack:
            return _pass()
        return _fail(f"{substring!r} not found in output")

    return grade
