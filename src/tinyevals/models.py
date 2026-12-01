from typing import Any

from pydantic import BaseModel


class Case(BaseModel):
    """One test case: an input and (optionally) the expected output."""

    id: str
    input: Any
    expected: Any = None


class Grade(BaseModel):
    """What a grader returns for one output."""

    passed: bool
    score: float  # 0.0 to 1.0
    reason: str = ""


class CaseResult(BaseModel):
    """A case, what the system returned, and how it was graded."""

    case: Case
    output: Any = None
    grade: Grade
