from typing import Any

import pytest

from tinyevals import Case, Grade, exact_match, run


def _boom_on_b(x: str) -> str:
    if x == "b":
        raise ValueError("bad input")
    return x


def test_system_error_on_one_case_keeps_running() -> None:
    cases = [Case(id=i, input=i, expected=i) for i in ["a", "b", "c"]]
    results = run(_boom_on_b, cases, exact_match)

    assert [r.case.id for r in results] == ["a", "b", "c"]
    assert [r.grade.passed for r in results] == [True, False, True]
    failed = results[1]
    assert failed.grade.score == 0.0
    assert failed.grade.reason == "error: ValueError: bad input"
    assert failed.output is None


def test_every_case_errors() -> None:
    def always_fails(x: Any) -> Any:
        raise RuntimeError("down")

    results = run(always_fails, [Case(id="a", input=1), Case(id="b", input=2)], exact_match)
    assert all(not r.grade.passed for r in results)
    assert all(r.grade.reason == "error: RuntimeError: down" for r in results)


def test_error_with_empty_message() -> None:
    def fails(x: Any) -> Any:
        raise KeyError

    [result] = run(fails, [Case(id="a", input=1)], exact_match)
    assert result.grade.reason.startswith("error: KeyError")


def test_grader_error_becomes_failed_grade() -> None:
    def bad_grader(case: Case, output: Any) -> Grade:
        raise TypeError("grader broke")

    [result] = run(lambda x: x, [Case(id="a", input=1)], bad_grader)
    assert not result.grade.passed
    assert result.grade.reason == "grader error: TypeError: grader broke"
    assert result.output == 1


def test_keyboard_interrupt_is_not_swallowed() -> None:
    def interrupted(x: Any) -> Any:
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        run(interrupted, [Case(id="a", input=1)], exact_match)


def test_duration_is_recorded() -> None:
    results = run(_boom_on_b, [Case(id="a", input="a"), Case(id="b", input="b")], exact_match)
    assert all(r.duration_ms >= 0 for r in results)


def test_empty_cases() -> None:
    assert run(lambda x: x, [], exact_match) == []


def test_run_accepts_any_iterable_of_cases() -> None:
    cases = (Case(id=str(i), input=i, expected=i) for i in range(3))
    assert [r.grade.passed for r in run(lambda x: x, cases, exact_match)] == [True] * 3


def test_grader_returning_out_of_range_score_is_a_grader_error() -> None:
    def sloppy(case: Case, output: Any) -> Grade:
        return Grade(passed=True, score=7.0)

    [result] = run(lambda x: x, [Case(id="a", input=1)], sloppy)
    assert not result.grade.passed
    assert result.grade.reason.startswith("grader error: ValidationError")


@pytest.mark.parametrize("score", [-0.1, 1.01, float("nan")])
def test_grade_score_must_be_in_range(score: float) -> None:
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Grade(passed=False, score=score)
