import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from tinyevals import Case, CaseResult, exact_match, load_cases, run, save_results


def _write(path: Path, *lines: str) -> Path:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_load_cases(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "cases.jsonl",
        '{"id": "a", "input": "2+2", "expected": "4"}',
        "",
        '{"id": "b", "input": {"q": [1, 2]}}',
    )
    cases = load_cases(path)
    assert cases == [
        Case(id="a", input="2+2", expected="4"),
        Case(id="b", input={"q": [1, 2]}),
    ]


def test_load_cases_accepts_str_path_and_unicode(tmp_path: Path) -> None:
    path = _write(tmp_path / "cases.jsonl", '{"id": "é", "input": "straße"}')
    assert load_cases(str(path)) == [Case(id="é", input="straße")]


def test_load_cases_empty_file(tmp_path: Path) -> None:
    path = tmp_path / "empty.jsonl"
    path.write_text("", encoding="utf-8")
    assert load_cases(path) == []


def test_load_cases_null_input_is_allowed(tmp_path: Path) -> None:
    path = _write(tmp_path / "c.jsonl", '{"id": "a", "input": null}')
    assert load_cases(path) == [Case(id="a", input=None)]


@pytest.mark.parametrize(
    ("bad_line", "message"),
    [
        ("{not json", "line 2|:2: invalid JSON"),
        ('{"input": 1}', ":2: missing required field(s): id"),
        ('{"id": "x"}', ":2: missing required field(s): input"),
        ("{}", ":2: missing required field(s): id, input"),
        ("[1, 2]", ":2: expected a JSON object, got list"),
        ('"just a string"', ":2: expected a JSON object, got str"),
        ('{"id": 7, "input": 1}', ":2: invalid case: id:"),
        ('{"id": "x", "input": 1, "expect": 2}', ":2: invalid case: expect:"),
    ],
)
def test_load_cases_malformed_line(tmp_path: Path, bad_line: str, message: str) -> None:
    path = _write(tmp_path / "bad.jsonl", '{"id": "ok", "input": 1}', bad_line)
    with pytest.raises(ValueError) as excinfo:
        load_cases(path)
    assert any(part in str(excinfo.value) for part in message.split("|"))
    assert ":2:" in str(excinfo.value)


def test_load_cases_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_cases(tmp_path / "nope.jsonl")


def test_round_trip(tmp_path: Path) -> None:
    cases = [
        Case(id="a", input=2, expected=4),
        Case(id="b", input=3, expected=7),
        Case(id="c", input="x", expected=None),
    ]
    cases_path = tmp_path / "cases.jsonl"
    cases_path.write_text("".join(c.model_dump_json() + "\n" for c in cases), encoding="utf-8")
    loaded = load_cases(cases_path)
    assert loaded == cases

    results = run(lambda x: x * 2, loaded, exact_match)
    out = tmp_path / "results.jsonl"
    save_results(results, out)

    lines = out.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    reloaded = [CaseResult.model_validate_json(line) for line in lines]
    assert reloaded == results


def test_save_results_unserializable_output_uses_repr(tmp_path: Path) -> None:
    class Thing:
        def __repr__(self) -> str:
            return "Thing()"

    results = run(lambda x: Thing(), [Case(id="a", input=1)], exact_match)
    out = tmp_path / "r.jsonl"
    save_results(results, out)
    assert json.loads(out.read_text(encoding="utf-8"))["output"] == "Thing()"


def test_save_results_empty(tmp_path: Path) -> None:
    out = tmp_path / "r.jsonl"
    save_results([], out)
    assert out.read_text(encoding="utf-8") == ""


def test_case_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        Case(id="a", input=1, expect=2)  # type: ignore[call-arg]


def test_load_cases_utf8_bom(tmp_path: Path) -> None:
    path = tmp_path / "bom.jsonl"
    path.write_bytes(b'\xef\xbb\xbf{"id": "a", "input": 1}\n')
    assert load_cases(path) == [Case(id="a", input=1)]


def test_load_cases_duplicate_id(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "dup.jsonl",
        '{"id": "a", "input": 1}',
        '{"id": "b", "input": 2}',
        '{"id": "a", "input": 3}',
    )
    with pytest.raises(ValueError, match=r":3: duplicate id 'a' \(first on line 1\)"):
        load_cases(path)


def test_save_results_accepts_generator(tmp_path: Path) -> None:
    results = run(lambda x: x, [Case(id="a", input=1)], exact_match)
    out = tmp_path / "r.jsonl"
    save_results((r for r in results), out)
    assert len(out.read_text(encoding="utf-8").splitlines()) == 1
