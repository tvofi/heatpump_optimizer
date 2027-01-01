"""Loads named builders out of tests/features.py by AST (that script runs every check at import). No measurement of its own."""
import ast
def borrow(ns, *names):
    src = open("tests/features.py", encoding="utf-8").read(); want = set(names)
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name in want and n.col_offset == 0:
            exec(compile(ast.get_source_segment(src, n), "features.py:" + n.name, "exec"), ns); want.discard(n.name)
    assert not want, want
