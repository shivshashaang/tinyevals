"""The adapter is tested against a fake `anthropic` module. No API calls are made."""

import sys
import types
from dataclasses import dataclass, field
from typing import Any

import pytest

from tinyevals import Case, llm_judge
from tinyevals.adapters.anthropic import anthropic_judge


@dataclass
class _Block:
    type: str
    text: str = ""


@dataclass
class _Response:
    content: list[_Block]
    stop_reason: str = "end_turn"


@dataclass
class _FakeMessages:
    response: _Response
    calls: list[dict[str, Any]] = field(default_factory=list)

    def create(self, **kwargs: Any) -> _Response:
        self.calls.append(kwargs)
        return self.response


def _install_fake(monkeypatch: pytest.MonkeyPatch, response: _Response) -> _FakeMessages:
    messages = _FakeMessages(response)

    class FakeClient:
        def __init__(self) -> None:
            self.messages = messages

    fake = types.ModuleType("anthropic")
    fake.Anthropic = FakeClient  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    return messages


def test_sends_prompt_and_returns_text(monkeypatch: pytest.MonkeyPatch) -> None:
    messages = _install_fake(
        monkeypatch,
        _Response(
            [_Block("thinking"), _Block("text", '{"score": 1,'), _Block("text", ' "reason": "ok"}')]
        ),
    )
    judge = anthropic_judge("some-model", max_tokens=123)

    assert judge("hello") == '{"score": 1, "reason": "ok"}'
    assert messages.calls == [
        {
            "model": "some-model",
            "max_tokens": 123,
            "messages": [{"role": "user", "content": "hello"}],
        }
    ]


def test_default_max_tokens(monkeypatch: pytest.MonkeyPatch) -> None:
    messages = _install_fake(monkeypatch, _Response([_Block("text", "x")]))
    anthropic_judge("m")("p")
    assert messages.calls[0]["max_tokens"] == 300


def test_works_inside_llm_judge(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fake(monkeypatch, _Response([_Block("text", '{"score": 0.9, "reason": "good"}')]))
    grade = llm_judge("Is it right?", anthropic_judge("m"))(Case(id="a", input="q"), "answer")
    assert grade.passed and grade.reason == "good"


def test_refusal_becomes_judge_error(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fake(monkeypatch, _Response([], stop_reason="refusal"))
    grade = llm_judge("r", anthropic_judge("m"))(Case(id="a", input="q"), "x")
    assert not grade.passed
    assert grade.reason == "judge error: RuntimeError: m refused to grade"


def test_out_of_tokens_becomes_judge_error(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fake(monkeypatch, _Response([_Block("thinking")], stop_reason="max_tokens"))
    grade = llm_judge("r", anthropic_judge("m", max_tokens=10))(Case(id="a", input="q"), "x")
    assert grade.reason.startswith("judge error: RuntimeError: no text before max_tokens=10")


def test_missing_sdk_gives_helpful_import_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "anthropic", None)  # makes `import anthropic` fail
    with pytest.raises(ImportError, match=r"pip install \"tinyevals\[anthropic\]\""):
        anthropic_judge("m")


def test_core_import_does_not_import_anthropic(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delitem(sys.modules, "anthropic", raising=False)
    for name in [m for m in sys.modules if m.startswith("tinyevals")]:
        monkeypatch.delitem(sys.modules, name)
    import tinyevals
    import tinyevals.adapters.anthropic  # noqa: F401

    assert "anthropic" not in sys.modules
