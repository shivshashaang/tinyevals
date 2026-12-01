# tinyevals

Small, typed evals for functions and LLMs: define cases, run them, grade the outputs.

> Status: early (v0.0.x). The API may change before 0.1.0.

## Install

```bash
pip install tinyevals
```

## Quickstart

```python
from tinyevals import Case, exact_match, run

cases = [Case(id="double-2", input=2, expected=4), Case(id="double-3", input=3, expected=6)]

for r in run(lambda x: x * 2, cases, exact_match):
    print(r.case.id, "PASS" if r.grade.passed else "FAIL", r.grade.reason)
```

## Concepts

- **Case**: an input and, optionally, the expected output.
- **Grader**: a function `(case, output) -> Grade` that decides pass/fail and a 0–1 score.
- **run**: sends every case through your system and grades the result.

## Development

```bash
pip install -e ".[dev]"
pytest -q && ruff check . && mypy src
```
