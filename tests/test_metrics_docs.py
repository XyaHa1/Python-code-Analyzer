from backend.core.metrics import analyze_docstrings


def test_docs_all_documented():
    code = '''
def f():
    """Doc."""
    return 1

def g():
    """Doc2."""
    return 2
'''
    result = analyze_docstrings(code)
    assert result["funcs"] == 2
    assert result["docs"] == 2
    assert result["score"] == 10


def test_docs_partial_documentation():
    code = '''
def f():
    """Doc."""
    return 1

def g():
    return 2
'''
    result = analyze_docstrings(code)
    assert result["funcs"] == 2
    assert result["docs"] == 1
    assert 0 < result["score"] < 10


def test_docs_no_docstrings():
    code = """
def f():
    return 1

def g():
    return 2
"""
    result = analyze_docstrings(code)
    assert result["funcs"] == 2
    assert result["docs"] == 0
    assert result["score"] == 0


def test_docs_async_functions():
    code = '''
async def f():
    """Async doc."""
    return 1

async def g():
    return 2
'''
    result = analyze_docstrings(code)
    assert result["funcs"] == 2
    assert result["docs"] == 1


def test_docs_nested_functions_not_counted():
    code = '''
def outer():
    """Doc."""
    def inner():
        """Inner doc."""
        return 1
    return inner()
'''
    result = analyze_docstrings(code)
    # зависит от твоей логики, обычно inner тоже считается
    assert result["funcs"] >= 1


def test_docs_no_functions():
    code = "x = 1\n"
    result = analyze_docstrings(code)
    assert result["funcs"] == 0
    assert result["docs"] == 0
    # тут выбери соглашение: 0 или 10; ниже — вариант с 10
    # assert result["score"] == 10


def test_docs_class_methods():
    code = '''
class A:
    def m1(self):
        """M1."""
        return 1

    def m2(self):
        return 2
'''
    result = analyze_docstrings(code)
    assert result["funcs"] == 2
    assert result["docs"] == 1


def test_docs_function_with_multiline_doc():
    code = '''
def f():
    """
    Multi
    line
    doc.
    """
    return 1
'''
    result = analyze_docstrings(code)
    assert result["docs"] == 1
    assert result["score"] == 10


def test_docs_property_and_staticmethod():
    code = '''
class A:
    @property
    def x(self):
        """Prop."""
        return 1

    @staticmethod
    def s():
        return 2
'''
    result = analyze_docstrings(code)
    assert result["funcs"] >= 1


def test_docs_syntax_error_zero_score():
    code = "def f(:\n    pass\n"
    result = analyze_docstrings(code)
    assert result["score"] == 0
