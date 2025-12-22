from backend.core.metrics import analyze_duplicates


def test_duplicates_none():
    code = "a = 1\nb = 2\nc = 3\n"
    result = analyze_duplicates(code)
    assert result["count"] == 0
    assert result["score"] == 10


def test_duplicates_single_block():
    code = "x = 1\nx = 1\nx = 1\n"
    result = analyze_duplicates(code)
    assert result["count"] == 1
    assert result["score"] == 8


def test_duplicates_two_blocks():
    code = "\n".join(
        [
            "x = 1",
            "x = 1",
            "x = 1",
            "y = 2",
            "y = 2",
            "y = 2",
        ]
    )
    result = analyze_duplicates(code)
    assert result["count"] == 2


def test_duplicates_mixed_lines():
    code = "\n".join(
        [
            "x = 1",
            "x = 1",
            "y = 2",
            "x = 1",
            "x = 1",
            "x = 1",
        ]
    )
    result = analyze_duplicates(code)
    assert result["count"] == 1


def test_duplicates_four_equal_lines_behavior():
    code = "\n".join(["x = 1"] * 4)
    result = analyze_duplicates(code)
    assert result["count"] in (1, 2)


def test_duplicates_ignores_empty_lines():
    code = "\n".join(
        [
            "x = 1",
            "",
            "x = 1",
            "",
            "x = 1",
        ]
    )
    result = analyze_duplicates(code)
    assert result["count"] == 1


def test_duplicates_whitespace_trimmed():
    code = "x = 1\n  x = 1\n\tx = 1\n"
    result = analyze_duplicates(code)
    assert result["count"] == 1


def test_duplicates_many_blocks_not_negative():
    code = "x = 1\nx = 1\nx = 1\n" * 10
    result = analyze_duplicates(code)
    assert result["count"] >= 10
    assert result["score"] >= 0


def test_duplicates_only_comments():
    code = "# a\n# a\n# a\n"
    result = analyze_duplicates(code)
    assert result["count"] == 1


def test_duplicates_single_line():
    result = analyze_duplicates("x = 1\n")
    assert result["count"] == 0
