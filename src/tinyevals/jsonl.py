import json
import os
from pathlib import Path

from pydantic import ValidationError

from tinyevals.models import Case, CaseResult

StrPath = str | os.PathLike[str]


def load_cases(path: StrPath) -> list[Case]:
    """Read cases from a JSONL file: one JSON object per line, blank lines skipped.

    Each object needs `id` (string) and `input`; `expected` is optional.
    Raises ValueError naming the line number when a line is malformed.
    """
    cases = []
    with Path(path).open(encoding="utf-8") as f:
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
                cases.append(Case.model_validate(data))
            except ValidationError as exc:
                problems = "; ".join(
                    f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in exc.errors()
                )
                raise ValueError(f"{path}:{lineno}: invalid case: {problems}") from exc
    return cases


def save_results(results: list[CaseResult], path: StrPath) -> None:
    """Write one JSON object per result. Values JSON can't encode are written as their repr()."""
    with Path(path).open("w", encoding="utf-8") as f:
        f.writelines(result.model_dump_json(fallback=repr) + "\n" for result in results)
