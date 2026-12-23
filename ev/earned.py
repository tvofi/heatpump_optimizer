"""Earned check: the new --returning fixture read with the old mentions/module_functions; and the over-count of a name in a docstring.
Usage: python3 earned.py <old checkout> <head checkout>"""
import ast, importlib.util, sys
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p + "/tools/audit/classes/n_swallowed_failure.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old, new = load(sys.argv[1], "o"), load(sys.argv[2], "w")
t = ast.parse(new.RETURNING_SRC)
hs = [(f.name, h) for f in ast.walk(t) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) for h in ast.walk(f) if isinstance(h, ast.ExceptHandler) and f.name.startswith("use_")]
gone = [n for n, h in hs if old.cannot_end(h.body, old.module_functions(t))]
print("handlers of the new fixture the old rule drops:", gone)
print("same, new rule:", [n for n, h in hs if new.cannot_end(h.body, new.module_functions(t))])
src = new.NULL_SRC + 'def doc():\n    "See _fail for the reason."\n'
print("null module, _fail resolved:", "_fail" in new.module_functions(ast.parse(new.NULL_SRC)), "; with a docstring naming it:", "_fail" in new.module_functions(ast.parse(src)))
print("RESULT old_rule_drops=%d" % len(gone))
