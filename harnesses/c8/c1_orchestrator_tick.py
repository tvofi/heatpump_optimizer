#!/usr/bin/env python3
"""c8 C1 harness: comments in tools/audit/seat/orchestrator_tick.py that its code contradicts.

Usage: python3 c1_orchestrator_tick.py <tree-root>
Three checks, each 0 (holds) or 1 (contradicted); key = the code value, read by ast from the file:
 a. the module docstring's usage `--only A,B,...` vs the sections Tick.run runs (`order` list + CARRY):
    1 when the usage list omits a section run() accepts;
 b. the BRIEF_PATH comment says a token has an "extension or trailing slash": 1 when the compiled
    BRIEF_PATH regex matches `tests/foo` (neither);
 c. the `#: Relative path extraction reused in the docstring example.` comment: 1 when it is present
    and no docstring in the file names BRIEF_PATH or STOP_LINE (nothing reuses it);
 d. the module docstring's WORKERS section judges STALLED? "after a --grace-hours window": main() is
    driven with `--grace-hours 5` (Tick.run and render stubbed, nothing read) and the Tick it builds is
    inspected; 1 when the docstring names the flag and Tick.grace_hours is not 5.0 (flag not wired).
Prints each and `RESULT contradicted_comments=<n>`.
"""
import sys as _s
_s.dont_write_bytecode = True  # never write into the tree under audit
import ast, os, re, sys
root = sys.argv[1]
p = os.path.join(root, "tools/audit/seat/orchestrator_tick.py")
src = open(p, encoding="utf-8").read()
tree = ast.parse(src)
doc = ast.get_docstring(tree, clean=False) or ""
usage = set(re.search(r"--only ([A-Z,]+)", doc).group(1).split(","))
order, carry = None, False
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name == "run":
        for n in ast.walk(node):
            if order is None and isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "order" for t in n.targets) and isinstance(n.value, ast.List):
                order = [e.value for e in n.value.elts]
        carry = carry or any(isinstance(n, ast.Constant) and n.value == "CARRY" for n in ast.walk(node))
sections = set(order or []) | ({"CARRY"} if carry else set())
a = int(bool(sections - usage))
print(f"a usage --only {sorted(usage)} vs run() {sorted(sections)}: missing {sorted(sections - usage)} -> {a}")
pat = None
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "BRIEF_PATH" for t in node.targets):
        pat = re.compile(*[ast.literal_eval(x) for x in node.value.args])
b = int(bool(pat and pat.search("see tests/foo here")) and "extension or trailing slash" in src)
print(f"b BRIEF_PATH matches 'tests/foo' (no extension, no trailing slash): {b}")
docs = [ast.get_docstring(n, clean=False) or "" for n in ast.walk(tree)
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
c = int("Relative path extraction reused in the docstring example" in src
        and not any("BRIEF_PATH" in d or "STOP_LINE" in d for d in docs))
print(f"c 'reused in the docstring example' with no docstring reusing BRIEF_PATH/STOP_LINE: {c}")
import io, contextlib
sys.path.insert(0, os.path.join(root, "tools/audit/seat"))
import importlib.util
spec = importlib.util.spec_from_file_location("ot_c8", p)
ot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ot)
seen = {}
ot.Tick.run = lambda self, only=None: seen.setdefault("grace", self.grace_hours) and {}
ot.render = lambda rep: ""
sys.argv = ["orchestrator_tick.py", "--repo", "o/r", "--grace-hours", "5"]
with contextlib.redirect_stdout(io.StringIO()):
    ot.main()
d = int("--grace-hours window" in doc and seen.get("grace") != 5.0)
print(f"d --grace-hours 5 reaches Tick.grace_hours={seen.get('grace')}: {d}")
print(f"RESULT contradicted_comments={a + b + c + d}")
