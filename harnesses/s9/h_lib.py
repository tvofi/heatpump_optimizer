# Shared helpers. Usage of the h_c*.py harnesses: PYTHONPATH=tests/hastub python3 h_cNN.py <tree-root>
import sys, os, re, ast, io, json, tokenize, subprocess, importlib, tempfile
from pathlib import Path
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
os.chdir(ROOT)
sys.path[:0] = [str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components"), str(ROOT)]
E = "tests/entities.py"; P = "custom_components/heatpump_optimizer/"
_c = {}
def T(p):
    if p not in _c: _c[p] = (ROOT / p).read_text()
    return _c[p]
def tree(p): return ast.parse(T(p))
def find(p, rx, flags=0):
    return [(i, l.strip()) for i, l in enumerate(T(p).split("\n"), 1) if re.search(rx, l, flags)]
def code(p, rx):
    """matches of rx on non-comment text of each line"""
    cm = {}
    for t in tokenize.generate_tokens(io.StringIO(T(p)).readline):
        if t.type == tokenize.COMMENT: cm[t.start[0]] = t.start[1]
    return [(i, l.strip()) for i, l in enumerate(T(p).split("\n"), 1) if re.search(rx, l[:cm.get(i, len(l))])]
def assign(p, name):
    for n in ast.walk(tree(p)):
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            tg = n.targets if isinstance(n, ast.Assign) else [n.target]
            if any(isinstance(t, ast.Name) and t.id == name for t in tg): return n.value
def func(p, name):
    for n in ast.walk(tree(p)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name: return n
def seg(p, node): return ast.get_source_segment(T(p), node)
def take(p, *names):
    """exec only the named top-level defs/assigns of a file (the real code, not a copy)"""
    g = {"ast": ast, "re": re, "Path": Path, "sys": sys}
    for n in tree(p).body:
        nm = getattr(n, "name", None) or (getattr(n.targets[0], "id", None) if isinstance(n, ast.Assign) else None)
        if nm in names: exec(compile(ast.Module([n], []), p, "exec"), g)
    return g
def mod(name): return importlib.import_module(name)
def hp(name): return mod("heatpump_optimizer." + name)
_checks = []
def chk(i):
    def d(f): _checks.append((i, f)); return f
    return d
def run():
    for i, f in _checks:
        try: r = f()
        except BaseException as e: r = f"ERROR {type(e).__name__}: {e}"
        print(f"### {i}: {r}", flush=True)
