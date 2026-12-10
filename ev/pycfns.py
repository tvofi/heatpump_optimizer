import ast
from pathlib import Path
def _pyc_wiring(_f: ast.AST) -> tuple[bool, list[str]]:
    return (any(isinstance(_c, ast.Call) and "source_swapped" in (
                    getattr(_c.func, "id", ""), getattr(_c.func, "attr", ""))
                for _w in ast.walk(_f) if isinstance(_w, ast.With)
                for _i in _w.items for _c in [_i.context_expr]),
            sorted(ast.unparse(_c.func) for _c in ast.walk(_f)
                   if isinstance(_c, ast.Call)
                   and isinstance(_c.func, ast.Attribute)
                   and _c.func.attr in ("write_text", "write_bytes")))


def _pyc_fns(_src: Path, _name: str, _calls: str) -> list[ast.FunctionDef]:
    return [_n for _n in ast.walk(ast.parse(_src.read_text()))
            if isinstance(_n, ast.FunctionDef) and _n.name == _name
            and any(_calls in (getattr(_c, "id", ""), getattr(_c, "attr", ""))
                    for _c in ast.walk(_n))]


