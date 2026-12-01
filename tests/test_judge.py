from typing import Any

import pytest

from tinyevals import Case, Grade, llm_judge, run
from tinyevals.judge import build_prompt

CASE = Case(id="q1", input="What is the capital of France?", expected="Paris")


def fake_judge(reply: Any) -> Any:
    """A judge that ignores the prompt and returns a canned reply."""

    def judge(prompt: str) -> Any:
        return reply

    return judge


def grade_with(reply: Any, threshold: float = 0.7) -> Grade:
    return llm_judge("Is it correct?", fake_judge(reply), threshold)(CASE, "Paris.")


def test_valid_json_passes() -> None:
    grade = grade_with('{"score": 0.9, "reason": "Correct city."}')
    assert grade == Grade(passed=True, score=0.9, reason="Correct city.")


def test_valid_json_below_threshold_fails() -> None:
    grade = grade_with('{"score": 0.4, "reason": "Vague."}')
    assert not grade.passed
    assert grade.score == 0.4
    assert grade.reason == "Vague."


def test_threshold_is_inclusive() -> None:
    assert grade_with('{"score": 0.7, "reason": ""}').passed


@pytest.mark.parametrize("score", [0, 1, 0.0, 1.0])
def test_score_bounds_are_valid(score: float) -> None:
    assert grade_with(f'{{"score": {score}, "reason": "x"}}').score == score


def test_missing_reason_is_ok() -> None:
    assert grade_with('{"score": 1}').passed


def test_json_in_fences() -> None:
    reply = '```json\n{"score": 0.8, "reason": "Fine."}\n```'
    assert grade_with(reply) == Grade(passed=True, score=0.8, reason="Fine.")


def test_json_in_bare_fences_with_whitespace() -> None:
    assert grade_with('  ```\n{"score": 1, "reason": "ok"}\n```\n').passed


def test_json_with_surrounding_chatter() -> None:
    assert grade_with('Here is my grade: {"score": 0.9, "reason": "ok"} Hope that helps!').passed


@pytest.mark.parametrize(
    "reply",
    [
        "not json at all",
        '{"score": 0.9, "reason": ',
        "",
        "```json\n```",
        "{score: 1}",
        "} backwards {",
    ],
)
def test_malformed_json_fails_cleanly(reply: str) -> None:
    grade = grade_with(reply)
    assert not grade.passed
    assert grade.score == 0.0
    assert grade.reason.startswith("judge error: ")


@pytest.mark.parametrize("score", ["1.4", "-0.1", "NaN", "Infinity", "true", '"high"', "null"])
def test_bad_score_fails_cleanly(score: str) -> None:
    grade = grade_with(f'{{"score": {score}, "reason": "x"}}')
    assert not grade.passed
    assert grade.score == 0.0
    assert grade.reason.startswith("judge error: bad reply (score:")


def test_score_1_4_reason_mentions_bound() -> None:
    assert "less than or equal to 1" in grade_with('{"score": 1.4, "reason": "great"}').reason


def test_missing_score_fails_cleanly() -> None:
    assert grade_with('{"reason": "no score"}').reason.startswith("judge error: bad reply")


def test_non_object_json_fails_cleanly() -> None:
    grade = grade_with("[0.9]")
    assert grade.reason.startswith("judge error: expected a JSON object, got list")


def test_judge_returns_non_string() -> None:
    grade = grade_with({"score": 1})
    assert grade.reason == "judge error: judge returned dict, not str"


def test_judge_raises() -> None:
    def broken(prompt: str) -> str:
        raise TimeoutError("API timed out")

    grade = llm_judge("r", broken)(CASE, "x")
    assert not grade.passed
    assert grade.reason == "judge error: TimeoutError: API timed out"


def test_long_bad_reply_is_truncated_in_reason() -> None:
    assert len(grade_with("x" * 5000).reason) < 400


@pytest.mark.parametrize("threshold", [-0.1, 1.5, True])
def test_bad_threshold_rejected(threshold: Any) -> None:
    with pytest.raises(ValueError, match="pass_threshold"):
        llm_judge("r", fake_judge("{}"), threshold)


def test_prompt_contains_rubric_input_expected_output() -> None:
    seen: list[str] = []

    def recording_judge(prompt: str) -> str:
        seen.append(prompt)
        return '{"score": 1, "reason": "ok"}'

    llm_judge("Must name the city.", recording_judge)(CASE, "Paris.")
    [prompt] = seen
    assert "Must name the city." in prompt
    assert "What is the capital of France?" in prompt
    assert "<expected>\nParis\n</expected>" in prompt
    assert "<output>\nParis.\n</output>" in prompt
    assert prompt == build_prompt("Must name the city.", CASE, "Paris.")


def test_prompt_omits_expected_when_none() -> None:
    prompt = build_prompt("r", Case(id="a", input="hi"), "hello")
    assert "<expected>" not in prompt


def test_prompt_renders_non_string_values_as_json() -> None:
    prompt = build_prompt("r", Case(id="a", input={"q": "é"}), [1, 2])
    assert '{"q": "é"}' in prompt
    assert "[1, 2]" in prompt


def test_prompt_with_braces_in_values() -> None:
    # str.format must not choke on braces inside the rubric or output
    prompt = build_prompt("score {0} {x}", Case(id="a", input="{}"), "{oops}")
    assert "score {0} {x}" in prompt and "{oops}" in prompt


def test_llm_judge_in_run() -> None:
    def judge(prompt: str) -> str:
        score = 1 if "<output>\nParis\n</output>" in prompt else 0
        return f'{{"score": {score}, "reason": "r"}}'

    cases = [Case(id="a", input="Paris"), Case(id="b", input="Rome")]
    results = run(lambda x: x, cases, llm_judge("Is it Paris?", judge))
    assert [r.grade.passed for r in results] == [True, False]
