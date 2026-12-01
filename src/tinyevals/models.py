from typing import Any

from pydantic import BaseModel, ConfigDict


class Case(BaseModel):
    """One test case: an input and (optionally) the expected output.

    Unknown fields are rejected, so a typo like `expect=` fails loudly instead of
    silently leaving `expected` as None.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    input: Any
    expected: Any = None


class Grade(BaseModel):
    """What a grader returns for one output."""

    passed: bool
    score: float  # 0.0 to 1.0
    reason: str = ""


class CaseResult(BaseModel):
    """A case, what the system returned, how it was graded, and how long it took."""

    case: Case
    output: Any = None
    grade: Grade
    duration_ms: float = 0.0
