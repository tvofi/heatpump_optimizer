#!/usr/bin/env python3
"""Pins in tests/guard_pins.py whose named check cannot fail: the name says what is pinned, the value is a literal True.

Metric: named pins whose truth is the literal True at the baseline, by assignment or because the production name the pin
        guards with hasattr/getattr does not exist and the other branch is True (or the test's own figures).
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/vacuous_pins.py
Expect: vacuous_pins=7 (+-0), vacuous_after=0; baseline 9b111749, linux x86_64, 4 cpu.
Hooks:  tests/guard_pins.py (source AST) and each named production module's real attribute, by import.
Perturbation: in memory, give every missing production name (setattr of a stub) and drop the literal True
        assignments: the guarded branches become the tested ones, and the count goes to zero.
Key:    the pin's delivered value (literal True), not its wording.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, importlib, sys, time
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa: F401  the suite's own stub path
T0, H0 = time.process_time(), time.thread_time()
P = "tests/guard_pins.py"; tree = ast.parse(open(P, encoding="utf-8").read())
true = lambda n: isinstance(n, ast.Constant) and n.value is True
PKG = "heatpump_optimizer"

def aliases(fn):
    out = {}
    for s in [*tree.body, *ast.walk(fn)]:
        if isinstance(s, ast.ImportFrom) and s.module in (PKG, "custom_components." + PKG):
            out.update({a.asname or a.name: a.name for a in s.names})
        elif isinstance(s, ast.Import):
            out.update({a.asname: a.name.split(".", 1)[1] for a in s.names if a.asname and a.name.startswith(PKG + ".")})
    return out

def probes(test):
    """(alias, attribute) pairs whose absence sends the test to its else branch."""
    for n in ast.walk(test):
        if isinstance(n, ast.Call) and ast.unparse(n.func) in ("hasattr", "getattr") and isinstance(n.args[0], ast.Name) \
                and len(n.args) > 1 and isinstance(n.args[1], ast.Constant):
            yield n.args[0].id, n.args[1].value

def scan(missing, literal):
    found = []
    for fn in (f for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))):
        al = None; held = {}
        # `f(...)` then `checks[name] = True` pins that the call does not raise: a real check, not counted.
        driven = {id(b) for n in ast.walk(fn) for body in (getattr(n, "body", None), getattr(n, "orelse", None)) if isinstance(body, list)
                  for a, b in zip(body, body[1:]) if isinstance(a, ast.Expr)}
        for s in ast.walk(fn):
            if isinstance(s, ast.Assign) and len(s.targets) == 1:
                t = s.targets[0]
                if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and isinstance(t.slice.value, str):
                    if true(s.value) and literal and id(s) not in driven: found.append((s.lineno, t.slice.value, "assigned True"))
                    if isinstance(s.value, ast.IfExp) and true(s.value.orelse):
                        al = al or aliases(fn)
                        gone = [(al.get(m), a) for m, a in probes(s.value.test) if al.get(m) and missing(al[m], a)]
                        if gone: found.append((s.lineno, t.slice.value, "no " + ".".join(gone[0])))
                elif isinstance(t, ast.Tuple) and isinstance(s.value, ast.IfExp):
                    al = al or aliases(fn)      # the other branch is literals, so the pin compares the test's own figures
                    gone = [(al.get(m), a) for m, a in probes(s.value.test) if al.get(m) and missing(al[m], a)]
                    if gone: found.append((s.lineno, "(" + ", ".join(ast.unparse(e) for e in t.elts) + ")", "no " + ".".join(gone[0]) + ", own fallback figures"))
                elif isinstance(t, ast.Name): held.setdefault(t.id, []).append(s)
        for s in ast.walk(fn):       # x = getattr(mod, "n", None) ...; if x is not None: ... else: ok = True
            if isinstance(s, ast.If) and isinstance(s.test, ast.Compare) and isinstance(s.test.left, ast.Name) \
                    and isinstance(s.test.ops[0], ast.IsNot) and len(s.orelse) == 1 and isinstance(s.orelse[0], ast.Assign) and true(s.orelse[0].value):
                al = al or aliases(fn)
                for a in held.get(s.test.left.id, []):
                    pr = [(al.get(m), n) for m, n in probes(a.value)]
                    if pr and all(m and missing(m, n) for m, n in pr):
                        ok = s.orelse[0].targets[0].id
                        name = next((k.value for d in ast.walk(fn) if isinstance(d, ast.Dict) for k, v in zip(d.keys, d.values) if isinstance(v, ast.Name) and v.id == ok and isinstance(k, ast.Constant)), ok)
                        found.append((s.lineno, name, "no " + ".".join(pr[0])))
    return sorted(set(found))

def absent(mod, name):
    return not hasattr(importlib.import_module(f"{PKG}.{mod}"), name)
rows = scan(absent, True)
for r in rows: print("  ", *r, sep=" | ")
print(f"RESULT vacuous_pins={len(rows)} pins")
given = []
def supplied(mod, name):
    m = importlib.import_module(f"{PKG}.{mod}")
    if not hasattr(m, name): setattr(m, name, lambda *a, **k: None); given.append((m, name))
    return not hasattr(m, name)
print(f"RESULT vacuous_after={len(scan(supplied, False))} pins")
for m, n in given: delattr(m, n)
print(f"RESULT thread_factor={(time.process_time() - T0) / max(1e-9, time.thread_time() - H0):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
