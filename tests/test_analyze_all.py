from backend.core.metrics import analyze_all


def test_all_empty_code():
    result = analyze_all("", ".")
    assert "final_score" in result
    assert result["total_metrics"] == 6
    assert len(result["metrics"]) == 6


def test_all_good_simple_function():
    code = '''
def f(x):
    """Increment x."""
    return x + 1
'''
    result = analyze_all(code, ".")
    assert 0 <= result["final_score"] <= 10


def test_all_bad_style_and_no_docs():
    code = "def f(x):\nreturn 1\n"
    result = analyze_all(code, ".")
    assert result["final_score"] <= 7


def test_all_multiple_functions():
    code = '''
def f(x):
    """Doc."""
    if x > 0:
        return 1
    return 0

def g(y):
    return y * 2
'''
    result = analyze_all(code, ".")
    assert len(result["metrics"]) == 6


def test_all_weights_sum_to_ten():
    code = "def f(x):\n    return x\n"
    result = analyze_all(code, ".")
    total_weight = sum(m["weight"] for m in result["metrics"])
    assert total_weight == 10.0


def test_all_scores_bounded():
    code = "def f(x):\n    return x\n"
    result = analyze_all(code, ".")
    for m in result["metrics"]:
        assert 0 <= m["score"] <= 10


def test_all_handles_syntax_error():
    code = "def f(:\n    pass\n"
    result = analyze_all(code, ".")
    assert 0 <= result["final_score"] <= 10


def test_all_large_code_snippet():
    body = "\n".join(f"    if x == {i}: x += 1" for i in range(50))
    code = "def f(x):\n" + body + "\n    return x\n"
    result = analyze_all(code, ".")
    assert "final_score" in result


def test_all_no_functions_but_code():
    code = "x = 1\nx += 2\n"
    result = analyze_all(code, ".")
    assert result["total_metrics"] == 6


def test_all_idempotent_on_same_input():
    code = "def f(x):\n    return x + 1\n"
    r1 = analyze_all(code, ".")
    r2 = analyze_all(code, ".")
    assert r1["final_score"] == r2["final_score"]
