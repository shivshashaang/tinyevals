import json
import os
from collections.abc import Iterable
from pathlib import Path

from pydantic import ValidationError

from tinyevals.models import Case, CaseResult

StrPath = str | os.PathLike[str]


def load_cases(path: StrPath) -> list[Case]:
    """Read cases from a JSONL file: one JSON object per line, blank lines skipped.

    Each object needs `id` (string) and `input`; `expected` is optional. Ids must be unique.
    Raises ValueError naming the line number when a line is malformed.
    """
    cases = []
    first_seen: dict[str, int] = {}
    # utf-8-sig also reads files saved "UTF-8 with BOM", e.g. by Windows Notepad.
    with Path(path).open(encoding="utf-8-sig") as f:
        for lineno, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: invalid JSON: {exc.msg}") from exc
            if not isinstance(data, dict):
                # ValueError, not TypeError: callers catch one error type for any bad line.
                raise ValueError(  # noqa: TRY004
                    f"{path}:{lineno}: expected a JSON object, got {type(data).__name__}"
                )
            missing = [key for key in ("id", "input") if key not in data]
            if missing:
                raise ValueError(f"{path}:{lineno}: missing required field(s): {', '.join(missing)}")
            try:
                case = Case.model_validate(data)
            except ValidationError as exc:
                problems = "; ".join(
                    f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in exc.errors()
                )
                raise ValueError(f"{path}:{lineno}: invalid case: {problems}") from exc
            if case.id in first_seen:
                raise ValueError(
                    f"{path}:{lineno}: duplicate id {case.id!r} (first on line {first_seen[case.id]})"
                )
            first_seen[case.id] = lineno
            cases.append(case)
    return cases


def save_results(results: Iterable[CaseResult], path: StrPath) -> None:
    """Write one JSON object per result. Values JSON can't encode are written as their repr()."""
    with Path(path).open("w", encoding="utf-8") as f:
        f.writelines(result.model_dump_json(fallback=repr) + "\n" for result in results)
