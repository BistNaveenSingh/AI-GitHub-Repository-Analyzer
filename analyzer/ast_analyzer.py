"""
Python AST Analyzer — Extracts code structure from Python source files.
"""
import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class FunctionInfo:
    """Information about a function or method."""
    name: str
    lineno: int
    end_lineno: Optional[int]
    args: list[str]
    decorators: list[str]
    is_async: bool
    is_method: bool
    has_return: bool
    has_docstring: bool
    num_lines: int
    complexity: int = 1  # Base complexity


@dataclass
class ClassInfo:
    """Information about a class."""
    name: str
    lineno: int
    end_lineno: Optional[int]
    bases: list[str]
    methods: list[FunctionInfo]
    decorators: list[str]
    has_docstring: bool
    num_lines: int


@dataclass
class ImportInfo:
    """Information about an import statement."""
    module: str
    names: list[str]
    is_from_import: bool
    lineno: int


@dataclass
class FileAnalysis:
    """Complete analysis of a single Python file."""
    file_path: str
    total_lines: int
    code_lines: int
    comment_lines: int
    blank_lines: int
    functions: list[FunctionInfo] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    imports: list[ImportInfo] = field(default_factory=list)
    todo_comments: list[dict] = field(default_factory=list)
    try_except_blocks: int = 0
    broad_exceptions: int = 0
    nested_depth_max: int = 0
    has_main_guard: bool = False
    syntax_error: Optional[str] = None


class ASTAnalyzer(ast.NodeVisitor):
    """Analyzes Python source code using the AST module."""

    def __init__(self, source: str, file_path: str = ""):
        self.source = source
        self.file_path = file_path
        self.lines = source.splitlines()
        self.functions: list[FunctionInfo] = []
        self.classes: list[ClassInfo] = []
        self.imports: list[ImportInfo] = []
        self.try_except_blocks = 0
        self.broad_exceptions = 0
        self._current_class: Optional[str] = None
        self._depth = 0
        self._max_depth = 0

    def analyze(self) -> FileAnalysis:
        """Run full analysis on the source code."""
        line_stats = self._count_lines()
        todo_comments = self._find_todo_comments()
        has_main = self._has_main_guard()

        try:
            tree = ast.parse(self.source)
            self.visit(tree)
        except SyntaxError as e:
            return FileAnalysis(
                file_path=self.file_path,
                total_lines=line_stats["total"],
                code_lines=line_stats["code"],
                comment_lines=line_stats["comments"],
                blank_lines=line_stats["blank"],
                todo_comments=todo_comments,
                has_main_guard=has_main,
                syntax_error=str(e),
            )

        return FileAnalysis(
            file_path=self.file_path,
            total_lines=line_stats["total"],
            code_lines=line_stats["code"],
            comment_lines=line_stats["comments"],
            blank_lines=line_stats["blank"],
            functions=self.functions,
            classes=self.classes,
            imports=self.imports,
            todo_comments=todo_comments,
            try_except_blocks=self.try_except_blocks,
            broad_exceptions=self.broad_exceptions,
            nested_depth_max=self._max_depth,
            has_main_guard=has_main,
        )

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._process_function(node, is_async=False)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._process_function(node, is_async=True)
        self.generic_visit(node)

    def _process_function(self, node, is_async: bool) -> None:
        """Extract function information from an AST node."""
        decorators = [self._get_decorator_name(d) for d in node.decorator_list]
        args = [arg.arg for arg in node.args.args if arg.arg != "self"]
        has_return = any(isinstance(n, ast.Return) and n.value is not None
                        for n in ast.walk(node))
        has_docstring = (
            isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
            if node.body else False
        )
        num_lines = (node.end_lineno or node.lineno) - node.lineno + 1
        complexity = self._calculate_complexity(node)

        func_info = FunctionInfo(
            name=node.name,
            lineno=node.lineno,
            end_lineno=node.end_lineno,
            args=args,
            decorators=decorators,
            is_async=is_async,
            is_method=self._current_class is not None,
            has_return=has_return,
            has_docstring=has_docstring,
            num_lines=num_lines,
            complexity=complexity,
        )

        if self._current_class is not None:
            # Add as method to current class
            for cls in reversed(self.classes):
                if cls.name == self._current_class:
                    cls.methods.append(func_info)
                    break
        else:
            self.functions.append(func_info)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Extract class information."""
        decorators = [self._get_decorator_name(d) for d in node.decorator_list]
        bases = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                bases.append(base.id)
            elif isinstance(base, ast.Attribute):
                bases.append(f"{self._get_attribute_name(base)}")

        has_docstring = (
            isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
            if node.body else False
        )
        num_lines = (node.end_lineno or node.lineno) - node.lineno + 1

        cls_info = ClassInfo(
            name=node.name,
            lineno=node.lineno,
            end_lineno=node.end_lineno,
            bases=bases,
            methods=[],
            decorators=decorators,
            has_docstring=has_docstring,
            num_lines=num_lines,
        )
        self.classes.append(cls_info)

        old_class = self._current_class
        self._current_class = node.name
        self.generic_visit(node)
        self._current_class = old_class

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.append(ImportInfo(
                module=alias.name,
                names=[alias.asname or alias.name],
                is_from_import=False,
                lineno=node.lineno,
            ))

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module = node.module or ""
        names = [alias.name for alias in node.names]
        self.imports.append(ImportInfo(
            module=module,
            names=names,
            is_from_import=True,
            lineno=node.lineno,
        ))

    def visit_Try(self, node: ast.Try) -> None:
        self.try_except_blocks += 1
        for handler in node.handlers:
            if handler.type is None:
                self.broad_exceptions += 1
            elif isinstance(handler.type, ast.Name) and handler.type.id == "Exception":
                self.broad_exceptions += 1
        self.generic_visit(node)

    def _calculate_complexity(self, node: ast.AST) -> int:
        """Calculate cyclomatic complexity for a function node."""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For,
                                  ast.ExceptHandler, ast.With,
                                  ast.Assert, ast.comprehension)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        return complexity

    def _get_decorator_name(self, node) -> str:
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return self._get_attribute_name(node)
        elif isinstance(node, ast.Call):
            return self._get_decorator_name(node.func)
        return "unknown"

    def _get_attribute_name(self, node: ast.Attribute) -> str:
        parts = []
        current = node
        while isinstance(current, ast.Attribute):
            parts.append(current.attr)
            current = current.value
        if isinstance(current, ast.Name):
            parts.append(current.id)
        return ".".join(reversed(parts))

    def _count_lines(self) -> dict:
        total = len(self.lines)
        blank = sum(1 for line in self.lines if not line.strip())
        comments = sum(1 for line in self.lines if line.strip().startswith("#"))
        code = total - blank - comments
        return {"total": total, "code": code, "blank": blank, "comments": comments}

    def _find_todo_comments(self) -> list[dict]:
        todos = []
        pattern = re.compile(r"#\s*(TODO|FIXME|HACK|XXX|BUG)\b[:\s]*(.*)", re.IGNORECASE)
        for i, line in enumerate(self.lines, 1):
            match = pattern.search(line)
            if match:
                todos.append({
                    "type": match.group(1).upper(),
                    "message": match.group(2).strip(),
                    "line": i,
                })
        return todos

    def _has_main_guard(self) -> bool:
        return 'if __name__' in self.source and '__main__' in self.source


def analyze_python_file(file_path: str, source: Optional[str] = None) -> FileAnalysis:
    """Analyze a single Python file and return structured results."""
    if source is None:
        path = Path(file_path)
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
        except (OSError, UnicodeDecodeError) as e:
            return FileAnalysis(
                file_path=file_path,
                total_lines=0,
                code_lines=0,
                comment_lines=0,
                blank_lines=0,
                syntax_error=str(e),
            )

    analyzer = ASTAnalyzer(source, file_path)
    return analyzer.analyze()
