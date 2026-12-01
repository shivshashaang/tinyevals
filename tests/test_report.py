import pytest

from tinyevals import Case, CaseResult, Grade, print_table, summarize


def _result(case_id: str, passed: bool, score: float, reason: str = "") -> CaseResult:
    return CaseResult(
        case=Case(id=case_id, input=None),
        grade=Grade(passed=passed, score=score, reason=reason),
        duration_ms=12.345,
    )


def test_summarize_empty() -> None:
    s = summarize([])
    assert (s.total, s.passed, s.pass_rate, s.mean_score, s.failures) == (0, 0, 0.0, 0.0, [])


def test_summarize_mixed() -> None:
    results = [
        _result("a", True, 1.0),
        _result("b", False, 0.5),
        _result("c", False, 0.0),
        _result("d", True, 0.9),
    ]
    s = summarize(results)
    assert s.total == 4
    assert s.passed == 2
    assert s.pass_rate == 0.5
    assert s.mean_score == pytest.approx(0.6)
    assert s.failures == ["b", "c"]


def test_summarize_all_pass() -> None:
    s = summarize([_result("a", True, 1.0)])
    assert s.pass_rate == 1.0 and s.failures == []


def test_print_table_rows_and_summary(capsys: pytest.CaptureFixture[str]) -> None:
    print_table([_result("short", True, 1.0), _result("a-longer-id", False, 0.25, "wrong")])
    lines = capsys.readouterr().out.splitlines()

    assert lines[0].startswith("id")
    assert lines[1].split() == ["short", "PASS", "1.00", "12.3"]
    assert lines[2].split() == ["a-longer-id", "FAIL", "0.25", "12.3", "wrong"]
    assert lines[-1] == "1/2 passed (50%), mean score 0.62"
    # columns line up: status starts at the same offset on every row
    assert lines[1].index("PASS") == lines[2].index("FAIL")


def test_print_table_truncates_long_reason(capsys: pytest.CaptureFixture[str]) -> None:
    print_table([_result("a", False, 0.0, "x" * 200)])
    row = capsys.readouterr().out.splitlines()[1]
    reason = row.split()[-1]
    assert len(reason) == 60
    assert reason.endswith("...")


def test_print_table_reason_exactly_60_not_truncated(capsys: pytest.CaptureFixture[str]) -> None:
    print_table([_result("a", False, 0.0, "y" * 60)])
    assert capsys.readouterr().out.splitlines()[1].split()[-1] == "y" * 60


def test_print_table_multiline_reason_stays_on_one_row(
    capsys: pytest.CaptureFixture[str],
) -> None:
    print_table([_result("a", False, 0.0, "line one\nline two")])
    lines = capsys.readouterr().out.splitlines()
    assert lines[1].endswith("line one line two")
    assert len(lines) == 4  # header, one row, blank, summary


def test_print_table_empty(capsys: pytest.CaptureFixture[str]) -> None:
    print_table([])
    assert capsys.readouterr().out.splitlines()[-1] == "0/0 passed (0%), mean score 0.00"
