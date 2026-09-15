"""
Tests for Python AST Analyzer.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analyzer.ast_analyzer import analyze_python_file


SAMPLE_CODE = '''
"""Sample module for testing."""
import os
from pathlib import Path

# TODO: Add more features

class MyClass:
    """A sample class."""

    def __init__(self, name: str):
        self.name = name

    def greet(self) -> str:
        return f"Hello, {self.name}!"

    async def async_method(self):
        pass

def helper_function(x, y):
    if x > 0:
        for i in range(y):
            if i % 2 == 0:
                print(i)
    return x + y

def no_docstring_func():
    pass

if __name__ == "__main__":
    obj = MyClass("World")
    print(obj.greet())
'''

SIMPLE_CODE = '''
def add(a, b):
    return a + b
'''

SYNTAX_ERROR_CODE = '''
def broken(
    print("oops"
'''


class TestASTAnalyzer:
    """Test the AST analyzer."""

    def test_basic_analysis(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        assert result.syntax_error is None
        assert result.total_lines > 0

    def test_function_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        func_names = [f.name for f in result.functions]
        assert "helper_function" in func_names
        assert "no_docstring_func" in func_names

    def test_class_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        assert len(result.classes) == 1
        assert result.classes[0].name == "MyClass"
        assert result.classes[0].has_docstring is True

    def test_method_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        cls = result.classes[0]
        method_names = [m.name for m in cls.methods]
        assert "__init__" in method_names
        assert "greet" in method_names
        assert "async_method" in method_names

    def test_async_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        cls = result.classes[0]
        async_methods = [m for m in cls.methods if m.is_async]
        assert len(async_methods) == 1
        assert async_methods[0].name == "async_method"

    def test_import_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        import_modules = [i.module for i in result.imports]
        assert "os" in import_modules
        assert "pathlib" in import_modules

    def test_todo_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        assert len(result.todo_comments) == 1
        assert result.todo_comments[0]["type"] == "TODO"

    def test_main_guard_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        assert result.has_main_guard is True

    def test_line_counting(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        assert result.total_lines > 0
        assert result.code_lines > 0

    def test_simple_code(self):
        result = analyze_python_file("simple.py", SIMPLE_CODE)
        assert len(result.functions) == 1
        assert result.functions[0].name == "add"
        assert result.functions[0].has_return is True

    def test_syntax_error_handling(self):
        result = analyze_python_file("broken.py", SYNTAX_ERROR_CODE)
        assert result.syntax_error is not None

    def test_empty_file(self):
        result = analyze_python_file("empty.py", "")
        assert result.total_lines == 0
        assert len(result.functions) == 0

    def test_complexity_calculation(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        # helper_function has if, for, if — complexity > 1
        helper = [f for f in result.functions if f.name == "helper_function"]
        assert len(helper) == 1
        assert helper[0].complexity > 1

    def test_docstring_detection(self):
        result = analyze_python_file("test.py", SAMPLE_CODE)
        no_doc = [f for f in result.functions if f.name == "no_docstring_func"]
        assert len(no_doc) == 1
        assert no_doc[0].has_docstring is False
