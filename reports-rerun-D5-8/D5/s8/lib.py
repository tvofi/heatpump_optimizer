"""Shared helpers of seat D5-s8 (round 13): the unit universe and comment-free code. Not a harness on its own.

Anchors are matched on `code_only(path)`, where every comment and docstring is blanked with its
line structure kept, so that a unit is never checked against another comment.
"""
import io, re, sys, tokenize, ast, functools
from pathlib import Path
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools/audit"))
import text_ledger as TL
FILES = [l for l in (Path(__file__).with_name("cells.txt")).read_text().split("\n") if l]


def units(path, text=None):
    """[(unit_id, line, kind, text)] as text_ledger.py enumerates them for D5."""
    return TL.units_of(path, text if text is not None else (ROOT / path).read_text(), "D5")


def _blank(lines, l0, c0, l1, c1):
    for n in range(l0, l1 + 1):
        s = lines[n - 1]
        a, b = (c0 if n == l0 else 0), (c1 if n == l1 else len(s))
        lines[n - 1] = s[:a] + " " * (b - a) + s[b:]


@functools.lru_cache(None)
def code_only(path):
    p = ROOT / path
    text = p.read_text(errors="replace")
    suf = p.suffix
    if suf == ".py":
        lines = text.split("\n")
        try:
            for t in tokenize.generate_tokens(io.StringIO(text).readline):
                if t.type == tokenize.COMMENT:
                    _blank(lines, *t.start, *t.end)
            for n in ast.walk(ast.parse(text)):
                if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body:
                    d = n.body[0]
                    if isinstance(d, ast.Expr) and isinstance(d.value, ast.Constant) and isinstance(d.value.value, str):
                        raw = text.split("\n")
                        c0 = len(raw[d.lineno - 1].encode()[:d.col_offset].decode())
                        c1 = len(raw[d.end_lineno - 1].encode()[:d.end_col_offset].decode())
                        _blank(lines, d.lineno, c0, d.end_lineno, c1)
        except (SyntaxError, tokenize.TokenError):
            pass
        return "\n".join(lines)
    if suf in (".js", ".mjs", ".sh"):
        com = (TL.scan_sh if suf == ".sh" else TL.scan_js)(text)[0]
        lines = text.split("\n")
        for ln, t in com:
            t = t.lstrip("\0")
            parts = t.split("\n")
            for k, part in enumerate(parts):
                if not part:
                    continue
                s = lines[ln - 1 + k]
                i = s.rfind(part) if k == 0 else s.find(part)
                if i >= 0:
                    lines[ln - 1 + k] = s[:i] + " " * len(part) + s[i + len(part):]
        return "\n".join(lines)
    return text
