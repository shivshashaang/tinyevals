import math
from typing import Any

import pytest

from tinyevals import Case, contains, exact_match, numeric_close, run


def _case(expected: Any = None) -> Case:
    return Case(id="c", input=None, expected=expected)


# exact_match


def test_exact_match_pass() -> None:
    grade = exact_match(_case("hi"), "hi")
    assert grade.passed and grade.score == 1.0 and grade.reason == ""


def test_exact_match_fail_reason_uses_repr() -> None:
    grade = exact_match(_case("4"), 4)
    assert not grade.passed
    assert grade.reason == "expected '4', got 4"


# numeric_close


@pytest.mark.parametrize("output", [1.0, 1.1, 0.9, 1, 1.05])
def test_numeric_close_passes_within_tol(output: float) -> None:
    assert numeric_close(0.1)(_case(1.0), output).passed


def test_numeric_close_boundary_is_inclusive() -> None:
    assert numeric_close(0.5)(_case(1), 1.5).passed
    assert numeric_close(0.0)(_case(3), 3).passed


def test_numeric_close_fail() -> None:
    grade = numeric_close(0.1)(_case(1.0), 1.5)
    assert not grade.passed
    assert grade.score == 0.0
    assert "off by 0.5" in grade.reason


@pytest.mark.parametrize("output", ["1.0", None, [1.0], True, {"x": 1}])
def test_numeric_close_bad_output_fails_cleanly(output: Any) -> None:
    grade = numeric_close(0.1)(_case(1.0), output)
    assert not grade.passed
    assert grade.reason.startswith("output is not a number")


def test_numeric_close_bad_expected_fails_cleanly() -> None:
    grade = numeric_close(0.1)(_case(None), 1.0)
    assert not grade.passed
    assert grade.reason.startswith("expected value is not a number")


def test_numeric_close_nan_output_fails() -> None:
    assert not numeric_close(0.1)(_case(1.0), math.nan).passed


def test_numeric_close_inf() -> None:
    assert not numeric_close(0.1)(_case(1.0), math.inf).passed


@pytest.mark.parametrize("tol", [-0.1, math.nan, "0.1", True])
def test_numeric_close_rejects_bad_tol(tol: Any) -> None:
    with pytest.raises(ValueError, match="tol"):
        numeric_close(tol)


def test_numeric_close_in_run() -> None:
    cases = [Case(id="a", input=1, expected=2.0), Case(id="b", input="x", expected=2.0)]
    results = run(lambda x: x * 2, cases, numeric_close(0.01))
    assert [r.grade.passed for r in results] == [True, False]


# contains


def test_contains_case_insensitive_by_default() -> None:
    assert contains("paris")(_case(), "The capital is PARIS.").passed


def test_contains_case_sensitive() -> None:
    grader = contains("Paris", case_sensitive=True)
    assert grader(_case(), "Paris!").passed
    grade = grader(_case(), "paris!")
    assert not grade.passed
    assert grade.reason == "'Paris' not found in output"


def test_contains_fail() -> None:
    grade = contains("rome")(_case(), "The capital is Paris.")
    assert not grade.passed and grade.score == 0.0


@pytest.mark.parametrize("output", [None, 42, ["paris"], b"paris"])
def test_contains_non_string_output_fails_cleanly(output: Any) -> None:
    grade = contains("paris")(_case(), output)
    assert not grade.passed
    assert grade.reason.startswith("output is not a string")


def test_contains_empty_substring_always_passes() -> None:
    assert contains("")(_case(), "").passed


def test_contains_unicode_casefold() -> None:
    assert contains("STRASSE")(_case(), "straße").passed


def test_numeric_close_reason_is_ascii() -> None:
    assert numeric_close(0.1)(_case(1.0), 2.0).reason.isascii()


def test_numeric_close_just_outside_tol_fails() -> None:
    assert not numeric_close(0.1)(_case(1.0), 1.1001).passed


# review fixes


class _NoTruth:
    """Like a numpy array: == returns something whose truth value is ambiguous."""

    def __eq__(self, other: object) -> Any:
        return self

    def __bool__(self) -> bool:
        raise ValueError("truth value is ambiguous")

    __hash__ = None  # type: ignore[assignment]


def test_exact_match_uncomparable_output_fails_cleanly() -> None:
    grade = exact_match(_case([1, 2]), _NoTruth())
    assert not grade.passed
    assert grade.reason.startswith("cannot compare output with expected: ValueError")


def test_numeric_close_accepts_other_real_types() -> None:
    from fractions import Fraction

    assert numeric_close(0.01)(_case(0.5), Fraction(1, 2)).passed
    assert numeric_close(0.01)(_case(Fraction(1, 2)), 0.5).passed


def test_numeric_close_accepts_numpy_scalars() -> None:
    np = pytest.importorskip("numpy")
    assert numeric_close(0.01)(_case(0.25), np.float32(0.25)).passed
    assert numeric_close(0)(_case(3), np.int64(3)).passed


def test_numeric_close_rejects_complex() -> None:
    assert not numeric_close(0.1)(_case(1.0), 1 + 0j).passed


def test_numeric_close_huge_int_fails_cleanly() -> None:
    grade = numeric_close(0.1)(_case(0), 10**400)
    assert not grade.passed
    assert grade.reason.startswith("number too large to compare")


def test_numeric_close_inf_tol_passes_anything_finite() -> None:
    assert numeric_close(math.inf)(_case(0), 1e300).passed


@pytest.mark.parametrize("case_sensitive", [True, False])
def test_contains_rejects_non_str_substring(case_sensitive: bool) -> None:
    with pytest.raises(TypeError, match="substring must be a str"):
        contains(123, case_sensitive)  # type: ignore[arg-type]
