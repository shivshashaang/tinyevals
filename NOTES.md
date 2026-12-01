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
