# tinyevals

[![ci](https://github.com/shivshashaang/tinyevals/actions/workflows/ci.yml/badge.svg)](https://github.com/shivshashaang/tinyevals/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/tinyevals)](https://pypi.org/project/tinyevals/)

Small, typed evals for functions and LLMs: define cases, run them, grade the outputs.
One dependency (pydantic). Python 3.10+.

## Install

```bash
pip install tinyevals
pip install "tinyevals[anthropic]"   # optional: use Claude as an LLM judge
```

## Quickstart

```python
from tinyevals import Case, exact_match, print_table, run

cases = [
    Case(id="double-2", input=2, expected=4),
    Case(id="double-3", input=3, expected=6),
    Case(id="double-x", input="x", expected="xx"),
]

results = run(lambda x: x * 2, cases, exact_match)
print_table(results)
```

```text
id        result  score        ms  reason
double-2  PASS     1.00       0.0
double-3  PASS     1.00       0.0
double-x  PASS     1.00       0.0

3/3 passed (100%), mean score 1.00
```

## Concepts

- **Case**: an `id`, an `input`, and optionally the `expected` output.
- **Grader**: a function `(case, output) -> Grade`. A `Grade` has `passed`, a `score` from 0 to 1,
  and a `reason`.
- **run(system, cases, grader)**: calls `system(case.input)` for every case and grades the output.
  Returns a list of `CaseResult` (case, output, grade, `duration_ms`).

## Graders

**`exact_match`**: passes when `output == expected`.

```python
run(my_fn, cases, exact_match)
```

**`numeric_close(tol)`**: passes when `abs(output - expected) <= tol`. Works with ints, floats and
numpy scalars. Anything else is a failed grade.

```python
run(estimate_ate, cases, numeric_close(0.10))
```

**`contains(substring, case_sensitive=False)`**: passes when the output string contains `substring`.

```python
run(chatbot, cases, contains("paris"))
```

**Your own grader**: any function with the same signature works.

```python
from tinyevals import Case, Grade

def short_answer(case: Case, output: str) -> Grade:
    ok = len(output) <= 100
    return Grade(passed=ok, score=1.0 if ok else 0.0, reason="" if ok else "too long")
```

## LLM judge

`llm_judge(rubric, judge, pass_threshold=0.7)` asks a model to score each output against a rubric.
`judge` is any function `str -> str`, so any provider works. The model must reply with
`{"score": 0-1, "reason": "..."}`. Markdown code fences around the JSON are fine.

```python
from tinyevals import Case, llm_judge, print_table, run
from tinyevals.adapters.anthropic import anthropic_judge   # pip install "tinyevals[anthropic]"

grader = llm_judge(
    rubric="The answer is factually correct and directly answers the question.",
    judge=anthropic_judge(model="claude-opus-5-5", max_tokens=1024),
)
cases = [Case(id="capital", input="What is the capital of Australia?", expected="Canberra")]
print_table(run(my_chatbot, cases, grader))
```

Using another provider means writing a judge function yourself:

```python
def my_judge(prompt: str) -> str:
    return some_client.generate(prompt).text

grader = llm_judge("Is the answer polite?", my_judge)
```

If the judge raises, returns malformed JSON, or returns a score outside 0–1, the case fails with
reason `judge error: ...`. The run does not stop. See `examples/llm_judge.py`.

## Reports and files

```python
from tinyevals import load_cases, save_results, summarize

cases = load_cases("cases.jsonl")        # one {"id", "input", "expected"?} object per line
results = run(my_fn, cases, exact_match)
save_results(results, "results.jsonl")   # one CaseResult per line

s = summarize(results)                   # Summary(total, passed, pass_rate, mean_score, failures)
assert s.pass_rate >= 0.9, s.failures
```

`load_cases` raises `ValueError("cases.jsonl:7: missing required field(s): id")` for a bad line,
naming the file and line number.

## Design choices

- **The judge is injected.** `llm_judge` takes a plain `str -> str` function instead of a client.
  The core has no provider SDK, tests use fake judges and never call an API, and switching
  providers means changing one argument.
- **Graders and the runner never raise because of a case.** If your system throws on case 37 of
  500, case 37 fails with reason `error: <Type>: <message>` and the other 499 still run. The same
  goes for broken graders, bad judge replies and outputs of the wrong type. Ctrl-C still stops
  the run. Bad configuration (like `numeric_close(-1)`) raises straight away.
- **JSONL in and out.** One case or result per line, so files are easy to append to, stream, grep
  and diff. A bad line gives an error with its line number.
- **Small, typed API.** Pydantic models, full type hints, `py.typed`, and checked with mypy
  `--strict`.

## Development

```bash
pip install -e ".[dev]"
pytest -q && ruff check . && mypy src
```

## License

MIT
