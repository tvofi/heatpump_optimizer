#!/usr/bin/env python3
"""D14.M3 P6: payload-key reads the barrier's arm K never judges.
Metric: reads of a literal key off coordinator.data (by the arm's own recogniser) in package modules
outside P6_CONSUMER_MODULES and __init__.py; and a planted unproduced read there the arm accepts.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/p6_unread_modules.py
Hooks: tests/entities.py:_p6_arm_k, its source lifted by AST (the file runs its suite at import).
Null control: the same plant in sensor.py is refused. Perturbation: judge every module that reads the
payload: planted_accepted falls to 0 and unjudged_reads to 0.
Baseline 9b111749abb5; pure read. Counts, contention-immune.
"""
import ast, json, sys
from pathlib import Path
src = Path("tests/entities.py").read_text(); PKG = Path("custom_components/heatpump_optimizer")
want = {"P6_CONSUMER_MODULES", "_p6_consts", "_p6_lit", "_p6_is_data", "_p6_arm_k"}
ns = {"ast": ast}
trees = {p.name: ast.parse(p.read_text()) for p in sorted(PKG.glob("*.py"))}
ns["_P6_TREES"] = trees
for n in ast.parse(src).body:
    name = n.name if isinstance(n, ast.FunctionDef) else n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None
    if name in want: exec(compile(ast.Module([n], []), "entities.py", "exec"), ns)
    if name == "_p6_consts": ns["_P6_CONSTS"] = ns["_p6_consts"]()
arm, listed = ns["_p6_arm_k"], set(ns["P6_CONSUMER_MODULES"])
walks = {k: list(ast.walk(t)) for k, t in trees.items()}
def handed_on(ts):
    """The payload handed to a callee: `f(..., coordinator.data)` makes f's parameter the payload. The callee
    gets a first line `<param> = coordinator.data`, which the arm's own alias rule then reads."""
    hits = set()
    for t in ts.values():
        for c in ast.walk(t):
            if isinstance(c, ast.Call):
                fn = c.func.attr if isinstance(c.func, ast.Attribute) else getattr(c.func, "id", None)
                hits |= {(fn, i) for i, a in enumerate(c.args) if isinstance(a, ast.Attribute) and ast.unparse(a) in ("coordinator.data", "self.coordinator.data", "coord.data")}
    out = {}
    for name, t in ts.items():
        t = ast.parse(ast.unparse(t)) if name not in listed else t
        for f in ast.walk(t):
            if name not in listed and isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                ps = [a.arg for a in f.args.args if a.arg not in ("self", "cls")]
                for fn, i in hits:
                    if f.name == fn and i < len(ps): f.body.insert(0, ast.parse(f"{ps[i]} = coordinator.data").body[0]); found.add(f"{name}:{fn}({ps[i]})")
        out[name] = ast.fix_missing_locations(t)
    return out
found = set()
def judge(w, wide=False):
    """(reads, seams) of the arm; wide: every unlisted module, with handed-on payloads, judged as a consumer."""
    if not wide: return arm(w)
    rest = [k for k in w if k not in listed]; ts = handed_on({**trees, **({"zz_planted.py": ast.parse(PLANT)} if "zz_planted.py" in w else {})})
    base = {k: v for k, v in w.items() if k in listed}; base.update({f"zz_producer_{k}": w[k] for k in rest})
    r0, s0 = arm(base); r, s = {}, []
    for k in rest:  # `__init__.py` is the arm's one consumer that is also a producer
        n, seams = arm({**{a: b for a, b in base.items() if a not in listed}, "__init__.py": list(ast.walk(ts[k]))}) if any(isinstance(x, ast.Attribute) and x.attr == "data" for x in ast.walk(ts[k])) else (0, [])
        if n and k != "__init__.py": r[k] = n; s += [x.replace("__init__.py", k) for x in seams]
    return r, s
PLANT = "def read(coordinator):\n    return coordinator.data.get('zz_never_produced', 0.0)\n"
plant = list(ast.walk(ast.parse(PLANT)))
reads, seams = judge(walks); wide_r, wide_s = judge(walks, True)
print("HANDED-ON", sorted(found)); print("UNLISTED", json.dumps(wide_r)); [print("  UNPRODUCED", s) for s in wide_s]
acc = not any("zz_never" in s for s in judge({**walks, "zz_planted.py": plant})[1])
nul = not any("zz_never" in s for s in judge({**walks, "sensor.py": walks["sensor.py"] + plant})[1])
per = not any("zz_never" in s for s in judge({**walks, "zz_planted.py": plant}, True)[1])
print(f"RESULT judged_reads={reads} count\nRESULT unjudged_reads={sum(wide_r.values())} count\nRESULT unjudged_modules={len(wide_r)} count\nRESULT unproduced_unjudged={len(wide_s)} count")
print(f"RESULT planted_accepted={int(acc)} of 1\nRESULT null_accepted={int(nul)} of 1\nRESULT perturbed_accepted={int(per)} of 1")
