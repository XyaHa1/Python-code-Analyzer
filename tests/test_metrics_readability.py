from backend.core.metrics import analyze_readability


def test_readability_perfect():
    code = "a = 1\nb = 2\n"
    result = analyze_readability(code)
    assert result["long_lines"] == 0
    assert result["todos"] == 0
    assert result["score"] == 10


def test_readability_single_todo():
    code = "# TODO: refactor\n"
    result = analyze_readability(code)
    assert result["todos"] == 1
    assert result["score"] < 10


def test_readability_multiple_todos():
    code = "# TODO one\n# FIXME two\n"
    result = analyze_readability(code)
    assert result["todos"] == 2
    assert result["score"] < 10


def test_readability_one_long_line():
    long_line = "x = '" + ("a" * 100) + "'\n"
    result = analyze_readability(long_line)
    assert result["long_lines"] == 1
    assert result["score"] < 10


def test_readability_many_long_lines_not_negative():
    long_line = "x = '" + ("a" * 200) + "'\n"
    code = long_line * 20
    result = analyze_readability(code)
    assert result["long_lines"] == 20
    assert result["score"] >= 0


def test_readability_long_and_todo_combined():
    long_line = "x = '" + ("a" * 100) + "'  # TODO something\n"
    result = analyze_readability(long_line)
    assert result["long_lines"] == 1
    assert result["todos"] == 1


def test_readability_case_insensitive_todo():
    code = "# todo lower\n# fixme upper\n"
    result = analyze_readability(code)
    assert result["todos"] == 2


def test_readability_empty_code():
    result = analyze_readability("")
    assert result["long_lines"] == 0
    assert result["todos"] == 0
    assert result["score"] == 10


def test_readability_mixed_short_and_long():
    short = "x = 1\n" * 5
    long = "y = '" + ("b" * 120) + "'\n"
    code = short + long
    result = analyze_readability(code)
    assert result["long_lines"] == 1


def test_readability_weight_constant():
    code = "x = 1\n"
    result = analyze_readability(code)
    assert result["weight"] == 0.5
