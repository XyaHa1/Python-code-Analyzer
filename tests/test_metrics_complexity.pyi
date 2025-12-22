from backend.core.metrics import analyze_complexity


def test_complexity_single_return():
    code = "def f(x):\n    return x\n"
    result = analyze_complexity(code)
    assert result["max_cc"] == 1
    assert result["score"] == 10


def test_complexity_if_else():
    code = """
def f(x):
    if x > 0:
        return 1
    else:
        return -1
"""
    result = analyze_complexity(code)
    assert result["max_cc"] > 1


def test_complexity_nested_ifs():
    code = """
def f(x):
    if x > 0:
        if x < 10:
            return 1
    return 0
"""
    result = analyze_complexity(code)
    assert result["max_cc"] >= 3


def test_complexity_loops_and_if():
    code = """
def f(xs):
    total = 0
    for x in xs:
        if x % 2 == 0:
            total += x
    return total
"""
    result = analyze_complexity(code)
    assert result["max_cc"] >= 3


def test_complexity_bool_operations():
    code = """
def f(x, y, z):
    if x and y or z:
        return 1
    return 0
"""
    result = analyze_complexity(code)
    assert result["max_cc"] > 1


def test_complexity_try_except():
    code = """
def f(x):
    try:
        return 10 / x
    except ZeroDivisionError:
        return 0
"""
    result = analyze_complexity(code)
    assert result["max_cc"] > 1


def test_complexity_multiple_functions_max_used():
    code = """
def a(x):
    if x:
        return 1
    return 0

def b(x):
    if x > 0:
        if x < 10:
            if x % 2 == 0:
                return 1
    return 0
"""
    result = analyze_complexity(code)
    assert result["max_cc"] >= 4


def test_complexity_no_functions():
    code = "x = 1\nif x: x += 1\n"
    result = analyze_complexity(code)
    assert result["max_cc"] == 1
    assert result["score"] == 10


def test_complexity_high_value_penalized():
    # искусственно сложная функция
    branches = "\n".join("    if x == %d: x += 1" % i for i in range(30))
    code = "def f(x):\n" + branches + "\n    return x\n"
    result = analyze_complexity(code)
    assert result["max_cc"] > 10
    assert result["score"] < 10


def test_complexity_syntax_error_zero_score():
    code = "def f(:\n    pass\n"
    result = analyze_complexity(code)
    assert result["score"] == 0
    assert "weight" in result
