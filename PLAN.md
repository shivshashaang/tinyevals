# tinyevals build plan

Step 0 already works: `Case`, `Grade`, `CaseResult`, an `exact_match` grader, a `run()` function, one test, CI and a README.

Do one step at a time. After each step, `pytest -q && ruff check . && mypy src` must pass, then commit.
Paste each prompt into Claude Code as written. Read the diff before you commit — you should be able to explain every line.

Target for v0.1.0: steps 1–8, then publish. Step 9 is the payoff for your resume.

---

## Step 1 — Runner survives errors

> In `src/tinyevals/runner.py`, if `system(case.input)` raises, don't crash the run. Record a failed `Grade` with score 0 and `reason="error: <ExceptionType>: <message>"`, and keep going. Also record how long each case took: add `duration_ms: float` to `CaseResult`. Add tests: a system that raises on one case still returns results for all cases; duration is >= 0.

Why it matters: a library that dies on case 37 of 500 is useless. This is the "edge cases" Crowe asks about.

## Step 2 — Two more graders

> Add to `graders.py`: `numeric_close(tol: float)` that returns a grader passing when `abs(output - expected) <= tol` (fail cleanly if output isn't a number), and `contains(substring: str, case_sensitive: bool = False)`. Export both from `__init__.py`. Test pass, fail, and bad-input cases for each.

Note: `numeric_close(tol)` returns a function. That's a "grader factory" — be ready to explain why.

## Step 3 — Summary report

> Add `src/tinyevals/report.py` with `summarize(results) -> Summary` (Pydantic model: total, passed, pass_rate, mean_score, failures: list of case ids) and `print_table(results)` that prints one row per case (id, PASS/FAIL, score, duration, reason truncated to 60 chars) plus a summary line. No new dependencies. Test `summarize` on an empty list (pass_rate 0, no divide-by-zero) and on mixed results.

## Step 4 — Load and save cases (JSONL)

> Add `load_cases(path) -> list[Case]` reading JSONL (one case per line) and `save_results(results, path)` writing JSONL. Raise a clear `ValueError` with the line number when a line is malformed or missing `id`/`input`. Test round-tripping and the malformed-line error using `tmp_path`.

## Step 5 — LLM judge grader (the important one)

> Add `src/tinyevals/judge.py` with `llm_judge(rubric: str, judge: Callable[[str], str], pass_threshold: float = 0.7)`. It builds a prompt from the rubric, the case input, the expected output (if any) and the system output; asks the judge to reply with JSON `{"score": 0-1, "reason": "..."}`; parses it with Pydantic into a `Grade`. `judge` is any function str -> str, so the library stays provider-agnostic. If the judge returns malformed JSON or a score outside 0–1, return a failed Grade with reason "judge error: ..." — never raise. Test with fake judge functions (valid JSON, malformed JSON, score 1.4, JSON wrapped in ```json fences).

Interview point: the judge is injected, so tests never call a real API, and swapping Claude for Gemini is one line.

## Step 6 — Optional Anthropic adapter

> Add an optional extra `anthropic` in pyproject (`pip install tinyevals[anthropic]`). Add `src/tinyevals/adapters/anthropic.py` with `anthropic_judge(model: str, max_tokens: int = 300) -> Callable[[str], str]`. Import `anthropic` lazily inside the function and raise a helpful ImportError if it's missing. Add `examples/llm_judge.py` that grades 3 short answers with a rubric. Do not call the API in tests.

## Step 7 — Second-opinion review

> (Paste into Codex or a fresh Claude session) Review this repo as a maintainer of a Python library. List: public API names that are confusing, missing edge-case tests, type-hint problems, anything that would break for a user on Python 3.10. Don't rewrite — list issues with file and line.

Fix what's real. Skip what isn't, and know why.

## Step 8 — Docs and release prep

> Update README: install, 10-line quickstart, a section per grader with a one-line example, the LLM judge example, and a "Design choices" section (injected judge, never raises inside graders, JSONL in/out). Add CHANGELOG.md with 0.1.0. Bump version to 0.1.0 in pyproject and `__init__.py`.

Then publish:
1. Create the account on pypi.org yourself and turn on 2FA.
2. On PyPI, add a "pending trusted publisher" for project `tinyevals`, repo `shivshashaang/tinyevals`, workflow `release.yml`.
3. > Add `.github/workflows/release.yml` that builds with `python -m build` and publishes with `pypa/gh-action-pypi-publish` using trusted publishing (`id-token: write`), triggered when a GitHub release is published.
4. Create the GitHub release `v0.1.0`. Check `pip install tinyevals` works in a fresh venv.

## Step 9 — Dogfood it in causal-agent

> In causal-agent, replace the hand-rolled evaluation loop with tinyevals: each synthetic dataset becomes a `Case` (expected = true ATE), use `numeric_close(0.10)` as the grader, and print the table with `print_table`. Keep the existing tests passing.

Now the story is real: you extracted reusable tooling from a project and the project depends on it.

---

## Resume bullet (after step 9, fill in real numbers)

**tinyevals: Python Eval Library** | Python, Pydantic, Pytest, GitHub Actions, PyPI
- Published a typed, pip-installable eval library with exact, numeric, substring and LLM-judge graders; the judge is injected so any model provider works and tests never call an API
- Graders and runner never crash on bad model output or system errors; N tests run in CI across Python 3.10–3.13
- Extracted from causal-agent and adopted back into it, replacing its hand-rolled evaluation loop
