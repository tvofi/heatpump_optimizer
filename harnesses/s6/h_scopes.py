#!/usr/bin/env python3
"""Executed checks for D5-s6-04. usage: python3 out/h_scopes.py TREE_ROOT"""
import sys, ast, re
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True
sys.path[:0] = [str(root/"tools/audit"), str(root/"tools/audit/seat")]
import check_scopes as C
src = (root/"tools/audit/check_scopes.py").read_text(); t = ast.parse(src)
norm = lambda s: " ".join(re.sub(r"(?m)^\s*#\s?", "", s).split())
def show(k, q, o): print(f"{k} present={norm(q) in norm(src)} :: {o}")
pop = next(n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == "name_levels")
ns = {"ast": ast, "re": re}
ns["show"] = lambda f: "import x\nif CONF_H_ENTITY in data: pass\n"
exec(compile(ast.Module([pop], []), "nl", "exec"), ns)
show("3b18-level", "a key no install can leave out, or one no step presents, is no two-level axis", f"name only read (never presented) -> levels {ns['name_levels']('f', 'CONF_.*')}")
asserts = {}
for n in ast.walk(t):
    if isinstance(n, ast.Dict):
        for k, v in zip(n.keys, n.values):
            if isinstance(k, ast.Constant) and isinstance(k.value, str): asserts[k.value] = ast.unparse(v)
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and isinstance(n.targets[0].slice, ast.Constant):
        asserts[str(n.targets[0].slice.value)] = ast.unparse(n.value)
rc_only = {k: v for k, v in asserts.items() if re.fullmatch(r"not \w+(\(.*\)\[0\])?|not r_\w+|not ok\w*", v)}
show("3b18/d92e/4212", "each refused by the path it must name", f"self-test arms asserting refusal by return value alone: {rc_only}")
show("d92e-q", "Coverage arms, each refused by the path it must name", f"covered-path arm: {asserts.get('exclude a covered path')}")
show("4212-q", "each refused by what it must name, against text_ledger's real units", f"static arms: {asserts.get('a static entry naming nothing is refused')} / {asserts.get('a static entry with no reason is refused')}")
d = {"universe": ["*"], "mode": "files", "seats": {"s1": [{"files": ["a"], "steps": ["M1"]}], "s2": [{"files": "rest", "steps": ["M2"]}]}}
for mode in ("files", "cells"):
    uni, fo = C.resolver(dict(d, mode=mode), {"a", "b"})
    show("1c04-" + mode, "files no explicit block sharing one of these steps names", f"mode={mode}: rest(M2)={sorted(fo(d['seats']['s2'][0]))} with explicit 'a' only on M1")
main = ast.unparse(next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "main"))
show("e70c", "--open-cards' report, the function main() prints", f"main references open_cards_report={'open_cards_report' in main} p3_input={'p3_input' in main}")
