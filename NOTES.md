# Build notes

## Step 1 — Runner survives errors

**Built:** `run()` wraps each `system(case.input)` call in `try/except Exception`. A raise becomes a
failed `Grade(score=0, reason="error: <Type>: <message>")` and the loop moves on. `CaseResult` gained
`duration_ms: float`, measured with `time.perf_counter()` around the system call only.

**Design choices:**
- Catch `Exception`, not `BaseException`, so Ctrl-C (`KeyboardInterrupt`) and `SystemExit` still stop
  the run. A test pins this down.
- Also guard the grader call (`reason="grader error: ..."`) — the rule is "the runner never raises
  on bad outputs", and a user-written grader blowing up on a weird output is exactly that case.
- `duration_ms` excludes grading time, so an LLM judge doesn't inflate the system's latency.
- `duration_ms` defaults to `0.0` so `CaseResult`s built by hand (e.g. in user tests) still validate.

**Interview line:** "One bad case shouldn't cost you the other 499, so the runner turns exceptions
into failed grades with the exception type in the reason, but still lets Ctrl-C through."

## Step 2 — Two more graders

**Built:** `numeric_close(tol)` and `contains(substring, case_sensitive=False)`, both grader
factories, exported from `tinyevals`. Also exported the `Grader` type alias so users can annotate
their own graders.

**Design choices:**
- Factories: the grader signature is fixed at `(case, output) -> Grade`, so configuration (`tol`,
  `substring`) has to be captured in a closure. The factory validates config once, up front:
  `numeric_close(-1)` raises `ValueError` at setup — that's a programmer error, not a bad output.
- `numeric_close` rejects `bool` (True == 1 is never what you mean) and strings (no silent
  coercion of `"3.0"`); both become failed grades. NaN/inf fail naturally.
- A test exposed float noise: `abs(1.1 - 1.0) > 0.1`. The boundary now also accepts
  `math.isclose(diff, tol)`, so the documented "inclusive" boundary actually holds.
- `contains` uses `casefold()` rather than `lower()` so `"STRASSE"` matches `"straße"`.
- Reasons are ASCII (`+/-`, not `±`) so they print cleanly on Windows consoles.

**Interview line:** "The runner only knows `(case, output) -> Grade`; a factory like
`numeric_close(0.1)` is how you bake a parameter into that fixed shape — it's a closure."

## Step 3 — Summary report

**Built:** `report.py` with `Summary` (Pydantic: total, passed, pass_rate, mean_score, failures),
`summarize(results)`, and `print_table(results)` (id, PASS/FAIL, score, ms, reason, then a summary
line like `3/4 passed (75%), mean score 0.81`). Standard library only.

**Design choices:**
- Empty input returns `pass_rate=0.0`, `mean_score=0.0` rather than dividing by zero or returning
  `None` — keeps the type a plain `float`.
- `print_table` calls `summarize` for its footer so the two can never disagree.
- Reasons are collapsed to one line before truncating to 60 chars (an LLM judge's multi-line reason
  would otherwise break the table); truncation ends in `...` and the result is exactly 60 chars.
- The id column sizes itself to the longest id.

**Interview line:** "`summarize` is data, `print_table` is presentation — you can assert on
`Summary` in CI and only use the table for humans."
