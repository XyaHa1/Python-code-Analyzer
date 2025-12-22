from backend.core.metrics import analyze_pep8


def test_pep8_empty_code():
    result = analyze_pep8("")
    assert result["issues"] == 0
    assert result["score"] == 10


def test_pep8_clean_function():
    code = "def f(x: int) -> int:\n    return x + 1\n"
    result = analyze_pep8(code)
    assert result["issues"] == 0
    assert result["score"] == 10


def test_pep8_missing_indent():
    code = "def f(x):\nreturn x\n"
    result = analyze_pep8(code)
    assert result["issues"] >= 1
    assert result["score"] < 10


def test_pep8_long_line_and_spaces():
    code = "a=1; b=2; c=3; d=4; e=5; f=6; g=7; h=8; i=9; j=10\n"
    result = analyze_pep8(code)
    assert result["issues"] >= 1


def test_pep8_multiple_issues_not_negative():
    code = ("a=1\n" * 50)
    result = analyze_pep8(code)
    assert 0 <= result["score"] <= 10


def test_pep8_weight_constant():
    code = "a = 1\n"
    result = analyze_pep8(code)
    assert result["weight"] == 3.0


def test_pep8_different_indentation_styles():
    code = "def f():\n\treturn 1\n"
    result = analyze_pep8(code)
    assert "score" in result


def test_pep8_shebang_and_encoding():
    code = "#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n\nx = 1\n"
    result = analyze_pep8(code)
    assert "score" in result


def test_pep8_comment_only():
    code = "# just comment\n"
    result = analyze_pep8(code)
    assert result["issues"] == 0
    assert result["score"] == 10


def test_pep8_many_blank_lines():
    code = "def f():\n    pass\n\n\n\n"
    result = analyze_pep8(code)
    assert "issues" in result
