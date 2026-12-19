#!/usr/bin/env python3
"""A05 D5 harness: legionella.py's module docstring says the guard raises "three repair notices"
and observes "one coordinator fact through a callable"; count both in the module's code.

Run from the tree root: python3 <this> --root .
Key (notices): distinct issue keys passed to set_issue / create_issue / self._interval_notice in legionella.py (string
literal, or an f-string's constant prefix), parsed from the code with ast.
Key (callables): LegionellaGuard.__init__ parameters annotated Callable[...] other than ``params``
(the parameters the docstring names separately).
Null control: OffStepNotice's docstring names ``dhw_legionella_off_step`` and
``dhw_legionella_unreachable`` -- both are among the keys found.
"""
import argparse, ast, os, re
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
path = os.path.join(os.path.abspath(a.root), "custom_components/heatpump_optimizer/legionella.py")
src = open(path, encoding="utf-8").read(); tree = ast.parse(src)
def key_of(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str): return node.value
    if isinstance(node, ast.JoinedStr) and node.values and isinstance(node.values[0], ast.Constant): return node.values[0].value + "*"
    return None
raised = set()
for n in ast.walk(tree):
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("set_issue", "create_issue"):
        idx = 2 if n.func.id == "create_issue" else 1
        if len(n.args) > idx and (k := key_of(n.args[idx])): raised.add(k)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "_interval_notice":
        if n.args and (k := key_of(n.args[0])): raised.add(k)
guard = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "LegionellaGuard")
init = next(n for n in guard.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
callables = [x.arg for x in init.args.args + init.args.kwonlyargs if x.annotation is not None
             and "Callable" in ast.unparse(x.annotation) and x.arg != "params"]
doc = " ".join(ast.get_docstring(tree).split())
words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
m1 = re.search(r"the (\w+) repair notices it raises", doc); m2 = re.search(r"observes (\w+) coordinator fact", doc)
s1 = words.get(m1.group(1), -1) if m1 else -1; s2 = words.get(m2.group(1), -1) if m2 else -1
print(f"RESULT notices_raised={len(raised)}")
print(f"RESULT notices_stated={s1}")
print(f"RESULT observed_callables={len(callables)}")
print(f"RESULT callables_stated={s2}")
print(f"RESULT mismatch={int(s1 != len(raised)) + int(s2 != len(callables))}")
print(f"RESULT null_offstep_keys_found={int({'dhw_legionella_off_step','dhw_legionella_unreachable'} <= raised)}")
print("keys:", ",".join(sorted(raised)), "| callables:", ",".join(callables))
