from collections.abc import Sequence

from pydantic import BaseModel

from tinyevals.models import CaseResult

_REASON_WIDTH = 60


class Summary(BaseModel):
    """Totals for a list of results. Rates are 0.0 when there are no results."""

    total: int
    passed: int
    pass_rate: float
    mean_score: float
    failures: list[str]


def summarize(results: Sequence[CaseResult]) -> Summary:
    """Count passes, average the scores, and list the ids of failed cases."""
    total = len(results)
    passed = sum(1 for r in results if r.grade.passed)
    return Summary(
        total=total,
        passed=passed,
        pass_rate=passed / total if total else 0.0,
        mean_score=sum(r.grade.score for r in results) / total if total else 0.0,
        failures=[r.case.id for r in results if not r.grade.passed],
    )


def _truncate(text: str, width: int) -> str:
    text = " ".join(text.split())  # one line: collapse newlines and runs of spaces
    return text if len(text) <= width else text[: width - 3] + "..."


def print_table(results: Sequence[CaseResult]) -> None:
    """Print one row per case (id, PASS/FAIL, score, duration, reason) and a summary line."""
    id_width = max([len("id"), *(len(r.case.id) for r in results)])
    print(f"{'id':<{id_width}}  {'result':<6}  {'score':>5}  {'ms':>8}  reason")
    for r in results:
        status = "PASS" if r.grade.passed else "FAIL"
        print(
            f"{r.case.id:<{id_width}}  {status:<6}  {r.grade.score:>5.2f}  "
            f"{r.duration_ms:>8.1f}  {_truncate(r.grade.reason, _REASON_WIDTH)}".rstrip()
        )
    s = summarize(results)
    print(f"\n{s.passed}/{s.total} passed ({s.pass_rate:.0%}), mean score {s.mean_score:.2f}")
