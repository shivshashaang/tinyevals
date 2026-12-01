from tinyevals import Case, exact_match, run


def test_exact_match_pass_and_fail() -> None:
    cases = [Case(id="a", input=2, expected=4), Case(id="b", input=3, expected=10)]
    results = run(lambda x: x * 2, cases, exact_match)

    assert [r.grade.passed for r in results] == [True, False]
    assert results[1].grade.score == 0.0
    assert "expected 10" in results[1].grade.reason


def test_version_and_py_typed() -> None:
    from importlib.metadata import version
    from importlib.resources import files

    import tinyevals

    assert version("tinyevals") == tinyevals.__version__
    assert files("tinyevals").joinpath("py.typed").is_file()
