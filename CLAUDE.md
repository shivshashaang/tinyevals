# tinyevals — notes for Claude Code

Small, typed Python eval library. Follow PLAN.md one step at a time; do only the step asked.

Rules
- Keep the public API small. Export new public names from `src/tinyevals/__init__.py`.
- Core depends only on pydantic. Provider SDKs go in optional extras, imported lazily.
- Graders and the runner never raise on bad outputs; they return a failed Grade with a reason.
- Every change ships with tests. Tests never call real LLM APIs; use fake judge functions.
- Before finishing: `pytest -q && ruff check . && mypy src` must all pass.
- Python 3.10+ syntax only.
- Explain the diff in plain words when done; the owner reads every line before committing.
