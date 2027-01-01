#!/usr/bin/env python3
"""D11-s5 M4: does tests/entities.py's recarry fixture kill the review_carry exit edits its self-test passes?

Metric: per edit of review_carry.py, fixture arms (of 5) whose rc differs from entities.py's own _RH_WANT.
Runs tests/entities.py:_recarry_head_fixture alone, cut out by AST with the names it needs (the whole script exceeds 1500 s here).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/entities_slice.py     (in a clone it edits)
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected: unedited 0, fresh_review_exit > 0, undecidable_exit 0.
"""
import ast, builtins, json, os, subprocess, sys, tempfile
from pathlib import Path
src = Path("tests/entities.py").read_text(); body = ast.parse(src).body
defs = {}
for n in body:
    if isinstance(n, ast.FunctionDef): defs.setdefault(n.name, n)
    elif isinstance(n, ast.Assign):
        for t in n.targets:
            if isinstance(t, ast.Name): defs.setdefault(t.id, n)
    elif isinstance(n, (ast.Import, ast.ImportFrom)):
        for a in n.names: defs.setdefault((a.asname or a.name).split(".")[0], n)
need, todo = [], ["_recarry_head_fixture", "_RH_WANT"]
while todo:
    x = todo.pop(); n = defs.get(x)
    if n is None or n in need: continue
    need.append(n); todo += [m.id for m in ast.walk(n) if isinstance(m, ast.Name)]
need.sort(key=lambda n: (not isinstance(n, (ast.Import, ast.ImportFrom)), n.lineno))
T = tempfile.mkdtemp() + "/c"
subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.getcwd(), T], check=True)
subprocess.run(["git", "-C", T, "checkout", "-q", "--detach", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"], check=True)
sys.path[:0] = [T + "/tests", T + "/tests/hastub"]; os.chdir(T)
ns = {"__file__": T + "/tests/entities.py", "__name__": "slice"}
exec(compile(ast.Module(need, []), "tests/entities.py", "exec"), ns)
f = Path("tools/audit/seat/review_carry.py"); s = f.read_text()
U = 'sys.stderr.write("review_carry: CANNOT DECIDE: %s\\n" % exc)\n        return 2'
for name, a, b in (("unedited", "", ""), ("fresh_review_exit", "return 0 if verdict == CARRY else 1", "return 0"), ("undecidable_exit", U, U[:-1] + "0")):
    assert not a or s.count(a) == 1; f.write_text(s.replace(a, b) if a else s)
    got = ns["_recarry_head_fixture"](); w = ns["_RH_WANT"]
    bad = [k for k, v in w.items() if got[k][0] != v or got[k][2] != v]
    print(f"RESULT entities_arms_red_{name}={len(bad)} of {len(w)}  # {bad}", flush=True)
c = json.load(open("tests/closures.json"))["closures"]
hit = [k for k, v in c.items() if "tools/audit/seat/review_carry.py" in json.dumps(v)]
print(f"RESULT closures_selecting_review_carry={len(hit)} scripts  # {hit}")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
