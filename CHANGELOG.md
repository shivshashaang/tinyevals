# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-11-30

First public release.

### Added

- `Case`, `Grade`, `CaseResult` Pydantic models. `Case` rejects unknown fields, and
  `Grade.score` must be between 0 and 1.
- `run(system, cases, grader)`. When the system or grader raises, the case gets a failed `Grade`
  (`error: <Type>: <message>`) and the run continues. Each result records `duration_ms`.
- Graders: `exact_match`, `numeric_close(tol)` (ints, floats, numpy scalars; float-tolerant
  boundary), `contains(substring, case_sensitive=False)`.
- `llm_judge(rubric, judge, pass_threshold=0.7)` with an injected `str -> str` judge. It parses
  `{"score", "reason"}` JSON (code fences tolerated) and turns judge failures into
  `judge error: ...` grades.
- `tinyevals.adapters.anthropic.anthropic_judge(model, max_tokens=300)` behind the optional
  `anthropic` extra, imported lazily.
- `summarize(results) -> Summary` and `print_table(results)`.
- `load_cases(path)` and `save_results(results, path)` for JSONL, with line-numbered errors for
  malformed lines, missing fields and duplicate ids.
- `py.typed` marker. CI runs on Python 3.10–3.13.

[0.1.0]: https://github.com/shivshashaang/tinyevals/releases/tag/v0.1.0
