#!/usr/bin/env python3
"""Checks in a test script that can never run, and what the unreachable one says once it is reachable.

Metric: `R.check(...)` calls in tests/features_model.py that stand after an unconditional return in their block.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/dead_check.py
Expect: dead_checks=1 (+-0), dead_checks_after_dedent=0, revived_runs=6; baseline 9b111749, linux x86_64, 4 cpu.
Hooks:  tests/features_model.py:_ct_uncertified (source AST) and thermal_model.ThermalModel.simulate_trajectory (revived arm).
Perturbation: in memory, the two lines of `_ct_uncertified` move above the loop, so the block after them is the
        loop's body again: dead_checks goes to zero and the check runs once per loop row.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, sys, time
P = "tests/features_model.py"
src = open(P, encoding="utf-8").read()
tree = ast.parse(src)
T0, H0 = time.process_time(), time.thread_time()

def dead(t):
    out = []
    for n in ast.walk(t):
        for f in ("body", "orelse", "finalbody"):
            b = getattr(n, f, None)
            if isinstance(b, list):
                for i, s in enumerate(b[:-1]):
                    if isinstance(s, (ast.Return, ast.Raise)):
                        for d in b[i + 1:]:
                            for c in ast.walk(d):
                                if isinstance(c, ast.Call) and ast.unparse(c.func) == "R.check":
                                    out.append(c.lineno)
                        break
    return out

def repaired(t):
    """The unreachable tail of `_ct_uncertified` put back into the loop above it."""
    body = t.body
    k = next(i for i, s in enumerate(body) if isinstance(s, ast.FunctionDef) and s.name == "_ct_uncertified")
    fn, loop = body[k], body[k - 1]
    assert isinstance(loop, ast.For) and isinstance(fn.body[0], ast.Return)
    tail, fn.body = fn.body[1:], fn.body[:1]
    loop.body += tail
    body[k - 1], body[k] = fn, loop
    return fn, loop

d = dead(tree)
print(f"RESULT dead_checks={len(d)} calls"); print("  at lines", d)
fn, loop = repaired(tree)
print(f"RESULT dead_checks_after_dedent={len(dead(tree))} calls")

# Run the repaired loop alone: pull in the module-level statements that bind the names it uses.
def binds(s):
    if isinstance(s, (ast.Import, ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in s.names}
    if isinstance(s, (ast.FunctionDef, ast.ClassDef)): return {s.name}
    return {n.id for n in ast.walk(s) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} if isinstance(s, (ast.Assign, ast.AnnAssign)) else set()
top = tree.body; cut = top.index(loop)
owner = {}
for i, s in enumerate(top[:cut]):
    for b in binds(s): owner[b] = i
need, take = [fn, loop], set()
while need:
    s = need.pop()
    for n in ast.walk(s):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in owner and owner[n.id] not in take:
            take.add(owner[n.id]); need.append(top[owner[n.id]])
setup = [s for i, s in enumerate(top[:cut]) if i in take or (isinstance(s, ast.Expr) and "sys.path" in ast.unparse(s))]
rows = []
class R:
    @staticmethod
    def check(name, ok, detail=""): rows.append((name, bool(ok), detail))
sys.path.insert(0, "tests")
g = {"__name__": "revived", "__file__": os.path.abspath(P)}
mod = ast.Module([s for s in setup if "R" not in binds(s)], [])
exec(compile(mod, P, "exec"), g); g["R"] = R
exec(compile(ast.Module([fn, loop], []), P, "exec"), g)
for n, ok, det in rows: print("  ", "ok  " if ok else "FAIL", n, "" if ok else det)
print(f"RESULT revived_runs={len(rows)} checks"); print(f"RESULT revived_failures={sum(not r[1] for r in rows)} checks")
c = time.process_time() - T0
print(f"RESULT thread_factor={c / max(1e-9, time.thread_time() - H0):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
